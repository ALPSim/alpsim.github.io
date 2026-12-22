---
title: Dynamical Cluster Approximation
linkTitle: DCA
description: "The dca program: the self-consistency loop of the dynamical cluster approximation for Hubbard models."
math: true
weight: 10
---

The dynamical cluster approximation (DCA) extends dynamical mean-field theory (DMFT) from a single site to a cluster of $N_c$ sites. The Brillouin zone is divided into $N_c$ patches, one around each cluster momentum $K$, and the self-energy is taken to be constant within each patch: $\Sigma(k, i\omega_n) \approx \Sigma(K, i\omega_n)$. Short-range correlations inside the cluster are treated exactly; longer-range ones are treated in mean field. With $N_c = 1$ the DCA is single-site DMFT, and as $N_c$ grows it approaches the exact solution of the lattice model.

Each iteration of the self-consistency loop:

1. **Coarse-grains** the lattice Green's function over each patch,
   $$\bar G(K, i\omega_n) = \frac{N_c}{N} \sum_{\tilde k} \frac{1}{i\omega_n + \mu - \varepsilon_{K + \tilde k} - \Sigma(K, i\omega_n)},$$
   where $\tilde k$ runs over the momenta of the patch.
2. **Computes the bath** of the cluster: $\mathcal G_0(K, i\omega_n)^{-1} = \bar G(K, i\omega_n)^{-1} + \Sigma(K, i\omega_n)$.
3. **Solves the cluster impurity problem** for $\mathcal G_0$ and the interaction $U$, which gives the cluster Green's function $G(K, i\omega_n)$.
4. **Updates the self-energy**: $\Sigma(K, i\omega_n) = \mathcal G_0(K, i\omega_n)^{-1} - G(K, i\omega_n)^{-1}$.

The loop ends when $G$ stops changing.

## The `dca` program

`dca` runs this loop for Hubbard-type models with nearest-neighbor hopping $t$ and next-nearest-neighbor hopping $t'$, on 1D, 2D and 3D clusters. The dispersion is

| Dimension | $\varepsilon_k$ |
| :-- | :-- |
| 1 | $-2t\cos k - 2t'\cos 2k$ |
| 2 | $-2t(\cos k_x + \cos k_y) - 4t'\cos k_x \cos k_y$ |
| 3 | $-2t(\cos k_x + \cos k_y + \cos k_z) - 4t'(\cos k_x \cos k_y + \cos k_y \cos k_z + \cos k_x \cos k_z)$ |

so $t'$ is the hopping to the second neighbor along the chain in 1D, on both diagonals of each square in 2D, and on the face diagonals in 3D. `dca` supports four frameworks:

| Framework | Parameter | Use |
| :-- | :-- | :-- |
| Normal state | (default) | Paramagnetic, non-superconducting solutions |
| Antiferromagnetic double unit cell | `dca.AFM_SELFCONSISTENCY = true` | Néel order; needs a bipartite cluster |
| Charge-ordered double unit cell | `dca.CO_SELFCONSISTENCY = true` | Checkerboard charge order; needs a bipartite cluster |
| Superconducting (Nambu) | `sc.NAMBU = true` | d-wave pairing |

