---
title: "Inside ALPS 2: One model, many programs"
linkTitle: "Inside ALPS 2: One model, many programs"
description: "The lattice and model libraries shared by all ALPS programs: define your own model and solve it with fulldiag, loop and dirloop_sse."
toc: true
math: true
weight: 2
cascade:
    type: docs
---
In [Inside ALPS 1](../inside01/) we followed one run of `loop` from parameters to results. This notebook looks at the layer underneath every program: the **lattice and model libraries**. We define our own model in a small XML file and solve it with three different programs, exact diagonalization and two quantum Monte Carlo codes, without writing any C++.

**You will learn**

- where a lattice such as `"chain lattice"` and a model such as `"spin"` are defined, and what the definitions mean;
- how to write your own model file and use it with the `MODEL_LIBRARY` parameter;
- why `fulldiag`, `loop` and `dirloop_sse` agree on the same model, and when a program refuses one.

**You need** `pip install pyalps`. Tested with pyalps 3.1.0. Working through [Inside ALPS 1](../inside01/) first helps.

Download the notebook: [inside-02-one-model-many-programs.ipynb](/codes/inside/inside-02-one-model-many-programs.ipynb)

## 1. Where this notebook sits on the code map

```text
                     parameters:  LATTICE, L, MODEL, J, D, …
                                       │
            ┌──────────────────────────┼──────────────────────────┐
            ▼                          ▼                          ▼
        fulldiag                     loop                    dirloop_sse        layer 2: programs
   (exact diagonalization)   (loop-cluster QMC)         (directed-loop SSE QMC)
       scheduler                  parapack                   scheduler          layer 3: frameworks
            └──────────────────────────┼──────────────────────────┘
                                       ▼
                 lattice library  ◀──  lattices.xml                             layer 4: core libraries
                 model library    ◀──  models.xml, or your own file
```

None of the three programs contains the formula of a Hamiltonian. Each one asks the lattice library for the sites and bonds, and the model library for the operators and their matrix elements. That is why one parameter set works for all three, and why a new model needs only a new XML file.

```python
import os
import pyalps

pkg = os.path.dirname(pyalps.__file__)
xmldir = os.path.join(pkg, "xml")
bindir = os.path.join(pkg, "bin")

workdir = "inside02"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)

def show(path, start, end):
    # print the part of a file from the line containing start to the line containing end
    lines = open(path).read().splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i, len(lines)) if end in lines[k])
    print("\n".join(lines[i:j + 1]))
```

## 2. The lattice library

`LATTICE = "chain lattice"` is a name. The lattice library looks it up in `lattices.xml`, which ALPS installs next to the programs. A lattice is assembled from three pieces.

```python
lattices = os.path.join(xmldir, "lattices.xml")
show(lattices, '<LATTICE name="chain lattice"', "</LATTICE>")
print()
show(lattices, '<UNITCELL name="simple1d"', "</UNITCELL>")
print()
show(lattices, '<LATTICEGRAPH name = "chain lattice"', "</LATTICEGRAPH>")
```

```text
<LATTICE name="chain lattice" dimension="1">
  <PARAMETER name="a" default="1"/>
  <BASIS><VECTOR>a</VECTOR></BASIS>
  <RECIPROCALBASIS><VECTOR>2*pi/a</VECTOR></RECIPROCALBASIS>
</LATTICE>

<UNITCELL name="simple1d" dimension="1">
  <VERTEX/>
  <EDGE><SOURCE vertex="1" offset="0"/><TARGET vertex="1" offset="1"/></EDGE>
</UNITCELL>

<LATTICEGRAPH name = "chain lattice">
  <FINITELATTICE>
    <LATTICE ref="chain lattice"/>
    <EXTENT dimension="1" size ="L"/>
    <BOUNDARY type="periodic"/>
  </FINITELATTICE>
  <UNITCELL ref="simple1d"/>
</LATTICEGRAPH>
```

- The `LATTICE` gives the geometry: one dimension, with lattice constant `a`.
- The `UNITCELL` called `simple1d` has one site (`VERTEX`) and one bond (`EDGE`) from the site to the same site in the next cell (`offset="1"`).
- The `LATTICEGRAPH` ties them together. It repeats the unit cell `L` times (`EXTENT size="L"`) with periodic boundaries.

The program never reads this file itself. It hands the parameters to the lattice library, which returns a **graph** of sites and bonds. The tool `printgraph` shows that graph for a parameter file:

```python
import subprocess

with open("lattice_parms", "w") as f:
    f.write('LATTICE = "chain lattice"\nL = 6\n')
print(subprocess.run([os.path.join(bindir, "printgraph"), "lattice_parms"],
                     capture_output=True, text=True, check=True).stdout)
```

```text
<GRAPH dimension="1" vertices="6" edges="6">
  <VERTEX id="1" type="0"><COORDINATE>0</COORDINATE></VERTEX>
  <VERTEX id="2" type="0"><COORDINATE>1</COORDINATE></VERTEX>
  <VERTEX id="3" type="0"><COORDINATE>2</COORDINATE></VERTEX>
  <VERTEX id="4" type="0"><COORDINATE>3</COORDINATE></VERTEX>
  <VERTEX id="5" type="0"><COORDINATE>4</COORDINATE></VERTEX>
  <VERTEX id="6" type="0"><COORDINATE>5</COORDINATE></VERTEX>
  <EDGE source="1" target="2" id="1" type="0" vector="1"/>
  <EDGE source="2" target="3" id="2" type="0" vector="1"/>
  <EDGE source="3" target="4" id="3" type="0" vector="1"/>
  <EDGE source="4" target="5" id="4" type="0" vector="1"/>
  <EDGE source="5" target="6" id="5" type="0" vector="1"/>
  <EDGE source="6" target="1" id="6" type="0" vector="1"/>
</GRAPH>
```

Six sites and six bonds, the last one (`6 → 1`) closing the ring. Every program in this notebook works on exactly this graph. `"open chain lattice"` would give the same sites with one bond fewer; `"square lattice"` with `L` and `W` gives a two-dimensional graph. You can also define your own lattice in a file and pass it with `LATTICE_LIBRARY`; the lattice tutorials (LM-00, LM-01) show how.

## 3. The model library

`MODEL = "spin"` is also a name, looked up in `models.xml`. Here is the Hamiltonian ALPS uses for `"spin"`:

```python
models = os.path.join(xmldir, "models.xml")
show(models, '<HAMILTONIAN name="spin">', "</HAMILTONIAN>")
```

```text
<HAMILTONIAN name="spin">
  <PARAMETER name="J0" default="0"/>
  <PARAMETER name="J" default="J0"/>
  <PARAMETER name="Jz" default="J"/>
  <PARAMETER name="Jxy" default="J"/>
  <PARAMETER name="Jz0" default="Jz"/>
  <PARAMETER name="Jxy0" default="Jxy"/>
  <PARAMETER name="J1" default="0"/>
  <PARAMETER name="J'" default="J1"/>
  <PARAMETER name="Jz'" default="J'"/>
  <PARAMETER name="Jxy'" default="J'"/>
  <PARAMETER name="Jz1" default="Jz'"/>
  <PARAMETER name="Jxy1" default="Jxy'"/>
  <PARAMETER name="h" default="0"/>
  <PARAMETER name="Gamma" default="0"/>
  <PARAMETER name="D" default="0"/>
  <PARAMETER name="K" default="0"/>
  <PARAMETER name="K0" default="K"/>
  <BASIS ref="spin"/>
  <SITETERM site="i">
  <PARAMETER name="h#" default="h"/>
  <PARAMETER name="Gamma#" default="Gamma"/>
  <PARAMETER name="D#" default="D"/>
    -h#*Sz(i)-Gamma#*Sx(i)+D#*Sz(i)*Sz(i)
  </SITETERM> 
  <BONDTERM source="i" target="j">
    <PARAMETER name="J#" default="0"/>
    <PARAMETER name="Jz#" default="J#"/>
    <PARAMETER name="Jxy#" default="J#"/>
    <PARAMETER name="K#" default="0"/>
    Jz#*Sz(i)*Sz(j)+Jxy#*exchange_xy(i,j)+K#*biquadratic(i,j)
  </BONDTERM>
</HAMILTONIAN>
```

A model definition has the same parts as a Hamiltonian on paper:

| XML | Meaning |
| :--- | :--- |
| `<PARAMETER name="J" default="J0"/>` | a coupling and its default; the values in your parameters override it |
| `<BASIS ref="spin"/>` | the local states and operators: for a spin $S$, the states $S^z = -S, …, S$ and the operators `Sz`, `Splus`, `Sminus` |
| `<SITETERM>` | the term on every site $i$, here $-h S^z_i - \Gamma S^x_i + D (S^z_i)^2$ |
| `<BONDTERM>` | the term on every bond $(i, j)$ of the graph, here $J_z S^z_i S^z_j + J_{xy}(S^x_i S^x_j + S^y_i S^y_j) + K(\ldots)^2$ |

