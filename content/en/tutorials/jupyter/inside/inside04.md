---
title: "Inside ALPS 4: Programs that feed programs"
linkTitle: "Inside ALPS 4: Programs that feed programs"
description: "Follow the data of a DMFT calculation from dmft through the ct-hyb-segment impurity solver to maxent."
toc: true
math: true
weight: 4
cascade:
    type: docs
---
Some calculations need more than one ALPS program. In dynamical mean-field theory (DMFT), the `dmft` program runs a self-consistency loop and calls an **impurity solver**, a separate program, at every iteration. Afterwards `maxent` turns the imaginary-time Green's function into a spectrum on the real-frequency axis. This notebook follows the data through that chain: what each program writes, what the next one reads, and how to run one link of the chain by hand.

**You will learn**

- how `dmft` and its impurity solver hand data to each other through HDF5 files;
- what the files of a DMFT run contain, iteration by iteration;
- how to run the impurity solver `ct-hyb-segment` on its own, on the same input `dmft` gave it;
- how to pass the solver's $G(\tau)$ to `maxent`, and how to check the spectrum against the data.

**You need** `pip install pyalps` and `matplotlib`. Tested with pyalps 3.1.0. The whole notebook runs in about a minute. [Inside ALPS 3](../inside03/) explains the mcbase framework that `ct-hyb-segment` is built on.

Download the notebook: [inside-04-programs-feed-programs.ipynb](/codes/inside/inside-04-programs-feed-programs.ipynb)

## 1. The chain on the code map

```text
   parameters (text file)
        │
        ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ dmft                                     layer 2, own driver │
 │   start from the non-interacting G0                          │
 │   repeat:                                                    │
 │     write the impurity problem      ──▶ solver_in.h5         │
 │       (parameters, Δ(τ), U matrix,      /parameters, /Delta  │
 │        orbital energies)                /Umatrix, /MUvector  │
 │                                                              │
 │     run  "ct-hyb-segment in.h5 out.h5" ─────────────────┐    │
 │                                                         ▼    │
 │                              ┌──────────────────────────────┐│
 │                              │ ct-hyb-segment               ││
 │                              │ layer 2, built on mcbase     ││
 │                              │ samples the impurity, writes ││
 │                              │ /G_tau to out.h5             ││
 │                              └──────────────────────────────┘│
 │     read G(τ)                     ◀── solver_out.h5          │
 │     Fourier transform, self-energy, new G0 (self-consistency)│
 │     write G_tau_k, G_omega_k, selfenergy_k, …                │
 │   until G stops changing (CONVERGED) or MAX_IT               │
 └─────────────────────────────────────────────────────────────┘
        │  G(τ)
        ▼
     maxent                                   layer 2
        │
        ▼
     A(ω): the spectral function
```

`dmft` does not link the solver's code. It starts the solver as a separate program with `std::system`, exactly as you would in a terminal, and talks to it only through two HDF5 files: the solver reads its parameters and $\Delta$ from the first and writes `/G_tau` to the second. `SOLVER = hybridization` and `SOLVER = ct-hyb-segment` are two programs that work this way.

```python
import os, re, subprocess
import numpy as np
import matplotlib.pyplot as plt
import pyalps
import pyalps.hdf5 as hdf5

workdir = "inside04"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)
```

## 2. The model and the parameters

We solve the single-band Hubbard model on the Bethe lattice at half filling, a standard DMFT test case. With hopping $t$, the non-interacting density of states is a semicircle of half-width $D = 2t$; we take $t = 1/\sqrt2$, so $D = \sqrt2$, and $U = 3$ at inverse temperature $\beta = 6$.

| Parameter | Read by | Meaning |
| :--- | :--- | :--- |
| `t`, `U`, `BETA`, `MU`, `H`, `FLAVORS`, `SITES` | `dmft` | the lattice model: hopping, interaction, temperature, chemical potential (0 is half filling), field, two spin flavors, one site |
| `OMEGA_LOOP`, `SYMMETRIZATION`, `MAX_IT`, `CONVERGED` | `dmft` | the self-consistency loop: run it in Matsubara frequencies, impose spin and particle-hole symmetry, stop after `MAX_IT` iterations or when $G$ changes by less than `CONVERGED` |
| `N`, `NMATSUBARA` | both | $N+1$ points in imaginary time, and the number of Matsubara frequencies |
| `SOLVER`, `SC_WRITE_DELTA` | `dmft` | which program solves the impurity problem, and pass it the hybridization function $\Delta(\tau)$ |
| `MAX_TIME`, `SWEEPS`, `THERMALIZATION`, `N_MEAS`, `SEED` | the solver | Monte Carlo time per iteration (seconds), steps, and seed; `dmft` translates them to the solver's own names |

