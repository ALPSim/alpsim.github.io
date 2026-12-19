---
title: CT-HYB Segment Solver
linkTitle: CT-HYB-SEGMENT
description: "The ct-hyb-segment program: the continuous-time hybridization expansion impurity solver in the segment picture."
math: true
weight: 20
---

`ct-hyb-segment` solves quantum impurity problems by continuous-time quantum Monte Carlo, expanding in the hybridization $\Delta$ between the impurity and its bath. The impurity has `FLAVORS` spin-orbitals with density-density interactions,

$$H_\text{loc} = -\sum_i \mu_i n_i + \frac12 \sum_{i \ne j} U_{ij} n_i n_j ,$$

and each flavor has its own hybridization function $\Delta_i(\tau)$, which encodes the bath. Because $H_\text{loc}$ commutes with every $n_i$, a configuration is a set of segments in imaginary time during which an orbital is occupied, and the weight of the local part is computed from the lengths and overlaps of the segments. This makes the solver fast, and efficient at strong coupling and low temperature, where the expansion order stays small.

The solver measures the Green's function $G(\tau)$ and, by default, $G(i\omega_n)$ and the self-energy $\Sigma(i\omega_n)$ with an improved estimator. It can also measure Legendre coefficients, density-density correlation functions, sector statistics and two-particle Green's functions, and it supports retarded (frequency-dependent) interactions.

It cannot treat interactions other than density-density (spin flip and pair hopping) or off-diagonal hybridization functions. `ct-hyb-segment` is the implementation described by Hafermann, Werner and Gull, and it descends from the same code as the `hybridization` solver of the [`dmft`](../dmft) program.

## An example

An Anderson impurity with two bath levels at $\varepsilon = \pm 1$, each coupled with $V = 0.5$, has

$$\Delta(\tau) = -\sum_k V_k^2 \frac{e^{-\varepsilon_k \tau}}{1 + e^{-\beta\varepsilon_k}}.$$

This script tabulates $\Delta(\tau)$ for both spins and runs the solver for 30 seconds at $U = 2$, $\beta = 10$, slightly away from half filling:

```python
import numpy as np
import pyalps.cthyb_segment

# Two bath levels at -1 and 1, each coupled with V = 0.5
beta, N = 10.0, 1000
eps, V = np.array([-1.0, 1.0]), np.array([0.5, 0.5])

# Delta(tau) = -sum_k V_k^2 exp(-eps_k tau) / (1 + exp(-beta eps_k)) on N+1 points
tau = np.linspace(0, beta, N + 1)
delta = -(V**2 * np.exp(-np.outer(tau, eps)) / (1 + np.exp(-beta * eps))).sum(axis=1)

# Rows: index, Delta for flavor 0 (spin up), Delta for flavor 1 (spin down)
np.savetxt("delta.dat", np.column_stack([np.arange(N + 1), delta, delta]),
           fmt=["%d", "%.15e", "%.15e"])

pyalps.cthyb_segment.solve({
    "BETA": beta,
    "U": 2.0,
    "MU": 0.5,                    # relative to half filling: the level is at -(MU + U/2)
    "FLAVORS": 2,
    "N": N,
    "NMATSUBARA": 50,
    "MAX_TIME": 30,
    "cthyb.DELTA": "delta.dat",
    "cthyb.N_MEAS": 10,
    "cthyb.SWEEPS": 10**9,        # stop on MAX_TIME
    "cthyb.THERMALIZATION": 10000,
    "cthyb.TEXT_OUTPUT": True,
    "BASENAME": "anderson",
})
```

The solver prints the interaction matrix and the chemical potential it uses, the hybridization function it has read, and the parameters. The results are in `anderson.out.h5`, and in text files in the working directory. To print the densities and the lowest Matsubara frequency of the self-energy:

```python
import numpy as np

print(open("observables.dat").read().strip())
w, *S = np.loadtxt("Sw.dat")[0]
print(f"Sigma(i omega_0) = {S[0]:.3f} {S[1]:+.3f}i")
```

