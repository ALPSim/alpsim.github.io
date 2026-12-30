---
title: DCA-02 Néel transition in 3D
math: true
toc: true
---

## The antiferromagnetic transition of the three-dimensional Hubbard model

At half filling the Hubbard model on the simple cubic lattice orders antiferromagnetically below a Néel temperature $T_N$: the electrons on the two sublattices of the cubic lattice acquire opposite spin polarizations, and the staggered magnetization $m_s$ becomes nonzero. In two dimensions the Mermin–Wagner theorem forbids such order at any finite temperature, but in three dimensions the transition is real, and its temperature is a benchmark for every method that claims to describe magnetism in correlated electrons. At weak coupling $T_N$ is exponentially small (a Slater antiferromagnet, driven by the nesting of the Fermi surface); at strong coupling the model maps onto a Heisenberg antiferromagnet with exchange $J=4t^2/U$, and $T_N\propto J$ decreases as $1/U$. In between, near $U\approx 8t$ or $U\approx 2W/3$, where $W=12t$ is the bandwidth, $T_N$ is largest.

Single-site dynamical mean-field theory (DMFT, [DMFT-09](../../dmft/dmft09)) describes the ordered phase, but it neglects the spatial fluctuations of the order parameter and overestimates $T_N$ considerably. The dynamical cluster approximation (DCA) restores them up to the cluster size, and $T_N$ decreases towards the exact value as the cluster grows ([Kent, Jarrell, Maier and Pruschke (2005)](https://doi.org/10.1103/PhysRevB.72.060411), [Fuchs *et al.* (2011)](https://doi.org/10.1103/PhysRevB.83.235113)). In this tutorial we use `dca` in its antiferromagnetic mode together with the CT-AUX solver `ctaux` ([DCA-01](../dca01)) to compute the staggered magnetization of an 18-site cluster as a function of temperature, at $U=0.67\,W$. The whole temperature scan runs in under half an hour on a laptop, with 12 MPI ranks.

{{< callout type="info" >}}
`dca` is part of ALPS 3.1.0. `ctaux` is so far only in the development version. This tutorial needs `ctaux` built with MPI (`ALPS_ENABLE_MPI`): every DCA iteration runs the solver on several MPI ranks. `dca --help` and `ctaux --help` list all parameters.
{{< /callout >}}

### Model

We study the Hubbard model ([Hubbard (1963)](https://doi.org/10.1098/rspa.1963.0204)) on the simple cubic lattice with nearest-neighbor hopping $t$,

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

with dispersion $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y + \cos k_z)$ and bandwidth $W=12t$. With the interaction in particle-hole symmetric form, $\mu=0$ is half filling. We use $U=0.67\,W=8.04\,t$ and measure temperatures in units of $W$.

The order parameter is the staggered magnetization

$$
m_s = \frac{1}{2N_c}\left|\sum_{i=1}^{N_c} \epsilon_i \langle \hat n_{i\uparrow}-\hat n_{i\downarrow}\rangle\right|,
$$

where $\epsilon_i=\pm1$ on the two sublattices; its maximum is $m_s=1/2$, a fully polarized Néel state.

**DCA in the antiferromagnetic phase.** The DCA ([Hettler *et al.* (1998)](https://doi.org/10.1103/PhysRevB.58.R7475), [Maier *et al.* (2005)](https://doi.org/10.1103/RevModPhys.77.1027)) approximates the lattice self-energy by a cluster self-energy, constant on $N_c$ patches of the Brillouin zone around the cluster momenta $\mathbf K$ ([DCA-01](../dca01)). The Néel state doubles the unit cell: it couples every momentum $\mathbf k$ to $\mathbf k+\mathbf Q$, with $\mathbf Q=(\pi,\pi,\pi)$. With `dca.AFM_SELFCONSISTENCY = true`, `dca` keeps the cluster momenta of the reduced (magnetic) Brillouin zone, and for each of them solves the coarse-graining as a $2\times2$ matrix problem in $(\mathbf K, \mathbf K+\mathbf Q)$, separately for each spin. This requires a bipartite cluster, one whose momenta contain $\mathbf Q$. A staggered field `dca.H_INIT` in the starting bath breaks the spin symmetry; it is switched off after the first iteration, so any magnetization that survives the DCA iterations is spontaneous.

### Parameters

| Parameter | Meaning | Value |
| :-------- | :------ | :---- |
| `t` | nearest-neighbor hopping, the unit of energy | $1$ |
| `U` | on-site interaction, $0.67\,W$ | $8.04$ |
| `MU` | chemical potential ($0$ is half filling) | $0$ |
| `BETA` | inverse temperature $\beta t = 1/(12\,T/W)$, set by `run.sh` | $2.083$ to $4.167$ ($T/W=0.040$ to $0.020$) |
| `N`, `NMATSUBARA` | imaginary times and Matsubara frequencies | $200$ |
| `dca.LATTICE`, `dca.SITES` | DCA cluster and its number of sites $N_c$ | `Kent3D-18B`, $18$ |
| `dca.LATTICE_LIBRARY` | cluster definition file installed with ALPS | `share/alps/dca/cluster3d.xml` |
| `dca.L` | lattice momenta per patch and direction in the coarse-graining | $8$ |
| `dca.AFM_SELFCONSISTENCY` | DCA in the doubled (antiferromagnetic) unit cell | `true` |
| `dca.H_INIT` | staggered field in the starting bath, off after the first iteration | $0.12$ |
| `dca.G0_OMEGA_INPUT`, `dca.G0_OMEGA_OUTPUT` | bath read at the start and written at the end of each `dca` call; the same file, so that each call continues the previous one | `G0.h5` |
| `sc.MAX_IT` | DCA iterations per `dca` call; `run.sh` calls `dca` once per iteration | $1$ |
| `solver.SOLVER` | command that runs the impurity solver | `mpirun -np 12 ctaux` |
| `solver.INFILE_H5GF`, `solver.OUTFILE_H5GF` | files that pass $\mathcal G_0$ and $G$ between `dca` and `ctaux` | `alps_solver_in.h5gf`, `alps_solver_out.h5gf` |
| `ctaux.SWEEPS` | measurement sweeps per MPI rank and iteration | $2000$ ($24000$ in total) |
| `ctaux.THERMALIZATION` | thermalization sweeps per rank and iteration | $500$ |
| `MAX_TIME` | upper limit of the solver run time per iteration, in seconds | $3600$ |
| `SEED` | random number seed; `run.sh` uses a new one in every iteration | $1,2,\ldots$ |

`run.sh` runs 40 DCA iterations at each of the seven temperatures $T/W = 0.020, 0.025, 0.030, 0.033, 0.035, 0.037, 0.040$.

### The parameter file

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/parm_afm3d" data-filename="parm_afm3d" target="_blank" rel="noopener">`parm_afm3d`</a>, one DCA iteration of the 18-site cluster at $U=0.67\,W$. `BETA` and `SEED` are given on the command line:

```
t = 1
U = 8.04
MU = 0
N = 200
NMATSUBARA = 200
dca.LATTICE = Kent3D-18B
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster3d.xml
dca.SITES = 18
dca.L = 8
dca.AFM_SELFCONSISTENCY = true
dca.H_INIT = 0.12
dca.G0_OMEGA_INPUT = G0.h5
dca.G0_OMEGA_OUTPUT = G0.h5
sc.MAX_IT = 1
solver.SOLVER = mpirun -np 12 ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 2000
ctaux.THERMALIZATION = 500
MAX_TIME = 3600
SEED = 1
```

`run.sh` gives `dca` the path of the cluster library on the command line. To run the parameter file by hand, replace `/path-to-alps-installation` with the prefix ALPS was installed to.

### Lattice and cluster

The lattice is the infinite simple cubic lattice with hopping $t$ on its bonds and $U$ on every site. It is bipartite: every bond connects a site of sublattice A to one of sublattice B, and in the Néel state the two sublattices carry opposite magnetizations. One cube of the lattice:

```
          B-------t-------A            A, B : sites of the two sublattices of the Neel state,
         /|              /|                   each with on-site interaction U
        t |             t |            - | / : nearest-neighbor bond, hopping t
       /  t            /  t
      A-------t-------B   |            the 18-site DCA cluster is spanned by the
      |   |           |   |            superlattice vectors (1,1,2), (2,2,-2), (2,-1,-1);
      |   A-------t---|---B            it tiles the lattice, and the rest of the lattice
      t  /            t  /             acts as its bath through the self-consistency
      | t             | t
      |/              |/
      B-------t-------A
```

The DCA cluster `Kent3D-18B` is spanned by the superlattice vectors $\mathbf a_1=(1,1,2)$, $\mathbf a_2=(2,2,-2)$ and $\mathbf a_3=(2,-1,-1)$, which enclose $|\mathbf a_1\cdot(\mathbf a_2\times\mathbf a_3)|=18$ sites. Its $18$ cluster momenta contain $\mathbf Q=(\pi,\pi,\pi)$, so the cluster is bipartite and can host the Néel state, and in the doubled unit cell they form $9$ pairs $(\mathbf K,\mathbf K+\mathbf Q)$. All six nearest neighbors of each site are distinct sites of the cluster, so the cluster contains the complete first neighbor shell of the cubic lattice. Such clusters, chosen by their completeness of neighbor shells and their cubic symmetry following Betts and coworkers' finite-size studies of spin models, were used for the 3D Hubbard model by [Kent *et al.* (2005)](https://doi.org/10.1103/PhysRevB.72.060411). Eighteen sites is the largest cluster whose solution takes seconds per iteration on a laptop at the temperatures of interest.

The cluster is defined in the cluster library `share/alps/dca/cluster3d.xml` installed with ALPS (it uses the format of the [ALPS lattice library](../../../documentation/intro/latticehowtos)). `dca` computes the reciprocal basis, and with it the cluster momenta, from the real-space basis; the `RECIPROCALBASIS` element is for reference only:

```xml
  <LATTICE name="Kent3D-18B superlattice" dimension="3">
    <BASIS>
      <VECTOR>1 1 2</VECTOR>
      <VECTOR>2 2 -2</VECTOR>
      <VECTOR>2 -1 -1</VECTOR>
    </BASIS>
    <RECIPROCALBASIS>
      <VECTOR>-8*pi/-18 -4*pi/-18 -12*pi/-18</VECTOR>
      <VECTOR>-2*pi/-18 -10*pi/-18 6*pi/-18</VECTOR>
      <VECTOR>-12*pi/-18 12*pi/-18 0*pi/-18</VECTOR>
    </RECIPROCALBASIS>
  </LATTICE>

  <LATTICEGRAPH name = "Kent3D-18B">
    <FINITELATTICE>
      <LATTICE ref="Kent3D-18B superlattice"/>
      <PARAMETER name="L" default="30"/>
      <EXTENT dimension="1" size="L"/>
      <EXTENT dimension="2" size="L"/>
      <EXTENT dimension="3" size="L"/>
      <BOUNDARY type="periodic"/>
    </FINITELATTICE>
    <UNITCELL ref="simple3d"/>
  </LATTICEGRAPH>
```

The same file holds the other three-dimensional clusters, from `Betts3D-8A` to the 68-site `Kent3D-68B`.

### Method choice

An 18-site cluster is far beyond the hybridization expansion, whose local Hilbert space would have $4^{18}\approx7\times10^{10}$ states. CT-AUX samples the interaction expansion instead, and its matrices have the size of the expansion order, $\langle n\rangle\approx\beta U N_c(1/2-\langle n_\uparrow n_\downarrow\rangle)$ at half filling ([DCA-01](../dca01)). Here the measured order grows from $128$ at $T=0.040\,W$ to $258$ at $T=0.020\,W$, and one iteration takes from about $2$ to $7$ seconds on 12 MPI ranks. Because the cluster is bipartite and the filling is one half, CT-AUX has no sign problem.

The cost lies in the number of iterations rather than in a single solver run. Far below $T_N$ the magnetization converges in about five iterations. Near $T_N$ the DCA loop slows down critically: the self-consistency map that takes the magnetization of one iteration to that of the next has a slope close to one at the fixed point, and the Monte Carlo noise of each iteration is fed back into the next one. `run.sh` therefore runs 40 iterations at every temperature, and the result is the mean over the last 20. These are not independent, because each iteration starts from the bath of the previous one. Their standard error would therefore be too small, and `analyze.py` instead takes the error from the means of four blocks of five consecutive iterations. Near $T_N$ the correlations last longer than a block, and even this error is probably too small.

### Running the simulation

The parameter file and scripts are in the directory `tutorials/dca-02-afm3d` of your ALPS installation (`share/alps/tutorials/dca-02-afm3d`), or can be downloaded: <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/parm_afm3d" data-filename="parm_afm3d" target="_blank" rel="noopener">`parm_afm3d`</a>, <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a> and <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>. `dca` starts `ctaux` through `mpirun` in every iteration, so `dca`, `ctaux` and `mpirun` have to be on the `PATH`. Run the tutorial from an empty working directory:

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dca02 && cd dca02
sh /path-to-alps-installation/share/alps/tutorials/dca-02-afm3d/run.sh
```

On a machine with fewer cores, set the number of MPI ranks with `NP`, for example `NP=4 sh .../run.sh`. `run.sh` keeps the total number of sweeps fixed at $24000$ and divides it among the ranks, so the results do not depend on `NP`, only the run time does. `NITER` and `TLIST` change the number of iterations and the temperatures:

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
#
# DCA-02: antiferromagnetic transition of the half-filled 3D Hubbard model,
# U = 0.67 W (W = 12t), on the 18-site DCA cluster Kent3D-18B.
#
# Usage: sh /path/to/dca-02-afm3d/run.sh, from an empty working directory.
#
# For each temperature T (in units of W), runs NITER DCA iterations, one dca
# call per iteration with a new seed, and keeps the solver output of each
# iteration as sim_<it>.h5; then runs analyze.py. dca, ctaux and mpirun must
# be on the PATH. Environment variables:
#   NP     MPI ranks of the solver (default 12)
#   NITER  DCA iterations per temperature (default 40)
#   TLIST  temperatures in units of W (default 0.020 0.025 0.030 0.033 0.035 0.037 0.040)
# ctaux.SWEEPS is per rank; run.sh keeps 24000 sweeps in total, whatever NP.
set -e

here=$(cd "$(dirname "$0")" && pwd)
NP=${NP:-12}
NITER=${NITER:-40}
TLIST=${TLIST:-"0.020 0.025 0.030 0.033 0.035 0.037 0.040"}

for program in dca ctaux mpirun; do
  command -v "$program" >/dev/null 2>&1 || { echo "run.sh: $program is not on the PATH" >&2; exit 1; }
done
library=${DCA_CLUSTER_LIBRARY:-$(dirname "$(command -v dca)")/../share/alps/dca/cluster3d.xml}
[ -f "$library" ] || { echo "run.sh: no cluster library at $library; set DCA_CLUSTER_LIBRARY" >&2; exit 1; }

# One thread per MPI rank: multithreaded BLAS would oversubscribe the cores.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
sweeps=$((24000 / NP))

for T in $TLIST; do
  beta=$(python3 -c "print(f'{1/(12*$T):.6f}')")
  mkdir -p T$T
  sed -e "s/-np 12/-np $NP/" -e "s/^ctaux.SWEEPS = .*/ctaux.SWEEPS = $sweeps/" \
      "$here/parm_afm3d" > T$T/parm
  start=$(date +%s)
  it=0
  while [ $it -lt "$NITER" ]; do
    (cd T$T && dca parm --dca.LATTICE_LIBRARY="$library" --BETA=$beta \
        --SEED=$((it + 1)) > dca.log 2>&1 \
        && cp sim.h5 sim_$it.h5) \
        || { echo "run.sh: dca failed at T = $T W, iteration $it; see $PWD/T$T/dca.log" >&2; exit 1; }
    it=$((it + 1))
  done
  echo "T = $T W (beta t = $beta): $NITER iterations in $(( $(date +%s) - start )) s"
done

python3 "$here/analyze.py"
```

Each temperature runs in its own directory `T<T>`, because `dca` reads the bath of the previous iteration from `G0.h5` in the current directory. `dca.log` holds the output of the last iteration, and `sim_<it>.h5` the solver results of iteration `it`.

### Output data and plots

`ctaux` stores its measurements in `sim.h5` under `/simulation/results`; besides `Sign` and `order`, `Sz` holds $\langle n_{i\uparrow}-n_{i\downarrow}\rangle$ for every cluster site, accumulated multiplied by the sign. In the doubled unit cell the cluster sites alternate between the two sublattices, so $\epsilon_i=(-1)^i$. <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>, which `run.sh` runs at the end, computes $m_s$ for every iteration and temperature, prints the convergence history and the averages, and makes the figure below:

```python
# SPDX-License-Identifier: MIT
"""DCA-02: analysis of the 18-site AFM DCA runs of the 3D Hubbard model.

Reads the output of run.sh in the current directory. For each temperature
it computes the staggered magnetization m_s of every DCA iteration from the
spin densities S_z = n_up - n_dn that ctaux measures on the cluster sites,
prints the convergence history and m_s(T), averaged over up to half of the
iterations, the last ones, and writes the two panels to afm3d.png.
"""
import glob
import numpy as np
import h5py

NBLOCKS = 4  # blocks of iterations for the error of m_s(T)
NMIN = 16    # fewest iterations for an average: blocks of two


def staggered(path):
    """m_s = |sum_i (-1)^i S_z,i| / (2 N_c) and expansion order of one ctaux run."""
    with h5py.File(path, 'r') as f:
        r = f['simulation/results']
        sign = r['Sign/mean/value'][()]
        sz = r['Sz/mean/value'][()] / sign
        err = r['Sz/mean/error'][()] / sign
        order = r['order/mean/value'][()]
    eps = (-1.0) ** np.arange(len(sz))   # the two sublattices alternate in the AFM double cell
    m = abs(eps @ sz) / (2 * len(sz))
    e = np.sqrt((err**2).sum()) / (2 * len(sz))
    return m, e, order


def average(m):
    """Mean of m_s over the last iterations, its error, and their number.

    The iterations are the second half of the run, cut to equal blocks.

    Each iteration starts from the bath of the previous one, so consecutive
    values are correlated. The error is therefore that of the means of NBLOCKS
    blocks of consecutive iterations. It is still too small on average if the
    correlations are longer than a block, as happens near T_N.
    """
    length = len(m) // 2 // NBLOCKS
    blocks = m[-NBLOCKS * length:].reshape(NBLOCKS, length).mean(axis=1)
    return blocks.mean(), blocks.std(ddof=1) / np.sqrt(NBLOCKS), blocks.size * length


runs = {}
for d in sorted(glob.glob('T0.*'), key=lambda d: float(d[1:])):
    files = sorted(glob.glob(d + '/sim_*.h5'), key=lambda p: int(p.split('_')[-1][:-3]))
    if files:
        runs[float(d[1:])] = np.array([staggered(p) for p in files])

print('Staggered magnetization per DCA iteration, U = 0.67 W, Kent3D-18B')
print('  it ' + ''.join(f'  T={T:.3f}W' for T in runs))
for it in range(max(len(h) for h in runs.values())):
    print(f'  {it:2d} ' + ''.join(f'   {h[it, 0]:8.4f}' if it < len(h) else ' ' * 11 for h in runs.values()))

print(f'\nm_s, mean of the last iterations; error from {NBLOCKS} blocks, probably too small'
      '\nnear T_N, where the iterations are correlated for longer than a block')
print('  T/W     beta t   m_s                 last   order')
Ts, ms, es = [], [], []
for T, h in runs.items():
    if len(h) < NMIN:
        print(f'  {T:.3f}   {1/(12*T):6.3f}   no average: {len(h)} iterations, {NMIN} needed')
        continue
    m, e, n = average(h[:, 0])
    Ts.append(T); ms.append(m); es.append(e)
    print(f'  {T:.3f}   {1/(12*T):6.3f}   {m:.4f} +/- {e:.4f}   {n:4d}  {h[-1, 2]:6.1f}')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
a = ax[0]
colors = plt.cm.viridis(np.linspace(0, 0.9, len(runs)))
for (T, h), c in zip(runs.items(), colors):
    a.errorbar(np.arange(len(h)), h[:, 0], h[:, 1], color=c, marker='o', ms=4, lw=1.5, label=f'T = {T:.3f} W')
a.set_xlabel('DCA iteration'); a.set_ylabel(r'$m_s$'); a.set_ylim(bottom=0)
a.set_title('convergence from the seed field', fontsize=10)
a.legend(frameon=False, fontsize=8, ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.17))
a = ax[1]
a.errorbar(Ts, ms, es, color='#257de0', marker='o', ms=6, lw=2, label='Kent3D-18B, this tutorial')
a.set_xlabel('T / W'); a.set_ylabel(r'$m_s$'); a.set_xlim(0.015, 0.045); a.set_ylim(0, 0.5)
a.set_title(r'3D Hubbard model, $U = 0.67\,W$, half filling', fontsize=10)
a.legend(frameon=False, fontsize=9)
for a in ax:
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig('afm3d.png', dpi=150)
```

Its output for the runs above is:

```
T = 0.020 W (beta t = 4.166667): 40 iterations in 295 s
T = 0.025 W (beta t = 3.333333): 40 iterations in 218 s
T = 0.030 W (beta t = 2.777778): 40 iterations in 165 s
T = 0.033 W (beta t = 2.525253): 40 iterations in 143 s
T = 0.035 W (beta t = 2.380952): 40 iterations in 123 s
T = 0.037 W (beta t = 2.252252): 40 iterations in 111 s
T = 0.040 W (beta t = 2.083333): 40 iterations in 95 s
Staggered magnetization per DCA iteration, U = 0.67 W, Kent3D-18B
  it   T=0.020W  T=0.025W  T=0.030W  T=0.033W  T=0.035W  T=0.037W  T=0.040W
   0      0.1103     0.1045     0.0772     0.0701     0.0805     0.0739     0.0728
   1      0.2168     0.1744     0.0816     0.0881     0.0820     0.0623     0.0511
   2      0.3086     0.2395     0.1031     0.0823     0.0662     0.0734     0.0573
   3      0.3520     0.2950     0.1151     0.0923     0.0720     0.0611     0.0479
   4      0.3796     0.3342     0.1555     0.1183     0.0645     0.0702     0.0435
   5      0.3708     0.3475     0.1882     0.1109     0.0735     0.0607     0.0421
   6      0.3719     0.3530     0.1958     0.1343     0.0760     0.0667     0.0457
   7      0.3746     0.3571     0.2436     0.1395     0.0626     0.0652     0.0312
   8      0.3801     0.3562     0.2649     0.1354     0.0571     0.0486     0.0364
   9      0.3743     0.3608     0.2738     0.1429     0.0432     0.0505     0.0143
  10      0.3824     0.3436     0.2770     0.1705     0.0335     0.0567     0.0068
  11      0.3787     0.3473     0.2789     0.1697     0.0329     0.0407     0.0050
  12      0.3854     0.3506     0.2978     0.1748     0.0239     0.0330     0.0032
  13      0.3795     0.3517     0.2951     0.1778     0.0308     0.0389     0.0075
  14      0.3791     0.3576     0.2916     0.2009     0.0477     0.0409     0.0006
  15      0.3856     0.3537     0.2912     0.2016     0.0464     0.0358     0.0064
  16      0.3864     0.3609     0.3049     0.2193     0.0359     0.0249     0.0169
  17      0.3701     0.3528     0.3021     0.2241     0.0473     0.0296     0.0351
  18      0.3708     0.3671     0.3056     0.2189     0.0473     0.0167     0.0512
  19      0.3784     0.3510     0.3074     0.2302     0.0438     0.0222     0.0455
  20      0.3819     0.3499     0.3034     0.2308     0.0420     0.0014     0.0430
  21      0.3769     0.3593     0.3045     0.2354     0.0316     0.0130     0.0334
  22      0.3809     0.3579     0.3119     0.2397     0.0464     0.0073     0.0380
  23      0.3776     0.3542     0.2952     0.2395     0.0542     0.0050     0.0290
  24      0.3806     0.3542     0.2980     0.2278     0.0533     0.0103     0.0074
  25      0.3831     0.3654     0.3016     0.2293     0.0474     0.0262     0.0042
  26      0.3827     0.3636     0.2981     0.2297     0.0607     0.0226     0.0038
  27      0.3888     0.3585     0.3023     0.2384     0.0646     0.0174     0.0248
  28      0.3742     0.3595     0.2851     0.2125     0.0799     0.0076     0.0234
  29      0.3779     0.3655     0.2972     0.2341     0.0718     0.0050     0.0007
  30      0.3804     0.3640     0.2913     0.2327     0.0820     0.0111     0.0088
  31      0.3761     0.3577     0.2993     0.2350     0.1126     0.0281     0.0003
  32      0.3813     0.3594     0.2880     0.2382     0.1106     0.0301     0.0074
  33      0.3786     0.3591     0.2947     0.2472     0.1147     0.0324     0.0000
  34      0.3812     0.3599     0.2966     0.2318     0.1434     0.0255     0.0158
  35      0.3753     0.3475     0.2908     0.2259     0.1394     0.0089     0.0240
  36      0.3740     0.3557     0.3017     0.2147     0.1266     0.0233     0.0236
  37      0.3772     0.3629     0.2970     0.2130     0.1180     0.0130     0.0142
  38      0.3770     0.3567     0.2936     0.2085     0.1271     0.0076     0.0333
  39      0.3719     0.3592     0.3063     0.2115     0.1115     0.0108     0.0240

m_s, mean of the last iterations; error from 4 blocks, probably too small
near T_N, where the iterations are correlated for longer than a block
  T/W     beta t   m_s                 last   order
  0.020    4.167   0.3789 +/- 0.0013     20   258.0
  0.025    3.333   0.3585 +/- 0.0017     20   205.9
  0.030    2.778   0.2978 +/- 0.0018     20   171.3
  0.033    2.525   0.2288 +/- 0.0050     20   156.3
  0.035    2.381   0.0869 +/- 0.0189     20   146.4
  0.037    2.252   0.0153 +/- 0.0038     20   139.2
  0.040    2.083   0.0180 +/- 0.0055     20   127.8
```

![Staggered magnetization of the 18-site DCA cluster: convergence with DCA iteration at seven temperatures, and the converged m_s versus T/W](/figs/dca02_afm3d.png)

The left panel shows how the staggered magnetization develops from the seed field, which gives $m_s\approx0.07$–$0.11$ in the first iteration:

- **Deep in the ordered phase** ($T=0.020$ and $0.025\,W$) $m_s$ converges within five iterations, to $0.379$ and $0.358$. The magnetization stays well below its classical value $1/2$: quantum fluctuations and the charge fluctuations of a model at intermediate coupling (the double occupancy is $\langle n_\uparrow n_\downarrow\rangle\approx0.075$) reduce the local moment.
- **Closer to $T_N$** ($T=0.030$ and $0.033\,W$) the loop needs $15$ to $20$ iterations, and $m_s$ then fluctuates by about $\pm0.01$ around $0.298$ and $0.229$.
- **At $T=0.035\,W$** the magnetization first decays to $0.03$–$0.05$ and stays there for $25$ iterations, then grows to $0.11$–$0.14$. This is critical slowing down of the DCA loop: just below $T_N$ the nonzero fixed point is only weakly attractive. The value $0.087\pm0.019$ averages over this growth: it is not converged, and its error bar underestimates the uncertainty.
- **Above $T_N$** ($T=0.037$ and $0.040\,W$) the magnetization decays and then fluctuates between $0$ and $0.05$. Because $m_s$ is defined with an absolute value, the noise of a paramagnet gives a small positive average, $0.015$–$0.02$ here; it is not order.

The Néel temperature of the 18-site cluster at $U=0.67\,W$ therefore lies between $0.035$ and $0.037\,W$, or $T_N/t\approx0.43$. Below $T_N$ the magnetization rises steeply, as expected for a continuous transition, and saturates towards low temperature (right panel). The average sign is $1$ at every temperature.

Because these are Monte Carlo simulations, other seeds and machines give results that differ within the fluctuations of the DCA loop; near $T_N$ these fluctuations are large.

### Summary and outlook

The 18-site DCA cluster of the half-filled 3D Hubbard model at $U=0.67\,W$ orders antiferromagnetically below $T_N\approx0.036\,W$, and its staggered magnetization reaches $0.38$ at $T=0.020\,W$. Near $T_N$ the DCA self-consistency itself slows down critically, so the number of iterations, not the cost of a single solver run, limits the accuracy of the transition temperature.

1. Rerun the points nearest $T_N$ with `NITER=100`. How long does it take the magnetization at $T=0.035\,W$ to settle, and how large are its fluctuations from iteration to iteration? Start the same temperature with `dca.H_INIT = 1` and compare: does the loop reach the same fixed point from above?
2. Set `dca.AFM_SELFCONSISTENCY = false` and run $T=0.030\,W$. Where does the antiferromagnetic order go, and what happens to the double occupancy and the expansion order?
3. Dope the model away from half filling, with `MU = 0.5`, at $T=0.025\,W$. How quickly is the antiferromagnetic order destroyed by doping, and does a sign problem appear?
4. Repeat the scan with the eight-site cluster `Betts3D-8A`, which runs in a fraction of the time. Clusters of different shapes but the same size give different $T_N$; how does the eight-site value compare with the 18-site one?
5. Larger clusters bring $T_N$ closer to the exact value. [Iskakov and Gull (2022)](https://doi.org/10.1103/PhysRevB.105.045109) show the squared staggered magnetization of the 68-site cluster `Kent3D-68B` at $U=6t$ (Fig. 3). With `dca.LATTICE = Kent3D-68B`, `dca.SITES = 68`, `U = 6` and a computing cluster, reproduce a few points of that curve: $M^2 = (2m_s)^2$, and $T_N/t\approx0.34$.
