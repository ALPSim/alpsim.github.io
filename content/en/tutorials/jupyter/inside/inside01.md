---
title: "Inside ALPS 1: Follow one run through ALPS"
linkTitle: "Inside ALPS 1: Follow one run through ALPS"
description: "Follow one loop simulation from the parameters to the results file, step by step through the layers of the ALPS code."
toc: true
math: true
weight: 1
cascade:
    type: docs
---
Most ALPS tutorials treat a simulation program as a black box: parameters go in, numbers come out. This notebook opens the box. We run one small quantum Monte Carlo simulation and stop at every step to look at what ALPS wrote, which part of the code did the work, and where the final number comes from.

**You will learn**

- how the ALPS code is organised in five layers, and which layer each step of a run uses;
- what `writeInputFiles`, `runApplication` and `loadMeasurements` actually do;
- what every file of a run contains, and how to read the results file directly;
- how to do the same run from the shell, without Python.

**You need** only the Python package: `pip install pyalps`. The notebook was tested with pyalps 3.1.0.

Download the notebook: [inside-01-follow-a-run.ipynb](/codes/inside/inside-01-follow-a-run.ipynb)

## 1. The code map

The ALPS source tree is built in layers. Each layer uses the one below it.

```text
 ┌────────────────────────────────────────────────────────────────────────────┐
 │ 1  How you call ALPS     Python package pyalps, command-line tools         │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 2  Simulation programs   loop, dirloop_sse, worm, spinmc, fulldiag,        │
 │                          sparsediag, dmrg, dmft, ct-hyb-segment, maxent …  │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 3  Frameworks            scheduler · parapack · mcbase                     │
 │                          (read parameters, run tasks, checkpoint, collect  │
 │                          measurements)                                     │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 4  Core libraries        lattice · model · alea · random · params · hdf5 · │
 │                          xml · numerics …                                  │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 5  External packages     Boost · HDF5 · BLAS/LAPACK …                      │
 └────────────────────────────────────────────────────────────────────────────┘
```

- **Layer 1** is what you touch: Python functions and small command-line tools.
- **Layer 2** is one executable per method. Each is a separate C++ program.
- **Layer 3** is the machinery a program is built on. It reads the input files, loops over parameter sets, saves checkpoints and evaluates results. ALPS has three such frameworks; the program we use today, `loop`, is built on **parapack**.
- **Layer 4** is shared by all programs. The same lattice library builds the chain for `loop`, `fulldiag` and `dmrg`; the same ALEA library computes every Monte Carlo error bar.

The pip package contains all of these, already compiled. Let us find them.

```python
import os
import pyalps

pkg = os.path.dirname(pyalps.__file__)
print("pyalps is installed in", pkg)
for sub in ["bin", "lib", "xml", "_ext"]:
    names = sorted(os.listdir(os.path.join(pkg, sub)))
    print(f"\n{sub}/  ({len(names)} files)")
    print("  " + "  ".join(n for n in names if not n.startswith("__")))
```

```text
pyalps is installed in /path/to/site-packages/pyalps

bin/  (26 files)
  alps2fcidump  checksign  convert2xml  ct-hyb-segment  dca  dirloop_sse  dmft  dmrg  fulldiag  fulldiag_evaluate  hirschfye  hybridization  interaction  loop  maxent  parameter2xml  printgraph  qwl  qwl_evaluate  simplemc  snap2vtk  sparsediag  spinmc  spinmc_evaluate  worm  worm_evaluate

lib/  (11 files)
  libalps.3.1.dylib  libalps_accumulators.3.1.dylib  libalps_cli.3.1.dylib  libalps_gf.3.1.dylib  libalps_hdf5.3.1.dylib  libalps_mc.3.1.dylib  libalps_osiris.3.1.dylib  libalps_params.3.1.dylib  libalps_utilities.3.1.dylib  libalps_xml.3.1.dylib  libpyalps_nanobind.dylib

xml/  (12 files)
  ALPS.xsl  QMCXML2text.xsl  archive2plot.xsl  changestylesheet.xsl  helpers.xsl  lattices.xml  models.xml  plot2gp.xsl  plot2mpl.xsl  plot2text.xsl  plot2xmgr.xsl  plot2xsl.xsl

_ext/  (18 files)
  cthyb.abi3.so  cthyb_segment.abi3.so  ctint.abi3.so  maxent_c.abi3.so  pyalea_c.abi3.so  pymcdata_c.abi3.so  pyngsapi_c.abi3.so  pyngsbase_c.abi3.so  pyngshdf5_c.abi3.so  pyngsobservable_c.abi3.so  pyngsobservables_c.abi3.so  pyngsparams_c.abi3.so  pyngsrandom01_c.abi3.so  pyngsresult_c.abi3.so  pyngsresults_c.abi3.so  pytools_c.abi3.so
```