```text
n0=0.549044;
n1=0.547448;
Sigma(i omega_0) = 1.646 -0.561i
```

The model has six orbitals (the impurity and two bath levels, with two spins), so it can also be solved exactly: $\langle n \rangle = 0.5484$ and $\Sigma(i\omega_0) = 1.646 - 0.558i$. The Monte Carlo values differ from run to run within their statistical errors.

### From the command line

`ct-hyb-segment` reads a parameter file in INI format, with parameters on the command line overriding it:

```ini
BETA = 10
U = 2
MU = 0.5
FLAVORS = 2
N = 1000
NMATSUBARA = 50
MAX_TIME = 30
cthyb.DELTA = "delta.dat"
cthyb.N_MEAS = 10
cthyb.SWEEPS = 1000000000
cthyb.THERMALIZATION = 10000
```

```ShellSession
ct-hyb-segment parm.ini
ct-hyb-segment parm.ini MU=0
```

The results are written to `sim.h5`. `ct-hyb-segment --help` lists all parameters and `ct-hyb-segment --citations` the papers to cite. A second form, `ct-hyb-segment input.h5 output.h5`, reads the parameters from `/parameters` of `input.h5`; this is how the `dmft` program calls it. When ALPS is built with MPI, every process runs its own Markov chain and the results are combined.

### In a DMFT calculation

The [`dmft`](../dmft) program uses this solver with `SOLVER = ct-hyb-segment`. Give the parameters as for the `hybridization` solver (`SWEEPS`, `THERMALIZATION`, `N_MEAS`, `MU`, ...): `dmft` translates them, including the different meaning of `MU` and of a sweep, and passes the interaction matrix and orbital energies of the loop to the solver. In Python, `pyalps.cthyb_segment_compat.solve` does the same translation for parameters written for `pyalps.cthyb`, and the `hybridization` and `dmft` tutorials run on this solver when the environment variable `ALPS_CTHYB_SOLVER=ct-hyb-segment` is set.

## Input

### Hybridization function

`cthyb.DELTA` names a file with $\Delta_i(\tau)$ for every flavor on the $N + 1$ points $\tau_n = n\beta/N$, $n = 0, \ldots, N$. In a text file each row holds a label (the index or $\tau$; it is not used) and one value per flavor. With `cthyb.DELTA_IN_HDF5 = true` the file is HDF5, with either one array `/Delta` of `FLAVORS`$\times(N+1)$ values, flavor by flavor, or one array `/Delta_i` per flavor.

$\Delta(\tau)$ must be negative everywhere; the solver stops if it is not. Orbital energies and double-counting terms do not belong in $\Delta$; give them through `MU` or `MU_VECTOR`. When $\Delta(\tau)$ becomes as small as the machine precision, for example in a deeply insulating or completely filled orbital, the results become noisy.

### Interaction

Without `U_MATRIX`, the solver builds $U_{ij}$ from `U`, `Uprime` and `cthyb.J`, for flavors ordered $1\!\uparrow, 1\!\downarrow, 2\!\uparrow, 2\!\downarrow, \ldots$ (so `FLAVORS` must be even):

| Pair of flavors | $U_{ij}$ |
| :-- | :-- |
| Same orbital, opposite spins | `U` |
| Different orbitals, opposite spins | `Uprime` |
| Different orbitals, same spin | `Uprime` − `cthyb.J` |

`Uprime` and `cthyb.J` default to 0. For example, `U = 4`, `Uprime = 3.6`, `cthyb.J = 0.2` and `FLAVORS = 4` give

```text
0 4 3.4 3.6
4 0 3.6 3.4
3.4 3.6 0 4
3.6 3.4 4 0
```