```python
parms = {
    "t": 1 / np.sqrt(2), "U": 3.0, "BETA": 6.0, "MU": 0.0, "H": 0.0,
    "FLAVORS": 2, "SITES": 1,
    "OMEGA_LOOP": 1, "SYMMETRIZATION": 1, "MAX_IT": 8, "CONVERGED": 0.005,
    "N": 250, "NMATSUBARA": 250,
    "SOLVER": "ct-hyb-segment", "SC_WRITE_DELTA": 1,
    "MAX_TIME": 3, "SWEEPS": 10**8, "THERMALIZATION": 1000, "N_MEAS": 1000, "SEED": 0,
}
parmfile = pyalps.writeParameterFile("hubbard", parms)
print(open(parmfile).read())
```

```text
t = 0.7071067811865475
U = 3.0
BETA = 6.0
MU = 0.0
H = 0.0
FLAVORS = 2
SITES = 1
OMEGA_LOOP = 1
SYMMETRIZATION = 1
MAX_IT = 8
CONVERGED = 0.005
N = 250
NMATSUBARA = 250
SOLVER = "ct-hyb-segment"
SC_WRITE_DELTA = 1
MAX_TIME = 3
SWEEPS = 100000000
THERMALIZATION = 1000
N_MEAS = 1000
SEED = 0
```

`dmft` reads a plain text file of `name = value` lines, not an XML job: it is not built on the scheduler or on parapack.

`dmft` has to find the solver program. It looks in the folder given by the environment variable `ALPS_BIN_PATH`. `pyalps.runDMFT(parmfile)` sets it to the package's `bin/` folder and runs `dmft`; here we do the same with `subprocess`, to keep the log. (In a terminal, set `ALPS_BIN_PATH` yourself, together with `PATH` and `ALPS_XML_PATH` from [Inside ALPS 1](../inside01/).)

```python
dmft = pyalps.check_existence("dmft")
env = dict(os.environ, ALPS_BIN_PATH=os.path.dirname(dmft))
log = subprocess.run([dmft, parmfile], env=env,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout.splitlines()
print(len(log), "lines of log")
```

```text
801 lines of log
```

## 3. Read the log

The log mixes the messages of `dmft` and of every solver run it started. The lines from `dmft` itself tell the story of the loop:

```python
for line in log:
    if line.startswith(("starting iteration", "dmft:", "convergence loop", "DMFT loop")):
        print(line)
    elif line.startswith("Calling external solver"):
        command = line.split(" as: ")[1]
        print("    runs:", os.path.basename(command.split('"')[1]), *command.split()[1:])
```

```text
starting iteration nr. 1
dmft: MU is measured from half filling: the impurity solver gets the orbital energy MU + sum_j U(f,j)/2 for flavor f, so MU = 0 is half filling for every flavor. Orbital energies: 1.5 1.5
    runs: ct-hyb-segment alps_external_solver_in_QudWxb alps_external_solver_out_ZWfVRp
starting iteration nr. 2
    runs: ct-hyb-segment alps_external_solver_in_9HTuCl alps_external_solver_out_HhiQHA
convergence loop: max diff in dressed Green (Matsubara freq): 0.0740482	(convergency criterion: 0.005)
starting iteration nr. 3
    runs: ct-hyb-segment alps_external_solver_in_zIH9zq alps_external_solver_out_q301UW
convergence loop: max diff in dressed Green (Matsubara freq): 0.0411204	(convergency criterion: 0.005)
starting iteration nr. 4
    runs: ct-hyb-segment alps_external_solver_in_pYobmx alps_external_solver_out_vDDKdo
convergence loop: max diff in dressed Green (Matsubara freq): 0.0211146	(convergency criterion: 0.005)
starting iteration nr. 5
    runs: ct-hyb-segment alps_external_solver_in_gK2zTj alps_external_solver_out_Q9hiOC
convergence loop: max diff in dressed Green (Matsubara freq): 0.0101691	(convergency criterion: 0.005)
starting iteration nr. 6
    runs: ct-hyb-segment alps_external_solver_in_GlBY3O alps_external_solver_out_1hYWjX
convergence loop: max diff in dressed Green (Matsubara freq): 0.00518749	(convergency criterion: 0.005)
starting iteration nr. 7
    runs: ct-hyb-segment alps_external_solver_in_YgFRjo alps_external_solver_out_ZK8QoJ
convergence loop: max diff in dressed Green (Matsubara freq): 0.00158714	(convergency criterion: 0.005)
DMFT loop converged after 7 iterations: max diff 0.00158714 <= CONVERGED = 0.005.
```