Each folder belongs to a layer of the map:

| Folder | Layer | Contents |
| :--- | :--- | :--- |
| `bin/` | 2, and some of 1 | The simulation programs (`loop`, `fulldiag`, …) and tools such as `parameter2xml`. |
| `lib/` | 3 and 4 | The C++ libraries: `libalps` (the frameworks, lattice, model, ALEA, …) and the separate `libalps_hdf5`, `libalps_params`, `libalps_xml`, … |
| `xml/` | 4 | Data the libraries read at run time: `lattices.xml` and `models.xml` define the named lattices and models, and the `.xsl` files format XML output for a browser. |
| `_ext/` | 1 | Compiled Python extensions that let Python call the C++ libraries directly. |

The Python functions we call below are in the plain `.py` files of the package, mostly `tools.py` (writing input, running programs) and `load.py` (reading results).

## 2. The whole run at a glance

This is the path we will follow. Each arrow is one step below.

```text
 parms  (a Python dict)
   │   pyalps.writeInputFiles                                    layer 1
   ▼
 chain.in.xml  +  chain.task1.in.xml        job file and task file
   │   pyalps.runApplication("loop", …)                          layer 1 → 2
   ▼
 loop                                                            layer 2
   │   parapack scheduler: reads the job, runs each task          layer 3
   │   lattice library + lattices.xml → the chain                 layer 4
   │   model library   + models.xml   → the Hamiltonian           layer 4
   │   loop-cluster updates, ALEA measurements, HDF5 checkpoint   layers 2, 4
   ▼
 chain.task1.out.h5   (results)     chain.task1.clone1.h5  (checkpoint)
 chain.task1.out.xml, chain.out.xml (summaries)
   │   pyalps.loadMeasurements                                   layer 1
   ▼
 Energy Density = mean ± error
```

We work in a fresh folder so that the files are easy to see.

```python
workdir = "inside01"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)
print("working in", os.getcwd())
```

```text
working in /home/user/inside01
```

## 3. Step 1: parameters

A simulation is described by a dictionary of parameters. Here we ask for the spin-1/2 Heisenberg chain

$$H = J \sum_{i=1}^{L} \mathbf{S}_i \cdot \mathbf{S}_{i+1}$$

on a ring of $L = 8$ sites at temperature $T = 0.5$, simulated by the loop algorithm.

| Parameter | Used by | Meaning |
| :--- | :--- | :--- |
| `LATTICE`, `L` | lattice library (layer 4) | the name of a lattice in `lattices.xml`, and its length |
| `MODEL`, `local_S`, `J` | model library (layer 4) | the name of a model in `models.xml`, and its parameters |
| `T`, `SWEEPS`, `THERMALIZATION`, `ALGORITHM` | `loop` (layer 2) | temperature, Monte Carlo steps, and which variant of the loop algorithm |
| `SEED` | random library (layer 4) | the random number seed |

We fix `SEED` so that you get exactly the numbers printed in this notebook. Without it, `writeInputFiles` picks a random seed.

```python
parms = [{
    "LATTICE": "chain lattice",
    "L": 8,
    "MODEL": "spin",
    "local_S": 0.5,
    "J": 1,
    "T": 0.5,
    "ALGORITHM": "loop",
    "THERMALIZATION": 5000,
    "SWEEPS": 50000,
    "SEED": 42,
}]
```

