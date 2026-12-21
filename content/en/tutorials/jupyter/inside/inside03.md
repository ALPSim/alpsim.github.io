---
title: "Inside ALPS 3: Which framework runs your program?"
linkTitle: "Inside ALPS 3: Which framework runs your program?"
description: "The scheduler, parapack and mcbase frameworks: stop and resume runs, compare their files, and write a Monte Carlo program on mcbase."
toc: true
math: true
weight: 3
cascade:
    type: docs
---
Every ALPS simulation program is built on a **framework** (layer 3 of the code map). The framework is the part of the program that is not physics: it reads the parameters, runs each task, decides when to stop, saves checkpoints, resumes stopped runs and computes error bars. ALPS has three frameworks, and which one a program uses decides how you run it, stop it and continue it.

**You will learn**

- what a framework does, step by step;
- how to tell which framework a program uses;
- how **parapack** (`loop`) and the **scheduler** (`dirloop_sse`) stop at a time limit and continue from a checkpoint, and how their files differ;
- how **mcbase** works, by writing a small Monte Carlo program in Python on top of it.

**You need** `pip install pyalps`. Tested with pyalps 3.1.0. [Inside ALPS 1](../inside01/) explains the files of a run.

Download the notebook: [inside-03-frameworks.ipynb](/codes/inside/inside-03-frameworks.ipynb)

## 1. What a framework does

```text
 parameters (job file, parameter file or dict)
   │
   ▼  read the parameters, make one task per parameter set
   │
   ├─▶ for each task:
   │      start one or more independent Monte Carlo runs ("clones" or "runs")
   │      │
   │      │  ┌────────────────────────────────────────────┐
   │      └─▶│ repeat:  update()   ← the program's physics │
   │         │          measure()  ← the program's physics │
   │         │ until the work is done or time is up        │
   │         └────────────────────────────────────────────┘
   │      save a checkpoint (configuration + measurements)
   │      combine the runs, compute means and error bars → results file
   │
   ▼
 results (.out.h5)  — or checkpoints to continue from next time
```

The program supplies only the two boxes marked *physics*. Everything else is the framework. In ALPS:

| Framework | Source | Programs built on it | You can recognise it by |
| :--- | :--- | :--- | :--- |
| **scheduler** | `src/alps/scheduler` | `spinmc`, `dirloop_sse`, `worm`, `qwl`, `fulldiag`, `sparsediag`, `dmrg`, `hirschfye` | `using the ALPS parallelizing scheduler` in the log; files `*.run1.h5` |
| **parapack** | `src/alps/parapack` | `loop`, `simplemc` | `using ALPS/parapack scheduler` in the log; files `*.clone1.h5` |
| **mcbase** | `src/alps/mc` | `ct-hyb-segment`, `hybridization`, `interaction`, `ctaux`, and Python simulations | a parameter or HDF5 input instead of an XML job; a Python class with `update` and `measure` |

The scheduler is the oldest; parapack adds threads, temperature sets and replica exchange; mcbase comes from ALPSCore and is the newest. The physics does not depend on the framework, only how you drive the program.

```python
import os, subprocess, time
import pyalps
import pyalps.hdf5 as hdf5

pkg = os.path.dirname(pyalps.__file__)
workdir = "inside03"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)

def run(program, *args):
    # run an ALPS program and return the lines of its log that are not the citation box
    out = subprocess.run([pyalps.check_existence(program), *args],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return [l for l in out.stdout.splitlines() if l.strip() and not l.startswith("*")]

def count(h5file, observable="Energy Density"):
    # number of measurements and current estimate of an observable in a results file
    ar = hdf5.archive(h5file, "r")
    base = "/simulation/results/" + observable
    return ar[base + "/count"], ar[base + "/mean/value"], ar[base + "/mean/error"]
```

## 2. The same model for both programs

We simulate the spin-1/2 Heisenberg antiferromagnet on a 16 × 16 square lattice at $T = 0.3$, with enough sweeps that a run takes several seconds. Both programs read the same parameters.