The model library combines these terms with the graph from the lattice library to build the full Hamiltonian, as an operator expression or as a matrix, depending on what the program asks for.

## 4. Write your own model

We define the spin-1 Heisenberg chain with single-ion anisotropy,

$$H = J \sum_{\langle i,j \rangle} \mathbf{S}_i\cdot\mathbf{S}_j + D \sum_i (S^z_i)^2 ,$$

in our own file. (The built-in `"spin"` model already contains this case; writing it out shows every piece.) A model file passed with `MODEL_LIBRARY` replaces `models.xml` for that run, so it must also define the basis it uses.

```python
my_models = """<MODELS>
  <SITEBASIS name="spin">
    <PARAMETER name="local_S" default="1"/>
    <QUANTUMNUMBER name="S" min="local_S" max="local_S"/>
    <QUANTUMNUMBER name="Sz" min="-S" max="S"/>
    <OPERATOR name="Splus" matrixelement="sqrt(S*(S+1)-Sz*(Sz+1))">
      <CHANGE quantumnumber="Sz" change="1"/>
    </OPERATOR>
    <OPERATOR name="Sminus" matrixelement="sqrt(S*(S+1)-Sz*(Sz-1))">
      <CHANGE quantumnumber="Sz" change="-1"/>
    </OPERATOR>
    <OPERATOR name="Sz" matrixelement="Sz"/>
  </SITEBASIS>

  <BASIS name="spin">
    <SITEBASIS ref="spin"/>
    <CONSTRAINT quantumnumber="Sz" value="Sz_total"/>
  </BASIS>

  <HAMILTONIAN name="anisotropic spin chain">
    <PARAMETER name="J" default="1"/>
    <PARAMETER name="D" default="0"/>
    <BASIS ref="spin"/>
    <SITETERM site="i">
      D*Sz(i)*Sz(i)
    </SITETERM>
    <BONDTERM source="i" target="j">
      J*(Sz(i)*Sz(j) + 1/2*(Splus(i)*Sminus(j) + Sminus(i)*Splus(j)))
    </BONDTERM>
  </HAMILTONIAN>
</MODELS>
"""
with open("my_models.xml", "w") as f:
    f.write(my_models)
```

Read it from the bottom up:

- The `HAMILTONIAN` writes $H$ with the operators of the basis. $\mathbf{S}_i\cdot\mathbf{S}_j = S^z_i S^z_j + \tfrac12(S^+_i S^-_j + S^-_i S^+_j)$.
- The `BASIS` builds the many-site states from the site basis. Its `CONSTRAINT` names the total $S^z$ as a quantum number that $H$ conserves, so programs that can use it may split the problem into sectors of fixed total $S^z$.
- The `SITEBASIS` lists the quantum numbers of one site ($S$ and $S^z$) and the matrix elements of each operator. `Splus` raises $S^z$ by one with the matrix element $\sqrt{S(S+1) - S^z(S^z+1)}$.

These parameters select the file, the model in it, the lattice and the couplings. We will share them between all three programs:

```python
common = {
    "LATTICE": "chain lattice",
    "L": 6,
    "MODEL_LIBRARY": "my_models.xml",
    "MODEL": "anisotropic spin chain",
    "local_S": 1,
    "J": 1,
    "D": 0.5,
}
T = 0.5
```

## 5. Program 1: exact diagonalization with `fulldiag`

Six spins 1 have $3^6 = 729$ states, few enough to compute every eigenvalue. `fulldiag` asks the model library for the Hamiltonian **matrix**, one block for each value of the total $S^z$ (because we set `CONSERVED_QUANTUMNUMBERS = "Sz"`), and diagonalizes each block.

```python
ed_parms = dict(common, CONSERVED_QUANTUMNUMBERS="Sz")
job = pyalps.writeInputFiles("ed", [ed_parms])
status, _ = pyalps.runApplication("fulldiag", job)
print("exit status", status)
```

```text
/path/to/site-packages/pyalps/bin/fulldiag ed.in.xml
ALPS full diagonalization application version 1.1
  available from http://alps.comp-phys.org/
  copyright (c) 2003-2007 by Matthias Troyer <troyer@comp-phys.org>
                          and Andreas Honecker <ahoneck@uni-goettingen.de>

using the ALPS parallelizing scheduler
  copyright (c) 1994-2006 by Matthias Troyer <troyer@comp-phys.org>.

based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS full diagonalization:                         *
* Framework: [1]; Implementation: [1], [2]                                     *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] M. Troyer, B. Ammon, E. Heeb, Computing in Object-Oriented Parallel      *
*     Environments 1505, 191 (1998).                                           *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

parsing task files ... 
Starting task 1.
Quantumnumber Sz going from -6 to 6 with increment 1
Checking if it is finished: not yet, next check in 60 seconds ( 0% done).
Halted Simulation 1
This task took 2 seconds.
Checkpointing Simulation 1
Finished with everything.
exit status 0
```