## 4. Step 2: input files

`writeInputFiles(prefix, parms)` turns the list of dictionaries into XML files. It returns the name of the **job file**.

```python
job = pyalps.writeInputFiles("chain", parms)
print("job file:", job)
print("files now:", sorted(os.listdir(".")))
```

```text
job file: chain.in.xml
files now: ['ALPS.xsl', 'chain.in.xml', 'chain.task1.in.xml']
```

```python
print(open("chain.in.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="ALPS.xsl"?>
<JOB xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/job.xsd">
  <OUTPUT file="chain.out.xml"/>
  <TASK status="new">
    <INPUT file="chain.task1.in.xml"/>
    <OUTPUT file="chain.task1.out.xml"/>
  </TASK>
</JOB>
```

The job file lists the **tasks**, one per parameter set. Each task names its input file and the output file the program should write. With three dictionaries in `parms` you would get three tasks. The task file holds the parameters themselves:

```python
print(open("chain.task1.in.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="ALPS.xsl"?>
<SIMULATION xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/QMCXML.xsd">
  <PARAMETERS>
<PARAMETER name="LATTICE">chain lattice</PARAMETER>
<PARAMETER name="L">8</PARAMETER>
<PARAMETER name="MODEL">spin</PARAMETER>
<PARAMETER name="local_S">0.5</PARAMETER>
<PARAMETER name="J">1</PARAMETER>
<PARAMETER name="T">0.5</PARAMETER>
<PARAMETER name="ALGORITHM">loop</PARAMETER>
<PARAMETER name="THERMALIZATION">5000</PARAMETER>
<PARAMETER name="SWEEPS">50000</PARAMETER>
<PARAMETER name="SEED">42</PARAMETER>
  </PARAMETERS>
</SIMULATION>
```

`ALPS.xsl` is a stylesheet copied next to the XML files, so that a web browser can display them as tables. This XML format is what the older programs (layers 2 and 3) read: every program built on the scheduler or on parapack accepts a job file like this one.

## 5. Step 3: run the program

`runApplication(name, job)` finds the executable in the package's `bin/` folder and starts it as a separate process, with the job file as its argument. Python waits until the program finishes, and the program's messages appear below the cell. It returns the exit status and the name of the job's output file.

```python
print("executable:", pyalps.check_existence("loop"))
status, out = pyalps.runApplication("loop", job)
print("exit status:", status, " output:", out)
```

```text
executable: /path/to/site-packages/pyalps/bin/loop
/path/to/site-packages/pyalps/bin/loop chain.in.xml
ALPS/looper version 3.2b12-20100128 (2010/01/28)
  multi-cluster quantum Monte Carlo algorithms for spin systems
  available from http://wistaria.comp-phys.org/alps-looper/
  copyright (c) 1997-2010 by Synge Todo <wistaria@comp-phys.org>


using ALPS/parapack scheduler
  a Monte Carlo scheduler for multiple-level parallelization
  copyright (c) 1997-2026 by Synge Todo <wistaria@comp-phys.org>

based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS loop-cluster quantum Monte Carlo:             *
* Framework: [1]; Algorithm: [2], [3], [4]; Implementation: [5]                *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] H. G. Evertz, G. Lana, M. Marcu, Physical Review Letters 70, 875 (1993). *
* [3] B. B. Beard, U.-J. Wiese, Physical Review Letters 77, 5130 (1996).       *
* [4] H. G. Evertz, Advances in Physics 52, 1 (2003).                          *
* [5] S. Todo, K. Kato, Physical Review Letters 87, 047203 (2001).             *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

[2026-Dec-20 11:23:52]: starting scheduler on localhost
  master input file  = /home/user/inside01/chain.in.xml
  master output file = /home/user/inside01/chain.out.xml
  termination file   = [disabled]
  total number of thread(s) = 1
  thread(s) per clone       = 1
  number of thread group(s) = 1
  auto evaluation = yes
[... 6 more lines ...]
  worker dump policy = running workers only
[2026-Dec-20 11:23:52]: task status: total number of tasks = 1
  new = 1, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 0, skipped = 0
[2026-Dec-20 11:23:52]: starting 1 threadgroup(s)
[2026-Dec-20 11:23:52]: dispatching a new clone[1,1] on threadgroup[1]
[2026-Dec-20 11:23:52]: clone[1,1] finished on threadgroup[1]
[2026-Dec-20 11:23:52]: all tasks have been finished
[2026-Dec-20 11:23:52]: task status: total number of tasks = 1
  new = 0, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 1, skipped = 0
[2026-Dec-20 11:23:52]: all threads halted
[2026-Dec-20 11:23:52]: starting evaluation on localhost
evaluating chain.task1.out.xml
  loading clones: 1 
[2026-Dec-20 11:23:52]: all tasks evaluated
exit status: 0  output: chain.out.xml
```