```python
parms = {
    "LATTICE": "square lattice",
    "L": 16,
    "MODEL": "spin",
    "local_S": 0.5,
    "J": 1,
    "T": 0.3,
    "THERMALIZATION": 2000,
    "SWEEPS": 60000,
    "SEED": 3,
}
pp_job = pyalps.writeInputFiles("pp", [dict(parms, ALGORITHM="loop")])
ss_job = pyalps.writeInputFiles("ss", [parms])
print(pp_job, ss_job)
```

```text
pp.in.xml ss.in.xml
```

## 3. parapack: `loop`

Programs built on the scheduler or parapack accept `-T seconds` (or `--time-limit`), which stops it after that time. We give `loop` 2 seconds, which is not enough to finish.

```python
log = run("loop", "-T", "2", "pp.in.xml")
print("\n".join(l for l in log if "parapack" in l or "time limit" in l or "suspended (" in l))
print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("pp")))
```

```text
using ALPS/parapack scheduler
  time limit = 2 seconds
[2026-Dec-20 11:24:03]: time limit reached
[2026-Dec-20 11:24:03]: clone[1,1] suspended (59.5% done) on threadgroup[1]

files: ['pp.in.xml', 'pp.task1.clone1', 'pp.task1.clone1.h5', 'pp.task1.in.xml', 'pp.task1.out.h5', 'pp.task1.out.xml']
```

parapack **suspended** the clone and wrote two checkpoint files:

- `pp.task1.clone1.h5` holds the parameters, a log of the run, and the measurements so far;
- `pp.task1.clone1` holds the configuration of the simulation itself (the loops and spins), so that it can continue exactly where it stopped.

It also evaluated what it had: `pp.task1.out.h5` already contains results, with fewer measurements and a larger error bar than a finished run.

```python
n, mean, err = count("pp.task1.out.h5")
print(f"after 2 s:  {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
after 2 s:   34864 measurements, E/N = -0.65976 ± 0.00036
```

To continue, run the **same job file** again. parapack sees the suspended clone, loads its checkpoint and goes on. Without a time limit it runs to the end.

```python
log = run("loop", "pp.in.xml")
print("\n".join(l for l in log if "resuming" in l or "finished" in l))
n, mean, err = count("pp.task1.out.h5")
print(f"\nfinished:   {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
print("files:", sorted(f for f in os.listdir(".") if f.startswith("pp")))
```

```text
  new = 1, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 0, skipped = 0
[2026-Dec-20 11:24:03]: resuming a suspended clone[1,1] on threadgroup[1]
[2026-Dec-20 11:24:05]: clone[1,1] finished on threadgroup[1]
[2026-Dec-20 11:24:05]: all tasks have been finished
  new = 0, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 1, skipped = 0

finished:    60000 measurements, E/N = -0.65956 ± 0.00027
files: ['pp.in.xml', 'pp.out.xml', 'pp.task1.clone1.h5', 'pp.task1.in.xml', 'pp.task1.out.h5', 'pp.task1.out.xml']
```

The measurement count is now `SWEEPS`, as for an uninterrupted run. The configuration file `pp.task1.clone1` is gone: parapack keeps it only for clones that are not finished.

## 4. The scheduler: `dirloop_sse`

The scheduler checks the time limit only every few seconds: `--Tmin` and `--Tmax` set the shortest and longest time between checks (60 and 900 seconds by default). We set both to 1 second so that the 2-second limit is noticed quickly.

```python
log = run("dirloop_sse", "-T", "2", "--Tmin", "1", "--Tmax", "1", "ss.in.xml")
print("\n".join(l for l in log if "scheduler" in l or "Time limit" in l or "Checkpointing" in l))
print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("ss")))
n, mean, err = count("ss.task1.out.h5")
print(f"\nafter 2 s:  {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
using the ALPS parallelizing scheduler
Time limit exceeded
Checkpointing Simulation 1

files: ['ss.in.xml', 'ss.out.xml', 'ss.task1.in.xml', 'ss.task1.out.h5', 'ss.task1.out.run1', 'ss.task1.out.run1.h5', 'ss.task1.out.xml']

after 2 s:   50054 measurements, E/N = -0.65984 ± 0.00029
```

The scheduler's files differ from parapack's:

- the checkpoint is `ss.task1.out.run1.h5` plus `ss.task1.out.run1` (a *run* instead of a *clone*);
- the job's output file `ss.out.xml` is written already, and marks the task as running:

```python
print(open("ss.out.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="/path/to/site-packages/pyalps/xml/ALPS.xsl"?>
<JOB xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/job.xsd">
  <TASK status="running">
    <INPUT file="ss.task1.out.xml"/>
  </TASK>
</JOB>
```

To continue, run the program on the **output** file `ss.out.xml`, which records where each task stands. Running `ss.in.xml` again would start a new run from scratch and overwrite the results.

```python
log = run("dirloop_sse", "--Tmin", "1", "--Tmax", "1", "ss.out.xml")
print("\n".join(l for l in log if "Loading" in l or "Finished" in l))
n, mean, err = count("ss.task1.out.h5")
print(f"\nfinished:   {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
Loading information about run 1 from file /home/user/inside03/ss.task1.out.run1
Loading run 1 locally on 0
Finished with everything.

finished:    60000 measurements, E/N = -0.65996 ± 0.00026
```

Both programs simulated the same model, so their energies should agree within the error bars:

```python
(_, a, da), (_, b, db) = count("pp.task1.out.h5"), count("ss.task1.out.h5")
print(f"loop        {a:.5f} ± {da:.5f}")
print(f"dirloop_sse {b:.5f} ± {db:.5f}")
print(f"difference  {(a - b) / (da**2 + db**2) ** 0.5:+.1f} combined error bars")
```

```text
loop        -0.65956 ± 0.00027
dirloop_sse -0.65996 ± 0.00026
difference  +1.1 combined error bars
```

## 5. mcbase: write the physics, get the framework

mcbase is the framework you can use most directly, because it is available in Python as `pyalps.ngs.mcbase`. You write a class with four methods and inherit the rest:

| You write | mcbase provides |
| :--- | :--- |
| `update()`: one Monte Carlo sweep | `self.parameters`, `self.random` (a seeded random number generator) |
| `measure()`: record observables | `self.measurements`, with binning and error analysis |
| `fraction_completed()`: how much of the work is done | `run(stop)`: the update/measure loop, until done or `stop()` is true |
| `save(ar)`, `load(ar)`: your own state | saving and loading parameters, measurements and the random generator to HDF5 |

Here is the one-dimensional Ising model $H = -\sum_i s_i s_{i+1}$ with single-spin Metropolis updates:

```python
import numpy as np
import pyalps.ngs as ngs

class IsingChain(ngs.mcbase):
    def __init__(self, parms, seed=42):
        ngs.mcbase.__init__(self, parms, seed)
        self.measurements << ngs.RealObservable("Energy Density")
        self.measurements << ngs.RealObservable("Magnetization^2")
        self.L = int(self.parameters["L"])
        self.beta = 1.0 / float(self.parameters["T"])
        self.thermalization = int(self.parameters["THERMALIZATION"])
        self.total = int(self.parameters["SWEEPS"])
        self.sweeps = 0
        self.spins = np.array([1.0 if self.random() < 0.5 else -1.0 for _ in range(self.L)])

    def update(self):
        for _ in range(self.L):
            i = int(self.L * self.random())
            field = self.spins[(i + 1) % self.L] + self.spins[i - 1]
            if self.random() < np.exp(-2 * self.beta * self.spins[i] * field):
                self.spins[i] *= -1

    def measure(self):
        self.sweeps += 1
        if self.sweeps > self.thermalization:
            self.measurements["Energy Density"] << -np.dot(self.spins, np.roll(self.spins, 1)) / self.L
            self.measurements["Magnetization^2"] << self.spins.mean() ** 2

    def fraction_completed(self):
        if self.sweeps < self.thermalization:
            return 0.0
        return (self.sweeps - self.thermalization) / self.total

    def save(self, ar):
        ngs.mcbase.save(self, ar)
        ar["checkpoint/sweeps"] = self.sweeps
        ar["checkpoint/spins"] = self.spins

    def load(self, ar):
        ngs.mcbase.load(self, ar)
        self.sweeps = int(ar["checkpoint/sweeps"])
        self.spins = np.array(ar["checkpoint/spins"])
```