`fulldiag` is built on the **scheduler** framework, so its log looks different from `loop`'s parapack log in notebook 1 (`using the ALPS parallelizing scheduler`, `Starting task 1.`), but the files follow the same pattern: `ed.in.xml`, `ed.task1.in.xml`, and the results in `ed.task1.out.h5`.

The results file holds the spectrum, one list of energies per sector. `loadSpectra` reads it; each sector carries its quantum numbers in `props`.

```python
import numpy as np

sectors = pyalps.loadSpectra(pyalps.getResultFiles(prefix="ed"))[0]
energies = np.concatenate([s.y for s in sectors])
sz = np.concatenate([np.full(len(s.y), float(s.props["Sz"])) for s in sectors])
print(len(sectors), "sectors,", len(energies), "eigenvalues in total")
for s in sectors[:3]:
    print(f"  Sz = {float(s.props['Sz']):+.0f}, momentum {s.props['TOTAL_MOMENTUM']}: "
          f"{len(s.y)} states, lowest {min(s.y):.5f}")
print("ground-state energy:", energies.min())
```

```text
68 sectors, 729 eigenvalues in total
  Sz = -6, momentum 0.0: 1 states, lowest 9.00000
  Sz = +2, momentum 2.0943951023931953: 16 states, lowest -2.56303
  Sz = +4, momentum 1.0471975511965976: 3 states, lowest 2.22661
ground-state energy: -6.816205955097558
```

With every eigenvalue $E_n$ and its total $S^z_n$ known, thermal averages are sums:

$$\frac{E}{N} = \frac{1}{N}\frac{\sum_n E_n e^{-E_n/T}}{\sum_n e^{-E_n/T}},\qquad \chi = \frac{1}{NT}\frac{\sum_n (S^z_n)^2 e^{-E_n/T}}{\sum_n e^{-E_n/T}} .$$

```python
w = np.exp(-(energies - energies.min()) / T)
N = common["L"]
exact = {
    "Energy Density": (w * energies).sum() / w.sum() / N,
    "Susceptibility": (w * sz**2).sum() / w.sum() / (N * T),
}
for k, v in exact.items():
    print(f"{k:15s} {v:.5f}")
```

```text
Energy Density  -1.06335
Susceptibility  0.15832
```

## 6. Programs 2 and 3: quantum Monte Carlo with `loop` and `dirloop_sse`

The two Monte Carlo programs use the model library differently. They never build the 729 × 729 matrix. Instead they ask for the matrix elements of each bond and site term, and sample the partition function with them.

- `loop` (built on **parapack**) turns the bond terms into the weights of its loop-cluster updates.
- `dirloop_sse` (built on the **scheduler**) builds the vertices of the stochastic series expansion, and moves through them with directed loops.

We add only what a Monte Carlo run needs: the temperature, the number of sweeps, and a seed.

```python
mc = dict(common, T=T, THERMALIZATION=5000, SWEEPS=50000, SEED=7)

results = {}
for program, extra in [("loop", {"ALGORITHM": "loop"}), ("dirloop_sse", {})]:
    job = pyalps.writeInputFiles(program, [dict(mc, **extra)])
    pyalps.runApplication(program, job)
    data = pyalps.loadMeasurements(pyalps.getResultFiles(prefix=program),
                                   ["Energy Density", "Susceptibility"])
    results[program] = {d.props["observable"]: d.y[0] for d in data[0]}
print("done")
```

```text
/path/to/site-packages/pyalps/bin/loop loop.in.xml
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

[2026-Dec-20 11:23:57]: starting scheduler on localhost
  master input file  = /home/user/inside02/loop.in.xml
  master output file = /home/user/inside02/loop.out.xml
  termination file   = [disabled]
  total number of thread(s) = 1
  thread(s) per clone       = 1
  number of thread group(s) = 1
  auto evaluation = yes
  time limit = unlimited
[... 44 more lines ...]
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

parsing task files ... 
Created run 1 locally
Starting task 1.
NUMBER_OF_WORMS_PER_SWEEP: 4
Checking if it is finished: not yet, next check in 60 seconds ( 0% done).
Halted Simulation 1
This task took 0 seconds.
Checkpointing Simulation 1
Finished with everything.
done
```