Read the log against the code map:

| Log lines | What is happening | Layer |
| :--- | :--- | :--- |
| the command line (`…/bin/loop chain.in.xml`) | `runApplication` prints the command it runs | 1 |
| `ALPS/looper version …` | the program itself: `loop` is built from the **looper** code | 2 |
| `using ALPS/parapack scheduler` | the framework the program is built on | 3 |
| `based on the ALPS libraries version …`, the citation box | the version of the shared libraries, and the papers to cite | 4, 2 |
| `starting scheduler`, `master input file`, `worker dump format = hdf5`, `task status` | **parapack** reads the job file and plans the tasks | 3 |
| `dispatching a new clone[1,1]` … `clone[1,1] finished` | one **clone** (an independent Monte Carlo run) of task 1 runs. Inside it, the lattice and model libraries build the chain and the Hamiltonian, the loop algorithm updates the configuration, and ALEA records each measurement. | 2, 4 |
| `starting evaluation`, `evaluating chain.task1.out.xml` | parapack combines the clones and computes means and error bars | 3, 4 |

The physics (layer 2) is only one part of the program. Reading input, scheduling, checkpointing and error analysis all come from the shared layers, which is why every ALPS program has the same input and output files.

## 6. Step 4: the files a run leaves behind

```python
for f in sorted(os.listdir(".")):
    print(f"{os.path.getsize(f):>9,d}  {f}")
```

```text
   18,836  ALPS.xsl
      374  chain.in.xml
      871  chain.out.xml
  460,361  chain.task1.clone1.h5
      692  chain.task1.in.xml
  499,399  chain.task1.out.h5
    1,646  chain.task1.out.xml
```

| File | Written by | Contents |
| :--- | :--- | :--- |
| `chain.in.xml`, `chain.task1.in.xml` | `writeInputFiles` | the job and its parameters (step 2) |
| `chain.task1.clone1.h5` | parapack, while running | the **checkpoint** of clone 1: the full state of the simulation, so a stopped run can continue |
| `chain.task1.out.h5` | parapack, at evaluation | the **results** of task 1 in HDF5: parameters, and mean, error and more for every observable |
| `chain.task1.out.xml` | parapack | a readable summary of task 1: parameters, seeds, run times, and averages |
| `chain.out.xml` | parapack | the job file again, now pointing to the output of each task and its status |

The HDF5 results file is the one that matters for analysis. HDF5 is a binary format for scientific data, organised like a file system: **groups** (folders) contain **datasets** (arrays or numbers). ALPS reads and writes it through its hdf5 library (layer 4), which is also available in Python as `pyalps.hdf5`.

```python
import pyalps.hdf5 as hdf5

ar = hdf5.archive("chain.task1.out.h5", "r")
print("top level:          ", ar.list_children("/"))
print("parameters:         ", ar.list_children("/parameters"))
obs = ar.list_children("/simulation/results")
print(f"observables ({len(obs)}):", obs[:8], "…")
```

```text
top level:           ['parameters', 'simulation']
parameters:          ['local_S', 'THERMALIZATION', 'T', 'SWEEPS', 'SEED', 'MODEL', 'J', 'L', 'ALGORITHM', 'LATTICE']
observables (42): ['|Magnetization Density|', '|Staggered Magnetization Density|', 'Volume', 'Staggered Magnetization Density^2', 'Magnetization^2', 'Susceptibility', 'Generalized Staggered Magnetization^2', 'Energy^2'] …
```