- `dmft: MU is measured from half filling …` — `dmft` translates its parameters for the solver. The solver gets orbital energies of $U/2 = 1.5$, which is half filling.
- `runs: ct-hyb-segment alps_external_solver_in_… alps_external_solver_out_…` — each iteration starts the solver as a new process, with an input and an output HDF5 file named after a temporary file. `dmft` deletes both after reading them; with the parameter `TMPNAME = name` it uses `name.in.h5` and `name.out.h5` instead.
- `convergence loop: max diff …` — the largest change of $G(i\omega_n)$ between two iterations. When it drops below `CONVERGED`, the loop stops.

Between the `dmft` lines, each solver run prints its own log, starting like this:

```python
start = next(i for i, l in enumerate(log) if l.startswith("Calling external solver"))
print("\n".join(l for l in log[start + 1:start + 40] if l.strip() and not l.startswith("*"))[:2500])
```

```text
Warning::parameter U_MATRIX exists, ignoring parameter U
(effective) U matrix with 2 orbitals: 
0 3 
3 0 
(effective) chemical potential with 2 orbitals: 
1.5 1.5 
local configuration: 
0 empty
1 empty
the hybridization function is: 
0 -0.25 -0.25 
1 -0.246668 -0.246668 
2 -0.243407 -0.243407 
3 -0.240214 -0.240214 
4 -0.237089 -0.237089 
5 -0.234029 -0.234029 
6 -0.231034 -0.231034 
7 -0.228102 -0.228102 
8 -0.225231 -0.225231 
9 -0.22242 -0.22242 
... *** etc *** ...
250 -0.25 -0.25 
Hybridization Expansion Simulation CT-HYB
Part of the ALPS DMFT Project
Usage requires citation of the ALPS CT-HYB paper and the ALPS paper
Refer to the documentation for more information.
process 0 starting simulation
based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt
```

## 4. The files of the loop

`dmft` writes text files for every iteration $k$, and the last ones again without the number:

```python
files = sorted(os.listdir("."))
iterations = max(int(m.group(1)) for f in files if (m := re.fullmatch(r"G_tau_(\d+)", f)))
print("iterations:", iterations)
print([f for f in files if not re.search(r"_\d+$", f)])
print([f for f in files if f.endswith("_1")])
```

```text
iterations: 7
['Delta_itime.dat', 'G0omega_output', 'G_omega', 'G_tau', 'Im_delta_matsubara.dat', 'hubbard', 'hubbard.h5']
['G0_omega_1', 'G0_omegareal_1', 'G0_tau_1', 'G_omega_1', 'G_omegareal_1', 'G_tau_1', 'selfenergy_1']
```

| File | Content (columns) |
| :--- | :--- |
| `G0_omega_k`, `G0_tau_k` | the bath Green's function $\mathcal{G}_0$ that defines the impurity problem of iteration $k$ |
| `G_tau_k` | the impurity $G(\tau)$ the solver returned: $\tau$, then one column per flavor |
| `G_omega_k` | its Fourier transform: $\omega_n$, then $\mathrm{Im}\,G(i\omega_n)$ per flavor |
| `selfenergy_k` | $\Sigma(i\omega_n) = \mathcal{G}_0^{-1} - G^{-1}$: $\omega_n$, then $\mathrm{Re}$ and $\mathrm{Im}$ per flavor |
| `Delta_itime.dat` | the hybridization function $\Delta(\tau)$ passed to the solver in the **last** iteration |
| `G0omega_output` | the last $\mathcal{G}_0$, to continue with `G0OMEGA_INPUT = G0omega_output` |
| `hubbard.h5` | the parameters and every iteration in HDF5 |

Plotting $G(\tau)$ and $\Sigma(i\omega_n)$ for each iteration shows the loop converging:

```python
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
for k in range(1, iterations + 1):
    g = np.loadtxt(f"G_tau_{k}")
    s = np.loadtxt(f"selfenergy_{k}")
    color = plt.cm.viridis(k / iterations)
    ax1.plot(g[:, 0], g[:, 1], color=color, label=f"iteration {k}")
    ax2.plot(s[:30, 0], s[:30, 2], "o-", ms=3, color=color)
ax1.set(xlabel=r"$\tau$", ylabel=r"$G(\tau)$", title="impurity Green's function")
ax2.set(xlabel=r"$\omega_n$", ylabel=r"Im $\Sigma(i\omega_n)$", title="self-energy")
ax1.legend(fontsize=8)
plt.tight_layout()
plt.show()
```

![](/figs/inside/inside-04-programs-feed-programs-1.png)

The first iteration starts from the non-interacting bath, so $|G(\beta/2)|$ is too large: too much weight near $\omega = 0$. The later curves lie on top of each other. $G(0) = G(\beta) = -1/2$ at every iteration, as required at half filling.

## 5. Run the solver by hand

To see that the solver is an ordinary program, we give `ct-hyb-segment` the impurity problem of the last iteration ourselves. `Delta_itime.dat` holds $\Delta(\tau)$: one row per $\tau$ point, with $\tau$ and then one column per flavor. This is the text format the solver reads (it uses the first column only as a label).

`ct-hyb-segment` reads an INI file. Its `MU` is measured from half filling, as in `dmft`, so `MU = 0` gives the same orbital energy $U/2$ that `dmft` passed. Options of the Monte Carlo part carry the prefix `cthyb.`. The results go to `sim.h5`.

```python
with open("impurity.ini", "w") as f:
    f.write(f'''BETA = {parms["BETA"]}
U = {parms["U"]}
MU = 0
FLAVORS = 2
N = {parms["N"]}
NMATSUBARA = {parms["NMATSUBARA"]}
MAX_TIME = 10
SEED = 1
cthyb.DELTA = "Delta_itime.dat"
cthyb.N_MEAS = 10
cthyb.SWEEPS = 1000000000
cthyb.THERMALIZATION = 10000
''')

run = subprocess.run([pyalps.check_existence("ct-hyb-segment"), "impurity.ini"],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print("exit status", run.returncode)
print("new files:", sorted(set(os.listdir(".")) - set(files) - {"impurity.ini"}))
```

```text
exit status 0
new files: ['Fw.dat', 'Gw.dat', 'Sw.dat', 'sim.h5']
```

`sim.h5` is the same kind of file `dmft` reads after each solver run. `/G_tau/0/mean/value` is $G(\tau)$ for flavor 0; `/simulation/results` holds the Monte Carlo observables with error bars, among them `g_0` (the measured $G(\tau)$ with its errors) and the densities.

```python
ar = hdf5.archive("sim.h5", "r")
print("top level:", ar.list_children("/"))
print("results:  ", ar.list_children("/simulation/results")[:10], "…")

G = (ar["/G_tau/0/mean/value"] + ar["/G_tau/1/mean/value"]) / 2          # average the two spins
dG = np.hypot(ar["/simulation/results/g_0/mean/error"],
              ar["/simulation/results/g_1/mean/error"]) / 2
dG[0], dG[-1] = dG[1], dG[-2]       # the end points are fixed by the density; use the neighbours' errors
for f in (0, 1):
    n, dn = ar[f"/simulation/results/density_{f}/mean/value"], ar[f"/simulation/results/density_{f}/mean/error"]
    print(f"density of flavor {f}: {n:.4f} ± {dn:.4f}")
```

```text
top level: ['parameters', 'simulation', 'G_omega', 'F_omega', 'G_tau', 'S_omega']
results:   ['order_1', 'gw_re_1', 'density_0', 'density_1', 'g_1', 'gw_re_0', 'order_histogram_1', 'gw_im_0', 'g_0', 'order_histogram_total'] …
density of flavor 0: 0.5014 ± 0.0062
density of flavor 1: 0.4984 ± 0.0062
```

Both densities are $1/2$ within the error bars: the solver is at half filling. Compare its $G(\tau)$ with the one `dmft` got from its own solver run in the last iteration:

```python
tau, G_dmft = np.loadtxt(f"G_tau_{iterations}", usecols=(0, 1), unpack=True)
mid = len(tau) // 2
dev = (G - G_dmft) / dG
print(f"G(beta/2): by hand {G[mid]:.4f} ± {dG[mid]:.4f}   from dmft {G_dmft[mid]:.4f}")
print(f"points within 2 error bars: {np.mean(abs(dev) < 2):.0%}")

plt.figure(figsize=(5, 3.5))
plt.errorbar(tau, G, dG, fmt=".", ms=2, lw=0.5, label="ct-hyb-segment by hand")
plt.plot(tau, G_dmft, "r-", label=f"dmft, iteration {iterations}")
plt.xlabel(r"$\tau$"); plt.ylabel(r"$G(\tau)$"); plt.legend()
plt.show()
```

