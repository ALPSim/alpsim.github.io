---
title: DCA-01 CT-AUX
math: true
toc: true
---

## Continuous-time auxiliary-field QMC for cluster DMFT

Single-site DMFT neglects the momentum dependence of the self-energy. Its cluster extensions, such as the dynamical cluster approximation (DCA), restore short-range spatial correlations by replacing the single impurity with a cluster of $N_c$ sites embedded in a self-consistent bath. They capture physics that single-site DMFT misses, such as momentum-selective pseudogaps, $d$-wave superconductivity and short-range antiferromagnetic correlations. The price is a multi-site impurity problem whose solution is the bottleneck of every cluster calculation. Hybridization-expansion solvers (CT-HYB, [DMFT-02](../../dmft/dmft02)) scale exponentially with the number of cluster sites, so for clusters of four or more sites the method of choice was for a long time the discrete-time Hirsch-Fye algorithm ([DMFT-07](../../dmft/dmft07)), with its $\Delta\tau$ discretization errors.

The continuous-time auxiliary-field algorithm (CT-AUX) of [Gull, Werner, Parcollet and Troyer, EPL **82**, 57003 (2008)](https://doi.org/10.1209/0295-5075/82/57003) combines the weak-coupling expansion of CT-INT ([DMFT-03](../../dmft/dmft03)) with an auxiliary-field decoupling of the interaction in the spirit of Hirsch-Fye, following [Rombouts, Heyde and Jachowicz (1999)](https://doi.org/10.1103/PhysRevLett.82.4155). It has no time discretization error, its cost grows only polynomially with the cluster size, and it works with matrices about half the size of those of a Hirsch-Fye calculation. In this tutorial we use the ALPS programs `dca` (the DCA self-consistency loop) and `ctaux` (the CT-AUX cluster solver), descendants of the code used in that paper, to reproduce three of its results on a $2\times2$ cluster:

1. the real-space cluster Green's functions of Fig. 2 (upper panel),
2. the expansion order as a function of inverse temperature (Fig. 3) and of the parameter $K$ (inset of Fig. 1), with the exact relation between them, eq. (22),
3. the average sign of the frustrated plaquette as a function of $U$ (Fig. 5).

All three parts together run in under three minutes on one core.

{{< callout type="info" >}}
`dca` and `ctaux` are being integrated into ALPS. They are built with the ALPS applications when CMake finds Eigen (for `dca`) and NFFT3 with `ALPS_ENABLE_NFFT` on (for `ctaux`). `dca --help` and `ctaux --help` list all parameters.
{{< /callout >}}

### Model

We study the Hubbard model on the square lattice with nearest-neighbor hopping $t$ and next-nearest-neighbor (diagonal) hopping $t'$,

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} - t'\sum_{\langle\langle i,j\rangle\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

with dispersion $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y) - 4t'\cos k_x\cos k_y$. As in eq. (2) of the paper, the interaction is written in particle-hole symmetric form, so that $\mu=0$ is half filling when $t'=0$.