Every observable is a group with the same layout. `mean/value` and `mean/error` are the result and its error bar; `count` is the number of measurements; `timeseries` holds the binned data that the error analysis used.

```python
base = "/simulation/results/Energy Density"
print(base, "→", ar.list_children(base))
print("count      =", ar[base + "/count"])
print("mean/value =", ar[base + "/mean/value"])
print("mean/error =", ar[base + "/mean/error"])
```

```text
/simulation/results/Energy Density → ['count', 'variance', 'tau', 'timeseries', 'mean', 'sum', 'sum2']
count      = 50000
mean/value = -0.344275
mean/error = 0.00183665066552657
```

## 7. Step 5: load the results in Python

`loadMeasurements(files, observables)` reads exactly these numbers. It returns one list per file; each entry is a `DataSet` whose `props` holds the parameters and whose `y` holds the value with its error.

```python
data = pyalps.loadMeasurements(["chain.task1.out.h5"],
                               ["Energy Density", "Susceptibility"])
for d in data[0]:
    print(f"{d.props['observable']:15s} {d.y[0]}    (T = {d.props['T']:g}, L = {d.props['L']:g})")
```

```text
Energy Density  -0.344275 +/- 0.00183665066552657    (T = 0.5, L = 8)
Susceptibility  0.143055 +/- 0.0006223995575776266    (T = 0.5, L = 8)
```

The energy matches `mean/value ± mean/error` from the file. `loadMeasurements` adds the convenience of attaching the parameters, so that results from many tasks can be grouped and plotted, for example with `pyalps.collectXY` and `pyalps.plot`.

## 8. Check the answer

A ring of 8 spins has only $2^8 = 256$ states, so we can compute the exact thermal averages by diagonalizing $H$ with NumPy:

$$\frac{E}{N} = \frac{1}{N}\frac{\operatorname{Tr} H e^{-H/T}}{Z},\qquad \chi = \frac{1}{N T}\,\frac{\operatorname{Tr} M_z^2 e^{-H/T}}{Z},\qquad M_z = \sum_i S^z_i .$$

`loop` defines `Susceptibility` as $\langle M_z^2\rangle/(NT)$, which is the uniform susceptibility here because $\langle M_z\rangle = 0$.

```python
import numpy as np

def heisenberg_ring(L):
    sz = np.diag([0.5, -0.5])
    sp = np.array([[0.0, 1.0], [0.0, 0.0]])
    def site_op(o, i):
        m = np.ones((1, 1))
        for k in range(L):
            m = np.kron(m, o if k == i else np.eye(2))
        return m
    H = sum(site_op(sz, i) @ site_op(sz, (i + 1) % L)
            + 0.5 * (site_op(sp, i) @ site_op(sp.T, (i + 1) % L)
                     + site_op(sp.T, i) @ site_op(sp, (i + 1) % L))
            for i in range(L))
    M = sum(site_op(sz, i) for i in range(L))
    return H, M

L, T = 8, 0.5
H, M = heisenberg_ring(L)
E, V = np.linalg.eigh(H)
w = np.exp(-(E - E[0]) / T)
m2 = np.einsum("ji,jk,ki->i", V, M @ M, V)
exact = {"Energy Density": (w * E).sum() / w.sum() / L,
         "Susceptibility": (w * m2).sum() / w.sum() / (L * T)}

for d in data[0]:
    name = d.props["observable"]
    qmc = d.y[0]
    print(f"{name:15s} QMC {qmc.mean:.5f} ± {qmc.error:.5f}   exact {exact[name]:.5f}"
          f"   difference {(qmc.mean - exact[name]) / qmc.error:+.1f} error bars")
```

```text
Energy Density  QMC -0.34427 ± 0.00184   exact -0.34321   difference -0.6 error bars
Susceptibility  QMC 0.14305 ± 0.00062   exact 0.14305   difference +0.0 error bars
```