`run(stop)` calls `update()` and `measure()` until `fraction_completed()` reaches 1 or `stop()` returns `True`. We stop after 5000 sweeps to imitate a time limit, save a checkpoint, and continue in a **new** object, as a new process would.

```python
ising_parms = {"L": 16, "T": 2.0, "THERMALIZATION": 1000, "SWEEPS": 20000}

sim = IsingChain(ising_parms, seed=42)
done = sim.run(lambda: sim.sweeps >= 5000)
print("finished:", done, " sweeps:", sim.sweeps, f" fraction: {sim.fraction_completed():.2f}")

with hdf5.archive("ising.clone0.h5", "w") as ar:
    ar["/"] = sim                       # calls sim.save(ar)

resumed = IsingChain(ising_parms, seed=42)
with hdf5.archive("ising.clone0.h5", "r") as ar:
    resumed.load(ar)
print("resumed at sweep", resumed.sweeps)
done = resumed.run(lambda: False)
print("finished:", done, " sweeps:", resumed.sweeps)
```

```text
finished: False  sweeps: 5000  fraction: 0.20
resumed at sweep 5000
finished: True  sweeps: 21000
```

`collectResults` turns the measurements into results with error bars, and `saveResults` writes them in the same layout as the C++ programs, so `loadMeasurements` reads them like any other ALPS results file.

```python
results = ngs.collectResults(resumed)
with hdf5.archive("ising.out.h5", "w") as ar:
    ngs.saveResults(results, resumed.parameters, ar, "/simulation/results")

E = pyalps.loadMeasurements(["ising.out.h5"], ["Energy Density"])[0][0].y[0]

# exact energy of the periodic Ising ring: E/N = -t (1 + t^(L-2)) / (1 + t^L), t = tanh(beta)
L, beta = 16, 1 / 2.0
t = np.tanh(beta)
exact = -t * (1 + t ** (L - 2)) / (1 + t ** L)
print(f"Monte Carlo {E.mean:.5f} ± {E.error:.5f}   exact {exact:.5f}"
      f"   difference {(E.mean - exact) / E.error:+.1f} error bars")
```

```text
Monte Carlo -0.46420 ± 0.00227   exact -0.46212   difference -0.9 error bars
```

The C++ programs built on mcbase (`ct-hyb-segment`, `hybridization`, `interaction`, `ctaux`) are written the same way, with `update` and `measure` in C++; [Inside ALPS 4](../inside04/) runs one of them.

## 6. Summary

| | scheduler | parapack | mcbase |
| :--- | :--- | :--- | :--- |
| Example | `dirloop_sse` | `loop` | `IsingChain` above, `ct-hyb-segment` |
| Input | XML job (`writeInputFiles`, `parameter2xml`) | XML job | parameters (dict, file or HDF5) |
| Checkpoint | `*.out.run1.h5` + `*.out.run1` | `*.clone1.h5` + `*.clone1` | whatever `save` writes, by convention `*.clone0.h5` |
| Stop | `-T seconds` (checked every `--Tmin` … `--Tmax` s) | `-T seconds` | the `stop` callback of `run` |
| Continue | run the program on `*.out.xml` | run the program on `*.in.xml` again | `load` the checkpoint, call `run` again |
| Results | `*.task1.out.h5` | `*.task1.out.h5` | `saveResults` → same layout |
| Parallel | MPI (`--mpi`) | threads (`-r`, `-p`) and MPI | MPI (`mpiadapter`, in C++) |
| Extras | | temperature sets, replica exchange | Python subclasses |

- The physics of a program lives in its update and measure steps; stopping, checkpointing and error analysis come from the framework.
- To find a program's framework, look at the first lines of its log or at its checkpoint files.
- With `runApplication`, pass the time limit as `T=seconds`. (In pyalps 3.1.0, `runApplication(..., Tmax=…)` passes a misspelled option, so call the program directly when you need `--Tmax`, as above.)

**Next:** [Inside ALPS 4: Programs that feed programs](../inside04/) follows the data of a DMFT calculation from `dmft` through an impurity solver to `maxent`.