Any other density-density interaction can be given in full: `U_MATRIX` names a text file with the `FLAVORS`$\times$`FLAVORS` matrix, row by row, or, with `UMATRIX_IN_HDF5 = true`, an HDF5 file with the array `/Umatrix`.

### Chemical potential

`MU` is measured from half filling of a single orbital: the solver uses $\mu_i = $ `MU` $+ U/2$ for every flavor, so `MU = 0` is half filling for one orbital with two spins. With several orbitals, half filling is at $\mu_i = \frac12 \sum_j U_{ij}$, which is 5.5 for the matrix above, so `MU = 3.5` there. `MU` requires `U`.

`MU_VECTOR` gives the orbital energies $\mu_i$ directly, with no shift: a text file with one value per flavor, or, with `MU_IN_HDF5 = true`, an HDF5 file with the array `/MUvector`. Use it with `U_MATRIX`, for crystal fields and for double-counting terms.

### Retarded interaction

`cthyb.RET_INT_K` names a file with the twice-integrated retarded interaction $K(\tau)$ and its derivative $K'(\tau)$ on the $N + 1$ points: three columns, a label, $K$ and $K'$, or with `cthyb.K_IN_HDF5 = true` the arrays `/Ret_int_K` and `/Ret_int_Kp`. $K$ is the same for all flavors, positive, and zero at $\tau = 0$ and $\beta$. The solver shifts $U_{ij} \to U_{ij} - 2K'(0^+)$ for $i \ne j$ and $\mu_i \to \mu_i + K'(0^+)$ and prints the effective values. The method is described by Werner and Millis.

## Parameters

### Required