`dca` does not contain an impurity solver: in every iteration it runs the solver program given by `solver.SOLVER` (see [The impurity solver](#the-impurity-solver) below).

{{< callout type="warning" >}}
**ALPS 3.1.0 has no cluster solver for `dca`.** Its impurity solvers (`hybridization`, `interaction`, `ct-hyb-segment`, `hirschfye`) are single-site solvers for the [`dmft`](../dmft) program and have not been tested with `dca`. You need a cluster solver that follows the interface below. A CT-AUX cluster solver, `ctaux`, has been added to the ALPS development version for the next release.
{{< /callout >}}

## Clusters

The clusters are defined in three files of the ALPS source, in `src/apps/dmft/dca/libcluster/`:

- `cluster.xml`: two-dimensional Betts clusters, from `Betts2D-1A` (one site) through `Betts2D-4A`, `Betts2D-8A`, ... to `Betts2D-256A`. It also holds the `Betts3D` and `Kent3D` clusters of `cluster3d.xml`, and the three-dimensional `Fuchs3D` clusters, from `Fuchs3D-46B` to `Fuchs3D-1000B`, which are in no other file.
- `cluster1d.xml`: chains, from `Chain1D_1` to `Chain1D_16`.
- `cluster3d.xml`: three-dimensional clusters, from `Betts3D-1A` to `Betts3D-36A`, and `Kent3D-8A` to `Kent3D-102A`.

`dca.LATTICE` is the cluster name, `dca.SITES` its number of sites (the number in the name) and `dca.LATTICE_LIBRARY` the path to the file. A source installation puts the files in `share/alps/dca` of the installation. The `pyalps` package from pip does not contain them; download the one you need from the release, for example:

```ShellSession
curl -LO https://raw.githubusercontent.com/ALPSim/ALPS/v3.1.0/src/apps/dmft/dca/libcluster/cluster.xml
```

## A parameter file

`dca` reads a parameter file in INI format. This one runs the 4-site Betts cluster at $\beta t = 10$. With $t' = 0$, `MU = 0` is half filling for a solver that writes the interaction in particle-hole symmetric form, $U(n_\uparrow n_\downarrow - (n_\uparrow + n_\downarrow)/2)$, as `ctaux` does:

```ini
BETA = 10
MU = 0
U = 4
t = 1
N = 1000
NMATSUBARA = 500
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_omega_in
dca.G0_OMEGA_OUTPUT = G0_omega_out
sc.MAX_IT = 20
solver.SOLVER = /path/to/your/cluster/solver
```

Run it with

```ShellSession
dca parm.ini
```

Any parameter can also be given on the command line, for example `dca parm.ini --U=6`. `dca --help` lists all parameters, and `dca --citations` the papers to cite.

## Parameters

### Model and discretization

| **Name** | **Description** |
| :------- | :-------------- |
| BETA | Inverse temperature. |
| MU | Chemical potential. |
| U | On-site interaction. `dca` uses it for the high-frequency tail of $G$; the solver uses it for the interaction. |
| V | Nearest-neighbor interaction, used for the tail of $G$ (default 0). |
| t | Nearest-neighbor hopping. |
| tprime | Next-nearest-neighbor hopping (default 0). |
| N | Number of imaginary-time points. |
| NMATSUBARA | Number of Matsubara frequencies. |
| FLAVORS | Number of spins or diagonal orbitals (default 2). |

### Cluster and framework

| **Name** | **Description** |
| :------- | :-------------- |
| dca.LATTICE | Name of the cluster, for example `Betts2D-4A`. |
| dca.LATTICE_LIBRARY | Path to the cluster definition file. |
| dca.SITES | Number of cluster sites. |
| dca.L | Number of lattice momenta per patch in each direction, for the coarse-graining. Must be even (Simpson's rule). |
| dca.AFM_SELFCONSISTENCY | Antiferromagnetic double unit cell (default false). |
| dca.H_INIT, dca.H | Staggered magnetic field in the first iteration only, and in every iteration (default 0). |
| dca.CO_SELFCONSISTENCY | Charge-ordered double unit cell (default false). |
| dca.MU_STAG_INIT, dca.MU_STAG | Staggered chemical potential in the first iteration only, and in every iteration (default 0). |
| sc.NAMBU | Superconducting calculation in Nambu space (default false). |
| dca.ETA1_INIT, dca.ETA2_INIT, dca.ETA1, dca.ETA2 | d-wave pairing fields in the first iteration only, and in every iteration (default 0). |

The `_INIT` fields break the symmetry at the start and are switched off after the first iteration, so that the order, if it survives, is spontaneous. They enter only the starting $G_0$, so they are ignored when `dca.G0_OMEGA_INPUT` already exists.

### Self-consistency

| **Name** | **Description** |
| :------- | :-------------- |
| dca.G0_OMEGA_INPUT | File with the starting $\mathcal G_0$. Required; if the file does not exist, `dca` starts from `dca.INITIAL_G0` and writes that starting $\mathcal G_0$ to it. |
| dca.G0_OMEGA_OUTPUT | File to which `dca` writes $\mathcal G_0$ for the next iteration after every iteration. Required. |
| dca.INITIAL_G0 | Starting $\mathcal G_0$ when there is no input file: `FREE` (the coarse-grained non-interacting lattice, default) or `ISOLATED` (the isolated cluster). |
| sc.MAX_IT | Maximum number of iterations (default 1000). |
| sc.SELFCONSISTENCY_CONVERGENCE | Stop when $G$ changes by less than this between iterations (default $10^{-10}$). |
| sc.ADJUST_MU, sc.TARGET_DENSITY | Adjust MU in every iteration to reach the target density (default false). |
| sc.SPIN_SYMMETRIZATION | Average the up and down spins after each solver call (default true). |
| sc.WRITE_ITERATIONS | Write the Green's functions of every iteration (default true). |

### Solver

| **Name** | **Description** |
| :------- | :-------------- |
| solver.SOLVER | Command that starts the impurity solver. It is run by the shell, so it can include an MPI launcher, for example `mpirun -np 12 ctaux`. |
| solver.INFILE_H5GF | File in which `dca` passes $\mathcal G_0$ to the solver (default `alps_solver_in.h5gf`). |
| solver.OUTFILE_H5GF | File in which the solver returns $G$ (default `alps_solver_out.h5gf`). |

## The impurity solver

In each iteration, `dca` writes the parameters at `/parameters`, $\mathcal G_0(K, i\omega_n)$ at `/G0` and $\mathcal G_0(K, \tau)$ at `/G0_tau` to `solver.INFILE_H5GF`, in the ALPS Green's function HDF5 format. It then runs

```ShellSession
<solver.SOLVER> <parameter file> [--NAME=value ...] --MU=<mu>
```

with the same parameter file and command-line parameters as `dca`, and the current chemical potential. The solver must write $G(K, i\omega_n)$ at `/G_omega` and $G(K, \tau)$ at `/G_tau` to `solver.OUTFILE_H5GF`, on the same meshes as $\mathcal G_0$. Both files are removed after each iteration.

To check a setup before using a real solver, run at `U = 0` with a stand-in solver that returns $G = \mathcal G_0$, which is the exact answer there. `dca` should then stop after two iterations with a self-energy of zero:

```python
#!/usr/bin/env python3
# Stand-in solver for U = 0: returns G = G0. Needs h5py.
import h5py

with h5py.File("alps_solver_in.h5gf", "r") as fin, h5py.File("alps_solver_out.h5gf", "w") as fout:
    fin.copy("G0", fout, "G_omega")
    fin.copy("G0_tau", fout, "G_tau")
```

## Output

`dca` prints the change of $G$ in every iteration, and says whether it stopped because the change fell below `sc.SELFCONSISTENCY_CONVERGENCE` or after `sc.MAX_IT` iterations. Usually you run a fixed number of iterations and judge the convergence from the output afterwards. Near a phase transition the loop converges slowly, and many more iterations are needed than far from it.

With `sc.WRITE_ITERATIONS = true`, iteration `n` writes text files `G0_omega_n`, `G0_tau_n`, `G_omega_n`, `G_tau_n` and `selfenergy_n`, and the three Matsubara functions, $G$, $G_0$ and $\Sigma$, to `Greens_n.h5`. The Matsubara functions are symmetrized over the spins and the cluster's point group; `G_tau_n` is the solver's $G(\tau)$ as it returned it.

To continue a run, start `dca` again with `dca.G0_OMEGA_INPUT` set to the previous `dca.G0_OMEGA_OUTPUT`. `dca` refuses a file computed for a different `BETA`, `NMATSUBARA`, cluster or `FLAVORS`. With `sc.MAX_IT = 1` and the same file for both, each call of `dca` runs one iteration and continues from the previous one, which lets you change solver parameters, such as the random seed, between iterations.

{{< callout type="info" >}}
Run each calculation in its own directory. If `dca.G0_OMEGA_INPUT` exists, `dca` starts from it, also when `U`, `MU` or other parameters that it does not check have changed since the file was written.
{{< /callout >}}

## References

When you publish results obtained with `dca`, cite the ALPS release paper on the [Papers](../../../pubs/papers/) page and the papers listed for `dca` on the [Implementation and Algorithm Papers](../../../pubs/refs/#dca) page.

- M. H. Hettler, A. N. Tahvildar-Zadeh, M. Jarrell, T. Pruschke and H. R. Krishnamurthy, Nonlocal dynamical correlations of strongly interacting electron systems, Phys. Rev. B 58, R7475 (1998).
- T. Maier, M. Jarrell, T. Pruschke and M. H. Hettler, Quantum cluster theories, Rev. Mod. Phys. 77, 1027 (2005).
- E. Gull, O. Parcollet, P. Werner and A. J. Millis, Momentum-sector-selective metal-insulator transition in the eight-site dynamical mean-field approximation to the Hubbard model in two dimensions, Phys. Rev. B 80, 245102 (2009).
- E. Gull, O. Parcollet and A. J. Millis, Superconductivity and the pseudogap in the two-dimensional Hubbard model, Phys. Rev. Lett. 110, 216405 (2013).