```text
G(beta/2): by hand -0.0766 ± 0.0042   from dmft -0.0735
points within 2 error bars: 96%
```

![](/figs/inside/inside-04-programs-feed-programs-2.png)

The two agree within the Monte Carlo errors: given the same $\Delta(\tau)$, the solver computes the same $G(\tau)$ whether `dmft` starts it or you do. (The `dmft` curve is smoother because `dmft` averages over spin and particle-hole symmetry, with `SYMMETRIZATION = 1`.)

The solver is also available inside Python, without a separate process: `pyalps.cthyb_segment.solve(parameters)` calls the same C++ code through a compiled extension (layer 1 of the code map). Its parameters are the same as in the INI file.

## 6. From $G(\tau)$ to a spectrum with `maxent`

$G(\tau)$ is related to the spectral function $A(\omega)$ by

$$G(\tau) = -\int d\omega\, \frac{e^{-\tau\omega}}{1 + e^{-\beta\omega}}\, A(\omega).$$

Recovering $A(\omega)$ from noisy $G(\tau)$ is ill-posed; `maxent` picks the most probable smooth spectrum that fits the data within their error bars. It needs the error bars, which is why we use the solver's own output instead of `dmft`'s text files. `maxent` reads data as rows of index, value and error, on $N+1$ uniform points from $0$ to $\beta$.

```python
import pyalps.maxent

np.savetxt("Gtau_for_maxent.dat", np.column_stack([np.arange(len(G)), G, dG]),
           fmt=["%d", "%.12e", "%.12e"])

pyalps.maxent.AnalyticContinuation({
    "BETA": parms["BETA"],
    "NDAT": len(G),
    "DATA": "Gtau_for_maxent.dat",
    "OMEGA_MAX": 6.0,
    "NFREQ": 400,
    "TEXT_OUTPUT": True,
    "BASENAME": "spectrum",
})
print("maxent wrote:", sorted(f for f in os.listdir(".") if f.startswith("spectrum")))
```

```text
Using flat default model
using kernel fermionic in domain time without ph symmetry
# 0	9101.26
# 1	5747.34
# 2	3506.45
# 3	2100.18
# 4	1094.61
# 5	521.512
# 6	233.58
# 7	98.7564
# 8	39.0738
# 9	14.4982
# 10	5.0815
# 11	1.69688
# 12	0.531149
# 13	0.158095
minimal chi2: 0.9335
based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS maximum entropy analytic continuation         *
* (CQMP/Maxent):                                                               *
* Framework: [1]; Algorithm: [2], [3]; Implementation: [4]                     *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] R. K. Bryan, European Biophysics Journal 18, 165 (1990).                 *
* [3] M. Jarrell, J. E. Gubernatis, Physics Reports 269, 133 (1996).           *
* [4] R. Levy, J. P. F. LeBlanc, E. Gull, Computer Physics Communications 215, *
*     149 (2017).                                                              *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

posterior probability of the default model: 3.37625e-70
maxent wrote: ['spectrum.avspec.dat', 'spectrum.chi2.dat', 'spectrum.chispec.dat', 'spectrum.fits.dat', 'spectrum.maxspec.dat', 'spectrum.out.h5', 'spectrum.prob.dat', 'spectrum.spex.dat']
[... 47 more lines ...]
alpha it: 46	Q = 0.5chi^2-\alpha*entropy: 118.782	norm: 1.00321	
alpha it: 47	Q = 0.5chi^2-\alpha*entropy: 118.723	norm: 1.00296	
alpha it: 48	Q = 0.5chi^2-\alpha*entropy: 118.671	norm: 1.00274	
alpha it: 49	Q = 0.5chi^2-\alpha*entropy: 118.626	norm: 1.00255	
alpha it: 50	Q = 0.5chi^2-\alpha*entropy: 118.587	norm: 1.00239	
alpha it: 51	Q = 0.5chi^2-\alpha*entropy: 118.553	norm: 1.00226	
alpha it: 52	Q = 0.5chi^2-\alpha*entropy: 118.523	norm: 1.00214	
alpha it: 53	Q = 0.5chi^2-\alpha*entropy: 118.497	norm: 1.00205	
alpha it: 54	Q = 0.5chi^2-\alpha*entropy: 118.475	norm: 1.00197	
alpha it: 55	Q = 0.5chi^2-\alpha*entropy: 118.456	norm: 1.00191	
alpha it: 56	Q = 0.5chi^2-\alpha*entropy: 118.44	norm: 1.00187	
alpha it: 57	Q = 0.5chi^2-\alpha*entropy: 118.426	norm: 1.00183	
alpha it: 58	Q = 0.5chi^2-\alpha*entropy: 118.414	norm: 1.00181	
alpha it: 59	Q = 0.5chi^2-\alpha*entropy: 118.403	norm: 1.00179	
Ng: 9.22631
```