Both results agree with the exact values within their error bars. A Monte Carlo result is expected to be within one error bar about two times in three, and within two error bars about 19 times in 20.

## 9. The same run from the shell

Python is only layer 1. The programs do not need it: every step above has a command-line equivalent, and this is how ALPS runs on clusters.

1. Write the parameters in a plain text file.
2. Convert it to the XML job with the `parameter2xml` tool.
3. Run the program on the job file.

We do the three steps from Python with `subprocess`. To type the same commands in a terminal, the shell needs to know two folders of the package:

- `PATH` must include `bin/`, where the programs are;
- `ALPS_XML_PATH` must point to `xml/`, where the lattice and model libraries (layer 4) look for `lattices.xml`, `models.xml` and the stylesheets. Without it a program stops with `Cannot find file ALPS.xsl`.

`import pyalps` sets `ALPS_XML_PATH` for the Python process, and the programs started from Python inherit it. The next cell prints the two lines to paste into a terminal.

```python
print(f'export PATH="{os.path.join(pkg, "bin")}:$PATH"')
print(f'export ALPS_XML_PATH="{os.environ["ALPS_XML_PATH"]}"')
```

```text
export PATH="/path/to/site-packages/pyalps/bin:$PATH"
export ALPS_XML_PATH="/path/to/site-packages/pyalps/xml"
```

```python
import subprocess

with open("shellparms", "w") as f:
    f.write('LATTICE = "chain lattice"\n'
            'L = 8\n'
            'MODEL = "spin"\n'
            'local_S = 0.5\n'
            'J = 1\n'
            'T = 0.5\n'
            'ALGORITHM = "loop"\n'
            'THERMALIZATION = 5000\n'
            'SWEEPS = 50000\n'
            'SEED = 42\n')

bindir = os.path.join(pkg, "bin")
for cmd in [["parameter2xml", "shellparms"], ["loop", "shellparms.in.xml"]]:
    print("$", " ".join(cmd))
    subprocess.run([os.path.join(bindir, cmd[0])] + cmd[1:],
                   capture_output=True, check=True)

print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("shellparms")))
shell = pyalps.loadMeasurements(["shellparms.task1.out.h5"], ["Energy Density"])[0][0].y[0]
print("Energy Density from the shell run:", shell)
```

```text
$ parameter2xml shellparms
$ loop shellparms.in.xml

files: ['shellparms', 'shellparms.in.xml', 'shellparms.out.xml', 'shellparms.task1.clone1.h5', 'shellparms.task1.in.xml', 'shellparms.task1.out.h5', 'shellparms.task1.out.xml']
Energy Density from the shell run: -0.344275 +/- 0.00183665
```

`parameter2xml shellparms` writes `shellparms.in.xml` and `shellparms.task1.in.xml`, just like `writeInputFiles`. With the same parameters and seed, `loop` produces the same energy as the Python run. In a parameter file, lines outside braces apply to every task, and each `{ … }` block adds one task with its own values.

## 10. Summary

```text
 You write          Layer 1 does                  Layer 2–4 do                       You get
 ─────────          ─────────────                 ────────────                       ───────
 parms dict    ──▶  writeInputFiles  ──▶ .in.xml ─▶ loop: parapack runs the task,  ─▶ .out.h5 ──▶ loadMeasurements
 or parm file  ──▶  parameter2xml                   lattice + model build H,                         ──▶ value ± error
                                                    loop updates, ALEA error bars,
                                                    HDF5 checkpoint and results
```

- `writeInputFiles` and `parameter2xml` only write XML files. They do not run anything.
- `runApplication` only starts a program. All the physics, the scheduling and the statistics happen in C++ (layers 2 to 4).
- The `.out.h5` file is the complete result. `loadMeasurements` reads it; you can also read it with `pyalps.hdf5`, `h5py` or any HDF5 tool.

**Next:** [Inside ALPS 2: One model, many programs](../inside02/) shows that the lattice and model libraries are shared by every program, by solving one custom model with exact diagonalization and two different quantum Monte Carlo codes.