| **Name** | **Description** |
| :------- | :-------------- |
| BETA | Inverse temperature. |
| FLAVORS | Number of spin-orbitals. |
| N | Number of imaginary-time intervals; $\Delta$, $K$ and $G(\tau)$ have $N + 1$ points. |
| U, or U_MATRIX | Interaction (see [Interaction](#interaction)). |
| MU, or MU_VECTOR | Chemical potential (see [Chemical potential](#chemical-potential)). |
| cthyb.DELTA | Hybridization function file. |
| cthyb.SWEEPS | Number of updates after thermalization. Usually set very large, to stop on `MAX_TIME`. |
| cthyb.THERMALIZATION | Number of thermalization updates. |
| cthyb.N_MEAS | Number of updates between measurements. |
| MAX_TIME | Run time in seconds. |

A sweep here is a single update. This differs from the `hybridization` solver, where a sweep is `N_MEAS` updates.

### Model and input files

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| Uprime | 0 | Interaction between different orbitals. |
| cthyb.J | 0 | Hund's coupling of the density-density interaction. |
| UMATRIX_IN_HDF5, MU_IN_HDF5 | false | `U_MATRIX` or `MU_VECTOR` is an HDF5 file. |
| cthyb.DELTA_IN_HDF5 | false | `cthyb.DELTA` is an HDF5 file. |
| cthyb.RET_INT_K, cthyb.K_IN_HDF5 | | Retarded interaction file, and whether it is HDF5. |
| SEED | 42 | Random number seed. |

### Measurements

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| NMATSUBARA | 40 | Number of Matsubara frequencies for $G(i\omega_n)$ and $\Sigma(i\omega_n)$. |
| cthyb.MEASURE_freq | true | Measure $G(i\omega_n)$, $F(i\omega_n)$ and $\Sigma = F/G$. |
| cthyb.MEASURE_legendre, cthyb.N_LEGENDRE | false, 0 | Measure $G$ in Legendre coefficients, which filters the noise. |
| cthyb.MEASURE_nn | false | Equal-time density-density correlations $\langle n_i n_j \rangle$. |
| cthyb.MEASURE_nnt, cthyb.N_nn | false, 0 | $\langle n_i(\tau) n_j(0) \rangle$ on `cthyb.N_nn` + 1 points. |
| cthyb.MEASURE_nnw, cthyb.N_W | false, 0 | The same at bosonic Matsubara frequencies. |
| cthyb.MEASURE_sector_statistics | false | Probabilities of the impurity occupation states. |
| cthyb.MEASURE_g2w, cthyb.MEASURE_h2w, cthyb.N_w2, cthyb.N_W | false | Two-particle Green's functions at fermionic and bosonic frequencies. |
| cthyb.COMPUTE_VERTEX | false | Compute the vertex from the two-particle functions. |
| cthyb.N_HISTOGRAM_ORDERS | 200 | Length of the histogram of expansion orders. |
| cthyb.TEXT_OUTPUT | false | Also write text files. |
| VERBOSE | false | Print more. |

## Output

The HDF5 output file (`BASENAME.out.h5` from Python, `sim.h5` or the given file from the command line) contains

| **Path** | **Content** |
| :------- | :---------- |
| `/G_tau/i/mean/value` | $G_i(\tau)$ on $N + 1$ points; the end points are $-(1 - n_i)$ and $-n_i$. |
| `/G_omega/i/mean/value`, `/S_omega/i/mean/value`, `/F_omega/i/mean/value` | $G_i(i\omega_n)$, $\Sigma_i(i\omega_n)$ and $F_i(i\omega_n)$, as real and imaginary parts. |
| `/G_l_tau`, `/G_l_omega`, `/S_l_omega`, ... | The same from the Legendre coefficients, with `cthyb.MEASURE_legendre`. |
| `/simulation/results/` | The Monte Carlo observables with error bars: `density_i`, `order_i`, `Sign`, `g_i`, ... |

With `cthyb.MEASURE_freq` (the default), the text files `Gw.dat`, `Fw.dat` and `Sw.dat` are always written, with one row per frequency: $\omega_n$, then the real and imaginary part for each flavor. With `cthyb.TEXT_OUTPUT`, the solver also writes `Gt.dat` ($G(\tau)$), `observables.dat` (densities), `orders.dat` (histograms of the expansion order) and `simulation.dat` (sign, mean expansion order per flavor and acceptance rates), as well as text files for the other measurements.

## Checks

- **The sign** (`Sign` in the results, the "average sign" in `simulation.dat`) is 1 for diagonal hybridization functions and density-density interactions.
- **The expansion order** sets the cost. It grows with $\beta$ and with the hybridization, and decreases with $U$; `N_HISTOGRAM_ORDERS` must exceed the largest orders that occur.
- **$\Sigma(i\omega_n)$ is noisy at high frequencies**, even with the improved estimator. In a DMFT loop, replace its tail with the high-frequency expansion, or use the Legendre measurement.
- **Error bars.** Run long enough that the error bars of `density_i` and $G(\tau)$ in `/simulation/results` are small compared with the effects you study.

## Citing

Cite the papers on the hybridization expansion by Werner et al., the review by Gull et al., and the implementation by Hafermann, Werner and Gull. `ct-hyb-segment --citations` prints the full list, which is also on the [citations page](../../../pubs/refs/).

## References

- P. Werner, A. Comanac, L. de' Medici, M. Troyer and A. J. Millis, Continuous-time solver for quantum impurity models, Phys. Rev. Lett. 97, 076405 (2006).
- P. Werner and A. J. Millis, Hybridization expansion impurity solver: General formulation and application to Kondo lattice and two-orbital models, Phys. Rev. B 74, 155107 (2006).
- P. Werner and A. J. Millis, Dynamical screening in correlated electron materials, Phys. Rev. Lett. 104, 146401 (2010).
- E. Gull, A. J. Millis, A. I. Lichtenstein, A. N. Rubtsov, M. Troyer and P. Werner, Continuous-time Monte Carlo methods for quantum impurity models, Rev. Mod. Phys. 83, 349 (2011).
- H. Hafermann, P. Werner and E. Gull, Efficient implementation of the continuous-time hybridization expansion quantum impurity solver, Comput. Phys. Commun. 184, 1280 (2013).