`maxent` prints the singular values of its kernel and its progress for each $\alpha$. It is a separate program too (`maxent spectrum.in.h5` from a terminal); `pyalps.maxent.AnalyticContinuation` runs the same code inside Python. `spectrum.avspec.dat` holds the spectrum averaged over the regularization parameter $\alpha$, with columns $\omega$, $A(\omega)$ and the default model.

```python
w, A, default = np.loadtxt("spectrum.avspec.dat", unpack=True)
dw = w[1] - w[0]

plt.figure(figsize=(5, 3.5))
plt.plot(w, A, label="DMFT + MaxEnt, U = 3")
D = np.sqrt(2)
w0 = np.linspace(-D, D, 400)
plt.plot(w0, 2 / (np.pi * D**2) * np.sqrt(D**2 - w0**2), "k--", lw=1, label="U = 0 (semicircle)")
plt.xlabel(r"$\omega$"); plt.ylabel(r"$A(\omega)$"); plt.legend(loc="upper right", fontsize=8); plt.xlim(-5, 5)
plt.show()

print(f"total weight  ∫A dω = {A.sum() * dw:.3f}   (should be close to 1)")
```

![](/figs/inside/inside-04-programs-feed-programs-3.png)

```text
total weight  ∫A dω = 1.016   (should be close to 1)
```

Compared with the non-interacting semicircle, the interaction has moved weight away from $\omega = 0$ into two broad side peaks: at $U = 3 \approx 2.1\,D$ and this temperature the system is close to the Mott crossover. Finer structure, such as a narrow quasiparticle peak or sharp Hubbard bands, would need smaller error bars: MaxEnt shows only what the data support.

**Check the spectrum against the data.** A spectrum is only as good as its fit. Inserting $A(\omega)$ back into the kernel must reproduce the $G(\tau)$ that went in, within its error bars:

```python
K = -np.exp(-np.outer(tau, w)) / (1 + np.exp(-parms["BETA"] * w))
G_back = K @ A * dw
chi2 = np.mean(((G_back - G) / dG) ** 2)
print(f"G(beta/2): data {G[mid]:.4f} ± {dG[mid]:.4f}   from the spectrum {G_back[mid]:.4f}")
print(f"mean squared deviation in units of the error bars: {chi2:.2f}   (about 1 for a good fit)")
```

```text
G(beta/2): data -0.0766 ± 0.0042   from the spectrum -0.0724
mean squared deviation in units of the error bars: 0.98   (about 1 for a good fit)
```

## 7. Summary

```text
 hubbard (text parameters)
   │  dmft  ──writes──▶ solver_in.h5 ──▶ ct-hyb-segment ──▶ solver_out.h5 ──reads──▶ dmft    × iterations
   │                                     (or: hybridization, or your own program)
   ▼
 G_tau_k, G_omega_k, selfenergy_k, Delta_itime.dat, hubbard.h5
   │  ct-hyb-segment impurity.ini   (one link of the chain, by hand)
   ▼
 sim.h5 : G(τ) with error bars
   │  maxent
   ▼
 spectrum.avspec.dat : A(ω)
```

- `dmft` is a driver: it does the self-consistency and leaves the impurity problem to a separate program, connected only by HDF5 files with fixed paths (`/parameters`, `/Delta`, `/G_tau`).
- Each link can be run on its own. This is how you test a solver, continue a calculation, or replace one program in the chain.
- Programs from different frameworks work together because they share the file formats of layer 4 (HDF5, ALPS parameters), not because they share code.
- Analytic continuation needs error bars, so give `maxent` the solver's Monte Carlo output, and always check that the spectrum reproduces the data.