Among its messages, `loop` prints `WARNING: model is classically frustrated`, although this chain is not frustrated. `loop` represents each spin 1 by two spins 1/2, and $D > 0$ couples the two on the same site antiferromagnetically, which forms triangles with the bonds. So `loop` sets `FORCE_SCATTER = 0.1` to keep its updates ergodic; the results are not affected.

## 7. Compare

```python
print(f"{'':15s} {'fulldiag (exact)':>17s} {'loop':>22s} {'dirloop_sse':>22s}")
for name in ["Energy Density", "Susceptibility"]:
    row = f"{name:15s} {exact[name]:17.5f}"
    for program in ["loop", "dirloop_sse"]:
        r = results[program][name]
        row += f"   {r.mean:8.5f} ± {r.error:.5f}"
    print(row)
print()
for program in ["loop", "dirloop_sse"]:
    dev = [(results[program][n].mean - exact[n]) / results[program][n].error for n in exact]
    print(f"{program:12s} differs from exact by {dev[0]:+.1f} and {dev[1]:+.1f} error bars")
```

```text
                 fulldiag (exact)                   loop            dirloop_sse
Energy Density           -1.06335   -1.06233 ± 0.00476   -1.06159 ± 0.00331
Susceptibility            0.15832    0.15881 ± 0.00221    0.15880 ± 0.00136

loop         differs from exact by +0.2 and +0.2 error bars
dirloop_sse  differs from exact by +0.5 and +0.4 error bars
```

Three programs with different algorithms and different frameworks give the same energy and susceptibility, within the Monte Carlo error bars. They agree because they read the same graph from the lattice library and the same Hamiltonian from the model library.

To check this yourself, change `D` in `common` and run sections 4 to 7 again. All three programs follow, and nothing has to be recompiled.

## 8. When a program refuses a model

Sharing the libraries does not mean every program can solve every model. Each program checks at start-up whether it can handle the terms the model library gives it, and stops with a message if not. For example:

| Program | Refuses | Because |
| :--- | :--- | :--- |
| `dirloop_sse` | a transverse field ($\Gamma S^x_i$) | off-diagonal site terms are not implemented in its SSE vertices |
| `loop` with `ALGORITHM = "loop; sse"` | a longitudinal field $h$ | that representation does not support it; use the path-integral version (`"loop"`) |
| `loop`, `dirloop_sse` | frustrated couplings at low $T$ | they still run, but the sign problem makes the results unreliable |
| `fulldiag` | large systems | the matrix grows as $3^L$ for spin 1; use `sparsediag` or `dmrg` |

Let us try the first one: add a transverse field to the built-in `"spin"` model and run `dirloop_sse`.

```python
bad = {"LATTICE": "chain lattice", "L": 6, "MODEL": "spin", "local_S": 0.5,
       "J": 1, "Gamma": 0.3, "T": T, "SWEEPS": 1000, "SEED": 1}
job = pyalps.writeInputFiles("refused", [bad])
run = subprocess.run([pyalps.check_existence("dirloop_sse"), job],
                     capture_output=True, text=True)
print("exit status", run.returncode)
for line in (run.stdout + run.stderr).splitlines():
    if "Offdiagonal" in line:
        print(line.rsplit(": ", 1)[-1])
```

```text
exit status 2
Offdiagonal site terms are not implemented in this SSE code.
```

The message comes from `dirloop_sse` (layer 2), after the model library (layer 4) has reported a term the program cannot sample. The same parameters work in `fulldiag` or `sparsediag`. `loop` runs too, but with a sign problem: for these parameters the average sign is 0.69, at `T = 0.1` it is 0.02, and with `Gamma = 1` as well the energy is `nan`.

## 9. Summary

- `LATTICE` and `MODEL` are names in `lattices.xml` and `models.xml`, read by the lattice and model libraries in layer 4. `LATTICE_LIBRARY` and `MODEL_LIBRARY` point to your own files instead.
- A model file is a Hamiltonian written with the operators of a basis: `SITEBASIS` → `BASIS` → `HAMILTONIAN` with `SITETERM` and `BONDTERM`.
- Programs ask the libraries for what they need: a matrix (`fulldiag`), loop-cluster weights (`loop`), SSE vertices (`dirloop_sse`). The physics is the same, so the answers agree.
- Each program decides which models it supports, and says so when it cannot run one.

**Next:** [Inside ALPS 3: Which framework runs your program?](../inside03/) compares the scheduler and parapack frameworks: their files, checkpoints and restarts, and parallel runs.