The DCA ([Hettler *et al.* (1998)](https://doi.org/10.1103/PhysRevB.58.R7475), [Maier *et al.* (2005)](https://doi.org/10.1103/RevModPhys.77.1027)) divides the Brillouin zone into $N_c$ patches around the cluster momenta $\mathbf K$ and approximates the self-energy as constant on each patch, $\Sigma(\mathbf k, i\omega_n)\approx\Sigma(\mathbf K, i\omega_n)$. The self-consistency condition equates the cluster Green's function with the coarse-grained lattice Green's function

$$
\begin{aligned}
G(\mathbf K, i\omega_n) &= \frac{N_c}{N}\sum_{\mathbf k\in \mathbf K} \frac{1}{i\omega_n + \mu - \varepsilon_{\mathbf k} - \Sigma(\mathbf K, i\omega_n)},\\[1.5ex]
\mathcal G_0^{-1}(\mathbf K, i\omega_n) &= G^{-1}(\mathbf K, i\omega_n) + \Sigma(\mathbf K, i\omega_n),
\end{aligned}
$$

and the impurity solver computes $G(\mathbf K, i\omega_n)$ of the cluster for a given bath $\mathcal G_0$.

**The CT-AUX expansion.** CT-AUX introduces a constant $K>0$, expands $Z=\mathrm{Tr}\,e^{-\beta H}$ in powers of $K/\beta - V$, and decouples each interaction vertex with an Ising auxiliary spin $s=\pm1$ (eq. (5) of the paper),

$$
\begin{aligned}
1 - \frac{\beta V}{K} &= \frac{1}{2}\sum_{s=\pm1} e^{\gamma s (n_\uparrow - n_\downarrow)},\\[1ex]
\cosh\gamma &= 1 + \frac{\beta U N_c}{2K}.
\end{aligned}
$$

The Monte Carlo samples configurations of $n$ auxiliary spins at random times and sites; their weight is a product of two $n\times n$ determinants, and the cost of a sweep grows as $n^3$. The average expansion order follows exactly from $K$, the double occupancy and the density (eq. (22)),

$$
\langle n\rangle = K - \beta U \sum_{i=1}^{N_c}\left\langle n_{i\uparrow}n_{i\downarrow} - \frac{n_{i\uparrow}+n_{i\downarrow}}{2}\right\rangle .
$$

In `ctaux` the constant `ctaux.K` is the $K$ of the whole cluster, as in the $\cosh\gamma$ above.

### Parameters

All three parts use the $2\times2$ cluster `Betts2D-4A` and the following common parameters:

| Parameter | Meaning | Value |
| :-------- | :------ | :---- |
| `dca.LATTICE`, `dca.SITES` | DCA cluster and number of cluster sites $N_c$ | `Betts2D-4A`, $4$ |
| `dca.LATTICE_LIBRARY` | cluster definition file installed with ALPS | `share/alps/dca/cluster.xml` |
| `dca.L` | lattice momenta per patch and direction in the coarse-graining | $16$ |
| `dca.G0_OMEGA_INPUT` | starting bath; computed from the noninteracting lattice (`dca.INITIAL_G0 = FREE`) and written here if absent | `G0_start.h5` |
| `dca.G0_OMEGA_OUTPUT` | bath of the next iteration, to continue a run | `G0_converged.h5` |
| `solver.SOLVER` | command that runs the impurity solver | `ctaux` |
| `solver.INFILE_H5GF`, `solver.OUTFILE_H5GF` | files that pass $\mathcal G_0$ and $G$ between `dca` and `ctaux` | `alps_solver_in.h5gf`, `alps_solver_out.h5gf` |
| `ctaux.THERMALIZATION` | thermalization sweeps per iteration | $1000$–$2000$ |
| `ctaux.K` | CT-AUX expansion parameter (default $1$) | $1$, varied in Part 2 |
| `MAX_TIME` | upper limit of the solver run time per iteration, in seconds | $120$ |
| `SEED` | random number seed | $1$ |

The physical parameters and the run lengths of the three parts are:

| Parameter | Meaning | Part 1 (Fig. 2) | Part 2 (Fig. 3) | Part 3 (Fig. 5) |
| :-------- | :------ | :-------------- | :-------------- | :-------------- |
| `t` | nearest-neighbor hopping | $1$ | $0.25$ | $1$ |
| `tprime` | diagonal hopping $t'$ | $0$ | $0$ | $0.9$ |
| `U` | on-site interaction | $4$ | $2$ ($U/t=8$) | $3,4,5,6,7$ |
| `BETA` | inverse temperature | $2.5$ | $4,8,16,24,32,40$ ($\beta t = 1\ldots10$) | $10$ |
| `MU` | chemical potential ($0$ is half filling at $t'=0$) | adjusted | $-0.3757$ | $0$ |
| `sc.ADJUST_MU`, `sc.TARGET_DENSITY` | adjust `MU` to reach the density per site | `true`, $0.9$ | — | — |
| `N`, `NMATSUBARA` | imaginary times and Matsubara frequencies | $100$ | $200$ | $200$ |
| `sc.MAX_IT` | DCA iterations | $8$ | $3$ | $3$ |
| `ctaux.SWEEPS` | measurement sweeps per iteration | $100000$ | $10000$ | $20000$ |
| `ctaux.N_MEAS` | sweeps between measurements (default $50$) | $50$ | $50$ | $10$ |

### The parameter files

`parm_fig2`, the $2\times2$ cluster at $U/t=4$, density $0.9$ and $\beta t=2.5$ (Fig. 2, upper panel):

```
U = 4
t = 1
BETA = 2.5
MU = 0
sc.ADJUST_MU = true
sc.TARGET_DENSITY = 0.9
N = 100
NMATSUBARA = 100
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 8
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 100000
ctaux.THERMALIZATION = 2000
MAX_TIME = 120
SEED = 1
```

`parm_fig3`, the expansion order of the $2\times2$ cluster with $U=2$, $t=0.25$ and $\mu=-0.3757$ (Fig. 3). `BETA` is given on the command line:

```
U = 2
t = 0.25
MU = -0.3757
N = 200
NMATSUBARA = 200
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 3
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 10000
ctaux.THERMALIZATION = 1000
MAX_TIME = 120
SEED = 1
```

`parm_fig5`, the frustrated plaquette with $t'/t=0.9$ at $\beta t=10$ (Fig. 5). `U` is given on the command line:

```
t = 1
tprime = 0.9
BETA = 10
MU = 0
N = 200
NMATSUBARA = 200
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 3
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 20000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 10
MAX_TIME = 120
SEED = 1
```

Replace `/path-to-alps-installation` with the prefix ALPS was installed to.

### Lattice and cluster

The lattice is the infinite square lattice, with $t$ on the nearest-neighbor bonds, $t'$ on the diagonals and $U$ on every site. The DCA divides it into $2\times2$ plaquettes of four sites. The figure shows one of them, the cluster, with its sites marked `@` and its bonds `=` and `#`. The rest of the lattice acts as its bath and enters through the self-consistency. The two $t'$ diagonals of each square, the cluster's included, cross without a site at the crossing `X`:

```
        o---t---o-------o-------o        o     : lattice site, on-site interaction U
        | \   / | \   / | \   / |        @     : site of the 2x2 DCA cluster, interaction U
        t t'X   |   X   |   X   |        - |   : nearest-neighbor bond, hopping t
        | /   \ | /   \ | /   \ |        = #   : nearest-neighbor bond inside the cluster, t
        o-------@=======@-------o        \ / X : diagonal bonds, hopping t'
        | \   / # \   / # \   / |                (Part 3 only, t'/t = 0.9)
        |   X   #   X   #   X   |
        | /   \ # /   \ # /   \ |
        o-------@=======@-------o
        | \   / | \   / | \   / |
        |   X   |   X   |   X   |
        | /   \ | /   \ | /   \ |
        o-------o-------o-------o
```

The cluster momenta are $\mathbf K = (0,0), (\pi,\pi), (0,\pi), (\pi,0)$, and each carries one quarter of the Brillouin zone in the coarse-graining. The $2\times2$ plaquette is the smallest cluster that contains nearest- and next-nearest-neighbor correlations. It is the four-site cluster of Figs. 2, 3 and 5 of the paper, and with $t'$ on its diagonals it becomes the frustrated plaquette with a sign problem. Its impurity problem is small enough that each solver call takes seconds.

The cluster is defined in the cluster library `share/alps/dca/cluster.xml` installed with ALPS (it uses the format of the [ALPS lattice library](../../../documentation/intro/latticehowtos)). The superlattice vectors $(2,0)$ and $(0,2)$ define the cluster and its reciprocal lattice the cluster momenta:

```xml
  <LATTICE name="Betts2D-4A superlattice" dimension="2">
    <BASIS>
      <VECTOR>2 0 </VECTOR>
      <VECTOR>0 2 </VECTOR>
    </BASIS>
    <RECIPROCALBASIS>
      <VECTOR>4*pi/4 0*pi/4 </VECTOR>
      <VECTOR>0*pi/4 4*pi/4 </VECTOR>
    </RECIPROCALBASIS>
  </LATTICE>

  <LATTICEGRAPH name = "Betts2D-4A">
    <FINITELATTICE>
      <LATTICE ref="Betts2D-4A superlattice"/>
      <PARAMETER name="L" default="30"/>
      <EXTENT dimension="1" size="L"/>
      <EXTENT dimension="2" size="L"/>
      <BOUNDARY type="periodic"/>
    </FINITELATTICE>
    <UNITCELL ref="simple2d"/>
  </LATTICEGRAPH>
```

The same file holds the larger Betts clusters (`Betts2D-8A`, `Betts2D-16A`, ...), and `cluster1d.xml` and `cluster3d.xml` hold one- and three-dimensional clusters.

### Method choice

For a four-site cluster with two spins the hybridization expansion has to trace over a $4^4=256$-dimensional local Hilbert space, and its cost grows exponentially with the cluster size. Hirsch-Fye needs $N\gtrsim\beta U N_c$ time slices to keep the Trotter error under control and then an extrapolation $\Delta\tau\to0$. CT-AUX samples the interaction expansion directly in continuous time; the size of its matrices is the expansion order $\langle n\rangle$, which eq. (22) puts at $\beta U N_c(1/2-\langle n_\uparrow n_\downarrow\rangle)$ at half filling and $K=1$: between a quarter and a half of the $\beta U N_c$ time slices of Hirsch-Fye.

The expansion orders in this tutorial are $15$ (Part 1), up to $145$ (Part 2) and up to $116$ (Part 3). On one core of a recent laptop Part 1 takes about 30 seconds, Part 2 about 45 seconds and Part 3 about 90 seconds. The DCA loop needs only a few iterations at these high temperatures. Parts 2 and 3 measure the expansion order and the sign, which depend only weakly on the details of the bath, so three iterations from the noninteracting starting point suffice: after six iterations the order at $\beta t=10$ is $144.2\pm1.0$, the same as after three.

### Running the simulation

Create the three parameter files above in a working directory and set the cluster library path. `dca` starts `ctaux` in every iteration, so both have to be on the `PATH`:

```bash
export PATH=/path-to-alps-installation/bin:$PATH
sed -i.bak "s#/path-to-alps-installation#/your/alps/prefix#" parm_fig2 parm_fig3 parm_fig5
```

Each run goes in its own directory, because `dca` writes the starting bath to `dca.G0_OMEGA_INPUT` and reads it back in later runs from the same directory. Arguments of the form `--NAME=value` override the parameter file, both for `dca` and for the `ctaux` it starts.

**Part 1** (Fig. 2): eight DCA iterations with the chemical potential adjusted to density $0.9$:

```bash
mkdir -p fig2 && cd fig2 && dca ../parm_fig2 > dca.log && cd ..
```

**Part 2** (Fig. 3, inset of Fig. 1): the expansion order for six temperatures. Then, starting from the bath at $\beta=16$, a single solver call for each of five values of $K$:

```bash
for b in 4 8 16 24 32 40; do
  mkdir -p fig3/beta$b && (cd fig3/beta$b && dca ../../parm_fig3 --BETA=$b > dca.log)
done
for K in 1 5 10 20 40; do
  mkdir -p fig3/K$K && (cd fig3/K$K && dca ../../parm_fig3 --BETA=16 --ctaux.K=$K --sc.MAX_IT=1 \
      --dca.G0_OMEGA_INPUT=../beta16/G0_converged.h5 > dca.log)
done
```

**Part 3** (Fig. 5): the frustrated plaquette for five interaction strengths:

```bash
for U in 3 4 5 6 7; do
  mkdir -p fig5/U$U && (cd fig5/U$U && dca ../../parm_fig5 --U=$U > dca.log)
done
```

`dca` prints the change of $G$ in every iteration, and `ctaux` the average sign and the densities. With MPI, set `solver.SOLVER = mpirun -np 4 ctaux` to run the solver on four ranks; `ctaux.SWEEPS` is then the number of sweeps of each rank.

### Output data and plots

In every iteration `dca` writes the cluster Green's functions as text files (`G_omega_<n>`, `G_tau_<n>`, `G0_omega_<n>`, `selfenergy_<n>`) and to `Greens_<n>.h5`; `G_tau` and `G_omega` hold the last iteration. The first column of `G_tau` is $\tau$; it is followed by $G(\mathbf K,\tau)$ for $\mathbf K = (0,0),(\pi,\pi),(0,\pi),(\pi,0)$, each for spin up and down. `ctaux` stores its measurements of the last iteration in `sim.h5` under `/simulation/results`: `Sign`, `order` (the expansion order), and `density` and `doubleoc` for each cluster site. The densities and the double occupancy are accumulated multiplied by the sign and have to be divided by $\langle\mathrm{sign}\rangle$.

The real-space Green's functions of the $2\times2$ cluster follow from the Fourier transform $G(\mathbf r,\tau) = \frac{1}{4}\sum_{\mathbf K} e^{i\mathbf K\cdot\mathbf r}G(\mathbf K,\tau)$. This script prints all results and makes the figure below:

```python
import numpy as np
import h5py

def result(path, name):
    """Mean and error of a ctaux measurement in sim.h5."""
    with h5py.File(path + '/sim.h5', 'r') as f:
        r = f['simulation/results/' + name + '/mean']
        return r['value'][()], r['error'][()]

def signed(path, name):
    """ctaux accumulates observable * sign; divide by <sign> for the expectation value."""
    return result(path, name)[0] / result(path, 'Sign')[0]

def eq22(path, K, beta, U):
    """Expansion order predicted by eq. (22): K - beta U sum_i <n_up n_dn - (n_up + n_dn)/2>."""
    d = signed(path, 'doubleoc')
    n = signed(path, 'density')
    return K - beta * U * np.sum(d - n / 2)

# --- Part 1: real-space Green's functions of the 2x2 cluster (Fig. 2, upper panel)
d = np.loadtxt('fig2/G_tau')
tau = d[:, 0]
G = d[:, 1:].reshape(len(tau), 4, 2).mean(axis=2)   # K = (0,0), (pi,pi), (0,pi), (pi,0); spin averaged
G_Gamma, G_M, G_Y, G_X = G.T
G_onsite = (G_Gamma + G_M + G_X + G_Y) / 4
G_nn     = (G_Gamma - G_M - G_X + G_Y) / 4   # r = (1,0)
G_nnn    = (G_Gamma + G_M - G_X - G_Y) / 4   # r = (1,1)
print('Part 1: real-space G(tau), U/t = 4, n = 0.9, beta t = 2.5')
print('  tau t   G_onsite     G_nn    G_nnn')
for i in range(0, len(tau), 20):
    print(f'  {tau[i]:5.2f}  {G_onsite[i]:9.4f} {G_nn[i]:8.4f} {G_nnn[i]:8.4f}')
print(f'  density per site: {signed("fig2", "density").mean():.4f}, sign: {result("fig2", "Sign")[0]:.3f}')

# --- Part 2: expansion order versus beta (Fig. 3) and versus K (Fig. 1, inset)
U, t, nsites = 2.0, 0.25, 4
print('\nPart 2: expansion order versus beta, U = 2, t = 0.25, MU = -0.3757')
print('  beta*t   <n> CT-AUX     eq. (22)   Hirsch-Fye N = beta U n_s   sign')
for b in [4, 8, 16, 24, 32, 40]:
    p = f'fig3/beta{b}'
    o, e = result(p, 'order')
    print(f'  {b*t:5.1f}   {o:7.2f} +/- {e:4.2f}   {eq22(p, 1, b, U):7.2f}   {b*U*nsites:6.0f}'
          f'                     {result(p, "Sign")[0]:.3f}')
print('\n  expansion order versus K at beta = 16')
print('  K     <n> CT-AUX     eq. (22)')
for K in [1, 5, 10, 20, 40]:
    p = f'fig3/K{K}'
    o, e = result(p, 'order')
    print(f'  {K:3d}   {o:7.2f} +/- {e:4.2f}   {eq22(p, K, 16, U):7.2f}')

# --- Part 3: average sign of the frustrated plaquette (Fig. 5)
print("\nPart 3: average sign, t'/t = 0.9, beta t = 10")
print('  U/t   sign             <n> CT-AUX   density')
for Uv in [3, 4, 5, 6, 7]:
    p = f'fig5/U{Uv}'
    s, se = result(p, 'Sign')
    o, _ = result(p, 'order')
    print(f'  {Uv}     {s:.3f} +/- {se:.3f}   {o:7.1f}     {signed(p, "density").mean():.3f}')

# --- Plots: the three panels compare to Figs. 2 (upper), 3 and 5 of Gull et al., EPL 82, 57003 (2008)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
blue, orange, aqua = '#257de0', '#f47230', '#00b894'
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))

a = ax[0]
for g, c, m, lab in [(G_onsite, blue, 'o', 'on-site'), (G_nn, orange, 's', 'nearest neighbor'),
                     (G_nnn, aqua, 'D', 'next-nearest neighbor')]:
    a.plot(tau, g, color=c, lw=2, marker=m, ms=5, markevery=10, label=lab)
a.set_xlabel(r'$\tau t$'); a.set_ylabel(r'$G_{rs}(\tau)$')
a.set_title(r'2$\times$2 DCA, $U/t=4$, $n=0.9$, $\beta t=2.5$', fontsize=10)
a.legend(frameon=False, fontsize=9)

a = ax[1]
betas = np.array([4, 8, 16, 24, 32, 40])
orders = [result(f'fig3/beta{b}', 'order') for b in betas]
a.errorbar(betas * t, [o for o, e in orders], [e for o, e in orders], color=blue, lw=2,
           marker='o', ms=6, label='CT-AUX')
a.plot(betas * t, betas * U * nsites, color=orange, lw=2, ls='--', marker='s', ms=6,
       label=r'Hirsch-Fye $N=\beta U n_s$')
a.set_xlabel(r'$\beta t$'); a.set_ylabel('matrix size / expansion order')
a.set_title(r'2$\times$2 DCA, $U=2$, $t=0.25$, $\mu=-0.3757$', fontsize=10)
a.legend(frameon=False, fontsize=9, loc='lower right')
ins = a.inset_axes([0.12, 0.55, 0.3, 0.3])
Ks = [1, 5, 10, 20, 40]
oK = [result(f'fig3/K{K}', 'order')[0] for K in Ks]
ins.plot(Ks, oK, color=blue, marker='o', ms=4, lw=1.5)
ins.plot(Ks, [eq22(f'fig3/K{K}', K, 16, U) for K in Ks], color=aqua, ls='', marker='x', ms=6)
ins.set_xlabel('K', fontsize=8, labelpad=1); ins.set_title(r'order vs K, $\beta t=4$', fontsize=8); ins.tick_params(labelsize=7)

a = ax[2]
Us = [3, 4, 5, 6, 7]
signs = [result(f'fig5/U{u}', 'Sign') for u in Us]
a.errorbar(Us, [s for s, e in signs], [e for s, e in signs], color=blue, lw=2, marker='o', ms=6)
a.set_ylim(0, 1.05); a.set_xlabel(r'$U/t$'); a.set_ylabel(r'$\langle$sign$\rangle$')
a.set_title(r"frustrated plaquette, $t'/t=0.9$, $\beta t=10$", fontsize=10)
for a in ax:
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig('ctaux_dca.png', dpi=150)
```

Its output for the runs above (`SEED = 1`) is:

```
Part 1: real-space G(tau), U/t = 4, n = 0.9, beta t = 2.5
  tau t   G_onsite     G_nn    G_nnn
   0.00    -0.5494   0.2088   0.0332
   0.50    -0.2361   0.0411   0.0995
   1.00    -0.1715   0.0018   0.0961
   1.50    -0.1720  -0.0220   0.0864
   2.00    -0.2296  -0.0656   0.0635
   2.50    -0.4506  -0.2088  -0.0332
  density per site: 0.9013, sign: 1.000

Part 2: expansion order versus beta, U = 2, t = 0.25, MU = -0.3757
  beta*t   <n> CT-AUX     eq. (22)   Hirsch-Fye N = beta U n_s   sign
    1.0     14.48 +/- 0.28     14.74       32                     1.000
    2.0     29.02 +/- 0.42     28.95       64                     1.000
    4.0     56.87 +/- 0.63     59.08      128                     0.980
    6.0     87.11 +/- 0.69     85.75      192                     0.970
    8.0    115.46 +/- 0.83    116.40      256                     1.000
   10.0    144.59 +/- 0.91    143.40      320                     0.990

  expansion order versus K at beta = 16
  K     <n> CT-AUX     eq. (22)
    1     58.08 +/- 0.64     58.31
    5     61.70 +/- 0.59     61.52
   10     66.66 +/- 0.62     67.05
   20     75.90 +/- 0.69     76.42
   40     96.97 +/- 0.72     96.86

Part 3: average sign, t'/t = 0.9, beta t = 10
  U/t   sign             <n> CT-AUX   density
  3     0.998 +/- 0.001      35.3     0.786
  4     0.977 +/- 0.005      51.0     0.828
  5     0.858 +/- 0.011      70.2     0.877
  6     0.567 +/- 0.019      91.7     0.926
  7     0.248 +/- 0.023     116.0     0.971
```

![CT-AUX results for the 2x2 DCA cluster: real-space Green's functions, expansion order versus beta t and K, and the average sign of the frustrated plaquette versus U/t](/figs/dca01_ctaux.png)

Compare with the paper:

- **Fig. 2 (left panel).** The on-site Green's function starts at $G(0)=-(1-n/2)=-0.549$ and ends at $G(\beta)=-n/2=-0.451$. The nearest-neighbor function is antisymmetric, $\pm0.209$ at the two ends, and the next-nearest-neighbor function has a broad maximum near $0.10$. All three curves lie on top of the Hirsch-Fye and weak-coupling results in the upper panel of Fig. 2.
- **Fig. 3 (middle panel).** The expansion order grows linearly with $\beta$ and reaches $145$ at $\beta t=10$, as in the paper, less than half of the $N=\beta U N_c=320$ time slices of a Hirsch-Fye calculation with $\Delta\tau U=1$. Because both methods cost $\mathcal O(n^3)$, CT-AUX is about ten times faster. The inset shows the linear growth of the order with $K$ (inset of Fig. 1). The crosses are eq. (22), evaluated with the measured densities and double occupancies; they agree with the measured order within error bars. Without frustration the sign stays at $0.97$ or above. These short runs have only 200 measurements per temperature, and within their error bars this agrees with the $\langle\mathrm{sign}\rangle\gtrsim0.99$ the paper reports.
- **Fig. 5 (right panel).** With $t'/t=0.9$ on both diagonals the plaquette is strongly frustrated, and the sign falls from $1.0$ at $U/t=3$ to $0.25$ at $U/t=7$. The paper finds the same behavior, with signs of about $0.8$, $0.5$ and $0.2$ at $U/t=5,6,7$, and almost the same sign for CT-AUX, Hirsch-Fye and the weak-coupling algorithm. Two differences can explain why the values differ somewhat. The paper calls $t'/t=0.9$ the "almost triangular" case, which suggests a hopping along one diagonal only, whereas `dca` puts $t'$ on both diagonals (the $-4t'\cos k_x\cos k_y$ in $\varepsilon_{\mathbf k}$). And the paper does not state the chemical potential; here $\mu=0$, and the density grows from $0.79$ to $0.97$ with $U$.

Because these are Monte Carlo simulations, other seeds and machines give results that differ within the error bars.

### Summary and outlook

CT-AUX solves the $2\times2$ DCA cluster without time discretization, reproduces the Hirsch-Fye cluster Green's functions of the paper, and does so with matrices less than half as large. Its expansion order is fixed exactly by $K$, the double occupancy and the density through eq. (22). Its sign problem on the frustrated plaquette grows with $U$ just as that of the other QMC methods does.

1. The lower panel of Fig. 2 shows the eight-site cluster `Betts2D-8A` at $\beta=20$, $t=0.25$, $U=2$, $\mu=-0.3757$, where the paper finds an average matrix size of $136$ against $640$ for Hirsch-Fye. Run `parm_fig3` with `--dca.LATTICE=Betts2D-8A --dca.SITES=8 --BETA=20` and a smaller `ctaux.SWEEPS`, and compare the expansion order. How does the run time compare with the four-site cluster at the same $\beta$?
2. Run Part 3 with `sc.ADJUST_MU = true` and `sc.TARGET_DENSITY = 1`. Does the sign at half filling differ from the one at $\mu=0$? How does it change with $\beta$ at fixed $U/t=5$?
3. The paper notes that a larger $K$ makes auxiliary spins easier to flip but increases the matrix size. Measure the sign and the error bar of the double occupancy at fixed run time for $K=1$ and $K=20$ in the frustrated plaquette at $U/t=6$. Which value of $K$ is more efficient?
4. Fig. 4 of the paper compares the CT-AUX self-energy of single-site DMFT on the Bethe lattice at $\beta=32$, $U=3$ with Hirsch-Fye and exact diagonalization. `dca` has no Bethe lattice, but [DMFT-06](../../dmft/dmft06) computes the same benchmark with CT-HYB and CT-INT. With the one-site cluster `Betts2D-1A`, `dca` and `ctaux` perform single-site DMFT on the square lattice instead. Compute $\mathrm{Im}\,\Sigma(i\omega_n)$ there from `selfenergy_<n>` and compare its low-frequency behavior with that of the Bethe lattice.
5. Run Part 1 with `dca.AFM_SELFCONSISTENCY = true` and a seed field `dca.H_INIT = 0.1` at half filling and lower temperature. At which $\beta t$ does the $2\times2$ cluster order antiferromagnetically, and how does that compare with the single-site Néel temperature of [DMFT-09](../../dmft/dmft09)?
