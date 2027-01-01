---
title: DMFT-10 Dual Fermions
math: true
toc: true
---

## Spatial correlations beyond DMFT with OpenDF

The half-filled Hubbard model on the square lattice has strong antiferromagnetic fluctuations at low temperature, with the wave vector $\mathbf Q = (\pi,\pi)$. They scatter the electrons, and how strongly depends on the momentum: on the Fermi surface, the self-energy at the antinode $(\pi,0)$ becomes larger than at the node $(\pi/2,\pi/2)$. Single-site DMFT cannot show this, because its self-energy is the same for all momenta.

In this tutorial we start from a DMFT solution and add these fluctuations with the program `opendf`, which uses the ladder dual fermion approximation ([Rubtsov *et al.* (2008)](https://doi.org/10.1103/PhysRevB.77.033101), [Hafermann *et al.* (2009)](https://doi.org/10.1103/PhysRevLett.102.206401)). The results are the self-energy $\Sigma(\mathbf k, i\omega_0)$ along a path through the Brillouin zone, and the static spin susceptibility $\chi(\mathbf q)$. The parameters, $U/t=2$ and $T/t=1/3$, are mild enough that everything runs in about ten minutes on one core.

{{< callout type="info" >}}
This tutorial needs the programs `dca`, `ctaux` and `opendf`. `ctaux` and `opendf` are so far only in the development version of ALPS: [build it from source](../../../start/source) with the additional CMake option `-DALPS_ENABLE_NFFT=ON`, and with the libraries FFTW and NFFT (`libfftw3-dev` and `libnfft3-dev` on Ubuntu). The plots need Python with `numpy`, `h5py` and `matplotlib`. The tutorial files are installed separately: `cmake --install <build directory> --component tutorials`. All options and output of `opendf` are described on its [reference page](../../../documentation/methods/dmft/opendf).
{{< /callout >}}

### The shortest way

Two programs give a first result in about five minutes. Download <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_one_run" data-filename="parm_one_run" target="_blank" rel="noopener">`parm_one_run`</a>, or copy it as below, and replace `/path-to-alps-installation` everywhere by the directory where you installed ALPS:

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir one_run && cd one_run
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/parm_one_run .
dca parm_one_run --dca.LATTICE_LIBRARY=/path-to-alps-installation/share/alps/dca/cluster.xml > dca.log
opendf --lattice=square --kpts=32 --nbosonic=5 --input=sim.h5 --output=df.h5
```

`dca` runs five DMFT iterations. In each one, its solver `ctaux` measures the Green's function and the two-particle Green's function $G_4$. `opendf` reads the results of the last iteration, and ends with a summary:

```
Dual fermion iterations: converged after 4, residual 2.76868e-08
Ladder: converges, largest leading eigenvalue 0.363555
Bosonic frequencies in the self-energy: 5 of the 5 non-negative ones of the vertex
Self-energy at the lowest Matsubara frequency, mu = 0:
  k = (0.500 pi, 0.500 pi): Re 0, Im -0.107049
  k = (1.000 pi, 0.000 pi): Re 0, Im -0.120933
Largest static susceptibility as saved, without the lattice bubble, so it can be negative (add_lattice_bubble=1 adds it):
  spin_susc 0.25474 at q = (1.000 pi, 1.000 pi)
  charge_susc -0.0468857 at q = (0.000 pi, 1.000 pi)
  (with the bubble, the susceptibility of n_up - n_dn is 4 spin_susc)
Saved in df.h5: /df/sigma_lat and /df/glat (frequency, k), /df/spin_susc_W..._k and /df/charge_susc_W..._k (q), and what is valid in /df/status
```

Three things to check, in this order:

1. **The iterations converged, and the ladder converges.** The largest eigenvalue must be below 1.
2. **There is no warning.** `opendf` warns, for example, if the input does not look like a converged DMFT solution.
3. **The numbers.** Long runs give $\mathrm{Im}\,\Sigma = -0.1216(1)$ at $(\pi,0)$ and about $-0.1077$ at $(\pi/2,\pi/2)$. This short run should agree within about 0.005.

The susceptibilities in the summary are only a part of the physical ones. [Output data and plots](#output-data-and-plots) shows how to complete them.

The rest of this page explains the model and the parameters, shows a better way to spend the computer time, makes the plots, and shows how to run the steps on a cluster.

### Model

We study the Hubbard model ([Hubbard (1963)](https://doi.org/10.1098/rspa.1963.0204)) on the square lattice,

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

with the dispersion $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y)$. With the interaction in this form, $\mu=0$ is half filling. The same model at $U/t=2$ was used to compare many methods, including dual fermions, by [Schäfer *et al.* (2021)](https://doi.org/10.1103/PhysRevX.11.011058).

**How dual fermions work.** DMFT replaces the lattice by one interacting site in a bath, described by the hybridization function $\Delta(i\omega_n)$. The dual fermion method keeps this solution as the starting point. What DMFT leaves out is the difference $\varepsilon_{\mathbf k} - \Delta(i\omega_n)$ between the real hopping and the bath, and this is treated as a perturbation. In this expansion, the "bare interaction" is the full two-particle vertex $F$ of the DMFT impurity, which contains all local correlations. `opendf` sums the ladder diagrams in $F$, which describe spin and charge fluctuations with momentum $\mathbf q$, and repeats this until the dual Green's function no longer changes. The needed input is therefore

- the Green's function $G$, the bath $\mathcal G_0$ and the self-energy $\Sigma$ of the impurity: one-particle quantities, which any DMFT run gives;
- $G_4$ of the impurity, from which `opendf` computes $F$.

### Two ways to get the input

| | Everything in one run | Two runs |
| :-- | :------------------- | :------- |
| What you do | measure $G_4$ in every DMFT iteration | converge DMFT without $G_4$, then do one iteration with it |
| Good for | a first look, short runs | expensive measurements, clusters |
| Files for `opendf` | `sim.h5` and the last `Greens_<n>.h5` of the run | the same two files of the four-point run, and `Greens_0.h5` of the one-particle run |

Measuring $G_4$ makes the solver slower, and only the last iteration is used. In the second way, you measure $G_4$ once, and you can choose the time for the one-particle functions and for $G_4$ separately. The price is that you have to handle two more files.

**In the second way, both runs have to start from the same bath.** `run.sh` therefore copies the bath of the converged loop to `bath.h5`, and uses it in the two final iterations.

Neither way is always better. Which one gives smaller errors in the same time depends on the quantity and on how you divide the time.

### Parameters

The physical parameters and the sizes are the same in all runs:

| Parameter | Meaning | Value |
| :-------- | :------ | :---- |
| `t`, `U` | hopping and on-site interaction | $1$, $2$ |
| `BETA` | inverse temperature | $3$ |
| `MU` | chemical potential ($0$ is half filling) | $0$ |
| `N`, `NMATSUBARA` | imaginary times and Matsubara frequencies of $G$ | $256$, $128$ |
| `dca.LATTICE`, `dca.SITES` | one site: DCA is then single-site DMFT | `Betts2D-1A`, $1$ |
| `dca.LATTICE_LIBRARY` | cluster definition file installed with ALPS | `share/alps/dca/cluster.xml` |
| `dca.L` | lattice momenta per direction in DMFT | $32$ |
| `dca.G0_OMEGA_INPUT` | bath to start from; if the file does not exist, the noninteracting one is used and written to it | `G0_start.h5` |
| `dca.G0_OMEGA_OUTPUT` | bath for the next iteration | `G0_out.h5` |
| `solver.SOLVER` | command that starts the solver | `ctaux` |
| `solver.INFILE_H5GF`, `solver.OUTFILE_H5GF` | files that pass $\mathcal G_0$ and $G$ between `dca` and `ctaux` | `alps_solver_in.h5gf`, `alps_solver_out.h5gf` |
| `ctaux.THERMALIZATION` | thermalization sweeps | $1000$ |
| `ctaux.N_MEAS` | sweeps between measurements | $4$ |
| `MAX_TIME` | upper limit of the time per iteration, in seconds | $600$ |

These lines switch on the measurement of $G_4$. They are in `parm_one_run` and `parm_four_point`:

| Parameter | Meaning | Value |
| :-------- | :------ | :---- |
| `ctaux.FOURPOINT_MEAS_TYPE` | measure $G_4$ | `MEAS_SPIN_CHANNEL_VERTEX` |
| `ctaux.FOURPOINT_CHANNELS` | only the particle-hole channel, which is all `opendf` needs | `PH` |
| `ctaux.NOMEGA4` | fermionic frequencies $n=-10\ldots9$ | $10$ |
| `ctaux.NOMEGA4_BOSE` | bosonic frequencies $m=-4\ldots4$ | $4$ |

The length of each run:

| Run | Iterations | `ctaux.SWEEPS` | `SEED` |
| :-- | :--------- | :------------- | :----- |
| `one_run` | $5$ | $300\,000$ | $11$ |
| `two_runs/loop` | $6$ | $200\,000$ | $21$ |
| `two_runs/one_particle` | $1$ | $1\,200\,000$ | $22$ |
| `two_runs/four_point` | $1$ | $600\,000$ | $31$ |

`opendf` gets its parameters on the command line:

| Option | Meaning | Value |
| :----- | :------ | :---- |
| `lattice` | the lattice of the DMFT run | `square` |
| `kpts` | momenta in each direction, as `dca.L` | $32$ |
| `nbosonic` | bosonic frequencies in the self-energy, $\lvert m\rvert<5$: all that were measured, `NOMEGA4_BOSE`$+1$ | $5$ |
| `input` | the `sim.h5` with $G_4$. `opendf` reads the bath from the last `Greens_<n>.h5` in the same directory | `sim.h5` |
| `ctaux_one_particle` | second way only: the file with $G$, $\mathcal G_0$ and $\Sigma$ | `one_particle/Greens_0.h5` |
| `output` | result | `df.h5` |

### The parameter files

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_one_run" data-filename="parm_one_run" target="_blank" rel="noopener">`parm_one_run`</a>, for everything in one run:

```
BETA = 3
MU = 0
U = 2
t = 1
N = 256
NMATSUBARA = 128
dca.LATTICE = Betts2D-1A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 1
dca.L = 32
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_out.h5
sc.MAX_IT = 5
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 300000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 4
ctaux.FOURPOINT_MEAS_TYPE = MEAS_SPIN_CHANNEL_VERTEX
ctaux.FOURPOINT_CHANNELS = PH
ctaux.NOMEGA4 = 10
ctaux.NOMEGA4_BOSE = 4
MAX_TIME = 600
SEED = 11
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_one_particle" data-filename="parm_one_particle" target="_blank" rel="noopener">`parm_one_particle`</a>, for the DMFT loop and the long one-particle iteration of the second way:

```
BETA = 3
MU = 0
U = 2
t = 1
N = 256
NMATSUBARA = 128
dca.LATTICE = Betts2D-1A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 1
dca.L = 32
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_out.h5
sc.MAX_IT = 6
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 200000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 4
MAX_TIME = 600
SEED = 21
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_four_point" data-filename="parm_four_point" target="_blank" rel="noopener">`parm_four_point`</a>, for the iteration with $G_4$ of the second way:

```
BETA = 3
MU = 0
U = 2
t = 1
N = 256
NMATSUBARA = 128
dca.LATTICE = Betts2D-1A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 1
dca.L = 32
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_out.h5
sc.MAX_IT = 1
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 600000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 4
ctaux.FOURPOINT_MEAS_TYPE = MEAS_SPIN_CHANNEL_VERTEX
ctaux.FOURPOINT_CHANNELS = PH
ctaux.NOMEGA4 = 10
ctaux.NOMEGA4_BOSE = 4
MAX_TIME = 600
SEED = 31
```

`run.sh` gives `dca` the path of the cluster library on the command line.

### Lattice

The lattice is the infinite square lattice, with the hopping $t$ on every bond and the interaction $U$ on every site. DMFT treats one site, marked `@`, exactly, and replaces the rest by a bath:

```
        o---t---o---t---o        o   : lattice site, on-site interaction U
        |       |       |        @   : the impurity of DMFT, interaction U
        t       t       t        - | : nearest-neighbor bond, hopping t
        |       |       |
        o---t---@---t---o
        |       |       |
        t       t       t
        |       |       |
        o---t---o---t---o
```

This lattice was chosen because its Fermi surface at half filling is a square, and the vector $\mathbf Q=(\pi,\pi)$ connects its opposite sides. This makes the antiferromagnetic fluctuations strong.

For `dca`, the lattice is the one-site cluster `Betts2D-1A` of the cluster library `share/alps/dca/cluster.xml`, which uses the format of the [ALPS lattice library](../../../documentation/intro/latticehowtos). `opendf` has the lattice built in.

### Method choice

The two-particle Green's function has three frequencies, here $9\times20\times20$ values, and is the expensive part. `ctaux` is fast at this weak interaction: the average expansion order is only 2.8, and there is no sign problem on one site. `opendf` itself takes one or two seconds.

A DCA calculation that resolves the momentum dependence in the same way needs clusters of about 50 sites. Dual fermions are an approximation, though. At these parameters, $\Sigma$ agrees with DCA on 50 sites within about 3% at $(\pi,\pi)$. This comparison has not been made at other parameters.

### Running the simulation

The files are in the directory `tutorials/dmft-10-opendf` of your ALPS installation (`share/alps/tutorials/dmft-10-opendf`), or can be downloaded: <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_one_run" data-filename="parm_one_run" target="_blank" rel="noopener">`parm_one_run`</a>, <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_one_particle" data-filename="parm_one_particle" target="_blank" rel="noopener">`parm_one_particle`</a>, <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_four_point" data-filename="parm_four_point" target="_blank" rel="noopener">`parm_four_point`</a>, <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a>, <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/convergence.py" data-filename="convergence.py" target="_blank" rel="noopener">`convergence.py`</a> and <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>. Run both ways from an empty working directory:

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dmft10 && cd dmft10
sh /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/run.sh
```

If ALPS was built with MPI, `NP=4 sh .../run.sh` runs the solver on four processes and takes about a quarter of the time. `ROUTE=one_run` or `ROUTE=two_runs` runs only one of the two ways. The script:

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
#
# DMFT-10: dual fermions with opendf, for the half-filled Hubbard model on the
# square lattice at U/t = 2, T/t = 1/3.
#
# Usage: sh /path/to/dmft-10-opendf/run.sh, from an empty working directory.
#
# Runs both routes of the tutorial in the current directory, about ten minutes
# on one core, and then analyze.py. dca, ctaux and opendf must be on the PATH.
# Environment variables:
#   NP     MPI ranks of ctaux (default 1). More ranks make it faster, not more
#          precise: the total number of sweeps stays the same.
#   ROUTE  one_run, two_runs or both (default both)
# The cluster library is taken from <prefix>/share/alps/dca/cluster.xml next to
# the dca on the PATH; set DCA_CLUSTER_LIBRARY to use another file.
set -e

here=$(cd "$(dirname "$0")" && pwd)
NP=${NP:-1}
ROUTE=${ROUTE:-both}

stop() { echo "run.sh: $*" >&2; exit 1; }
case $ROUTE in one_run|two_runs|both) ;; *) stop "ROUTE is one_run, two_runs or both" ;; esac
for program in dca ctaux opendf; do
  command -v "$program" >/dev/null 2>&1 || stop "$program is not on the PATH"
done
library=${DCA_CLUSTER_LIBRARY:-$(dirname "$(command -v dca)")/../share/alps/dca/cluster.xml}
[ -f "$library" ] || stop "no cluster library at $library; set DCA_CLUSTER_LIBRARY"

# One thread per process: multithreaded BLAS would oversubscribe the cores.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1

# run_dca DIR PARAMETER_FILE SWEEPS [--NAME=value ...]: dca in DIR, which must be new
run_dca() {
  dir=$1; file=$2; sweeps=$3; shift 3
  mkdir -p "$(dirname "$dir")" && mkdir "$dir" || stop "start from an empty directory"
  solver=ctaux; [ "$NP" -eq 1 ] || solver="mpirun -np $NP ctaux"
  start=$(date +%s)
  (cd "$dir" && dca "$here/$file" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --ctaux.SWEEPS=$((sweeps / NP)) "$@" > dca.log 2>&1) || stop "dca failed, see $dir/dca.log"
  echo "$dir: $(( $(date +%s) - start )) s"
}

# run_opendf DIR OPTIONS: opendf in DIR. Exit code 2: the ladder diverges.
run_opendf() {
  dir=$1; shift
  (cd "$dir" && opendf --lattice=square --kpts=32 --nbosonic=5 --output=df.h5 "$@" \
      > opendf.log 2>&1) || stop "opendf failed, see $dir/opendf.log"
  echo "$dir: opendf finished"
}

if [ "$ROUTE" != two_runs ]; then
  # Route 1: every iteration measures G4. sim.h5 holds the last one, and opendf reads
  # its bath from the last Greens_<n>.h5.
  run_dca one_run parm_one_run 300000
  run_opendf one_run --input=sim.h5
fi

if [ "$ROUTE" != one_run ]; then
  # Route 2, one-particle part: converge the bath, then one long iteration from it.
  run_dca two_runs/loop parm_one_particle 200000
  cp two_runs/loop/G0_out.h5 two_runs/bath.h5
  run_dca two_runs/one_particle parm_one_particle 1200000 \
      --dca.G0_OMEGA_INPUT=../bath.h5 --sc.MAX_IT=1 --SEED=22
  # Route 2, four-point part: one iteration from the same bath, with G4.
  run_dca two_runs/four_point parm_four_point 600000 --dca.G0_OMEGA_INPUT=../bath.h5
  run_opendf two_runs --input=four_point/sim.h5 --ctaux_one_particle=one_particle/Greens_0.h5
fi

python3 "$here/analyze.py"
```

It prints the time of each step:

```
one_run: 270 s
one_run: opendf finished
two_runs/loop: 132 s
two_runs/one_particle: 133 s
two_runs/four_point: 105 s
two_runs: opendf finished
```

**Is DMFT converged?** `opendf` cannot tell for certain, so look at the iterations yourself. <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/convergence.py" data-filename="convergence.py" target="_blank" rel="noopener">`convergence.py`</a> prints the impurity self-energy and the change of the bath in each iteration:

```bash
python3 /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/convergence.py two_runs/loop/Greens_*.h5
```

```
file                          Re Sigma   Im Sigma   change of 1/G0
two_runs/loop/Greens_0.h5      0.00000   -0.09961   
two_runs/loop/Greens_1.h5      0.00000   -0.10706   0.01907
two_runs/loop/Greens_2.h5      0.00000   -0.10571   0.00118
two_runs/loop/Greens_3.h5      0.00000   -0.10536   0.00103
two_runs/loop/Greens_4.h5      0.00000   -0.10395   0.00014
two_runs/loop/Greens_5.h5      0.00000   -0.10428   0.00047
```

The change of the bath must fall until it stays at the level of the statistical noise, and $\Sigma$ must scatter without a trend. This is reached here after two or three iterations. At lower temperature or larger $U$ it takes longer.

### Output data and plots

`opendf` writes everything to the group `/df` of `df.h5`. This tutorial uses:

| Path | Content |
| :--- | :------ |
| `df/status` | whether the result can be used |
| `df/sigma_lat` | $\Sigma(\mathbf k, i\omega_n)$ |
| `df/glat` | $G(\mathbf k, i\omega_n)$ |
| `df/spin_susc_W0.000000_k` | vertex part of the static spin susceptibility |

**The stored susceptibility needs two steps** before it can be compared with other results:

1. Multiply by 4. `opendf` stores the response of $S_z = (n_\uparrow-n_\downarrow)/2$, and usually the one of $n_\uparrow - n_\downarrow$ is shown.
2. Add the bubble, the part without vertex corrections. It is left out because it needs many more frequencies than the vertex has:

$$
\chi(\mathbf q) = 4\,\chi_{\rm stored}(\mathbf q) - \frac{2T}{N}\sum_{\mathbf k, n} G(\mathbf k, i\omega_n)\,G(\mathbf k+\mathbf q, i\omega_n).
$$

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>, which `run.sh` runs at the end, does both, checks the status, prints the results and makes the figure:

```python
# SPDX-License-Identifier: MIT
"""DMFT-10: analysis of the opendf results at U/t = 2, T/t = 1/3, half filling.

Reads df.h5 of both routes of run.sh in the current directory, checks the
status of opendf, prints the self-energy and the spin susceptibility at a few
momenta, and plots both along (0,0) - (pi,0) - (pi,pi) - (0,0) to opendf.png.
"""
import os
import sys
import numpy as np
import h5py

# name, result of opendf, one-particle functions that opendf used
ROUTES = [('one run', 'one_run/df.h5', 'one_run/Greens_4.h5'),
          ('two runs', 'two_runs/df.h5', 'two_runs/one_particle/Greens_0.h5')]


def read(f, name):
    """A complex array: the last dimension holds the real and the imaginary part."""
    d = f[name + '/data'][()]
    return d[..., 0] + 1j * d[..., 1]


def bubble(glat, sigma_imp, beta):
    """Spin susceptibility of n_up - n_dn without vertex corrections, for every q.

    -2 T/N sum_{k, n} G(k, n) G(k+q, n). opendf has G(k, n) at the frequencies of the
    vertex. Beyond them the self-energy is that of the impurity, and beyond those
    of dca it is 1/(i w), whose sum is known.
    """
    nf, nmax, nk = glat.shape[0] // 2, len(sigma_imp), glat.shape[1]
    k = 2 * np.pi * np.arange(nk) / nk
    eps = -2 * (np.cos(k)[:, None] + np.cos(k)[None, :])
    total = beta / (np.pi**2 * nmax) * np.ones((nk, nk))
    for n in range(nmax):  # n and -n-1 give complex conjugates
        g = glat[nf + n] if n < nf else 1 / (1j * (2 * n + 1) * np.pi / beta - eps - sigma_imp[n])
        gr = np.fft.fft2(g)  # the correlation sum_k G(k) G(k+q); G(k) = G(-k)
        total += -4 / beta * np.fft.ifft2(gr * gr).real / nk**2
    return total


def route(path, greens):
    with h5py.File(path, 'r') as f:
        status = {key: value[()] for key, value in f['df/status'].items()}
        print('  ' + '  '.join(f'{key} = {status[key]:.3g}' for key in
              ('converged', 'ladder_valid', 'susc_valid', 'max_eigenvalue', 'dmft_mismatch')))
        if not (status['converged'] and status['ladder_valid'] and status['susc_valid']):
            sys.exit(f'analyze.py: {path} is not a converged result')
        beta = f['df/parameters/beta'][()]
        sigma, glat = read(f, 'df/sigma_lat'), read(f, 'df/glat')
        # opendf saves <Sz Sz> without the bubble; n_up - n_dn = 2 Sz gives the factor 4
        vertex_part = 4 * read(f, 'df/spin_susc_W0.000000_k').real
    with h5py.File(greens, 'r') as f:
        sigma_imp = read(f, 'Sigma_komega')[:, 0, :].mean(axis=1)
    nf = len(sigma) // 2  # the first positive frequency
    return sigma[nf], sigma_imp[0], vertex_part + bubble(glat, sigma_imp, beta)


results = {}
for name, path, greens in ROUTES:
    if os.path.exists(path):
        print(f'Status of opendf, {name}')
        results[name] = route(path, greens)
if not results:
    sys.exit('analyze.py: no df.h5 found. Start it in the directory of run.sh.')

nk = len(next(iter(results.values()))[0])
h = nk // 2  # index of pi
points = {'(0,0)': (0, 0), '(pi,0)': (h, 0), '(pi,pi)': (h, h), '(pi/2,pi/2)': (h // 2, h // 2)}
print('\nSelf-energy at the lowest Matsubara frequency, and static spin susceptibility')
print('             ' + ''.join(f'{name:>33s}' for name in results))
print('  k or q     ' + '    Re Sigma  Im Sigma   chi_spin' * len(results))
for label, p in points.items():
    print(f'  {label:12s}' + ''.join(f'   {s[p].real:9.4f} {s[p].imag:9.4f}  {c[p]:9.4f}' for s, _, c in results.values()))
print('  DMFT        ' + ''.join(f'   {s0.real:9.4f} {s0.imag:9.4f}           ' for _, s0, _ in results.values()))

# --- Plot along the cut
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
cut = [(i, 0) for i in range(h)] + [(h, i) for i in range(h)] + [(h - i, h - i) for i in range(h + 1)]
steps = [0] + [np.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(cut[1:], cut)]
x = np.cumsum(steps)
at = tuple(np.array(cut).T)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
style = {'one run': dict(color='#257de0', marker='o'), 'two runs': dict(color='#f47230', marker='s', mfc='none')}
for name, (sigma, sigma_imp, chi) in results.items():
    for a, y, y0 in [(ax[0], sigma.real, sigma_imp.real), (ax[1], sigma.imag, sigma_imp.imag), (ax[2], chi, None)]:
        a.plot(x, y[at], lw=1.5, ms=4, markevery=2, label='dual fermions, ' + name, **style[name])
        if y0 is not None:
            a.axhline(y0, color=style[name]['color'], lw=1, ls=':', label='DMFT, ' + name)
ax[0].set_ylabel(r'Re $\Sigma(k, i\omega_0)\,/\,t$')
ax[1].set_ylabel(r'Im $\Sigma(k, i\omega_0)\,/\,t$')
ax[2].set_ylabel(r'$\chi_{\rm spin}(q, \Omega=0)\,t$')
ax[0].legend(frameon=False, fontsize=8)
ax[2].set_ylim(bottom=0)
for a in ax:
    a.set_xticks([x[0], x[h], x[2 * h], x[-1]], ['(0,0)', r'($\pi$,0)', r'($\pi$,$\pi$)', '(0,0)'])
    a.set_xlim(x[0], x[-1])
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.suptitle(r'Square lattice, $U/t = 2$, $T/t = 1/3$, half filling', fontsize=11)
fig.tight_layout()
fig.savefig('opendf.png', dpi=150)
```

Its output for the runs above:

```
Status of opendf, one run
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.364  dmft_mismatch = 2.1e-06
Status of opendf, two runs
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.366  dmft_mismatch = 5.89e-06

Self-energy at the lowest Matsubara frequency, and static spin susceptibility
                                       one run                         two runs
  k or q         Re Sigma  Im Sigma   chi_spin    Re Sigma  Im Sigma   chi_spin
  (0,0)            -0.0334   -0.0905     0.5446     -0.0336   -0.0911     0.5452
  (pi,0)            0.0000   -0.1209     0.5083      0.0000   -0.1219     0.5089
  (pi,pi)           0.0334   -0.0905     1.7261      0.0336   -0.0911     1.7338
  (pi/2,pi/2)       0.0000   -0.1070     0.6978      0.0000   -0.1078     0.6990
  DMFT              0.0000   -0.1036                 0.0000   -0.1044
```

![Self-energy at the lowest Matsubara frequency and static spin susceptibility along (0,0), (pi,0), (pi,pi), (0,0), from one run and from two runs](/figs/dmft10_opendf.png)

The dotted lines are DMFT, and the curves are dual fermions.

- **Self-energy.** DMFT gives one value for all momenta. With dual fermions, $\lvert\mathrm{Im}\,\Sigma\rvert$ is about 13% larger at the antinode $(\pi,0)$ than at the node $(\pi/2,\pi/2)$. Away from the Fermi surface it is smaller than in DMFT. The real part is zero on the Fermi surface. Elsewhere it has the same sign as $\varepsilon_{\mathbf k}$, so it makes the band wider.
- **Spin susceptibility.** It has a sharp maximum at $\mathbf Q=(\pi,\pi)$: antiferromagnetic fluctuations.
- **The two ways agree** within 1% for $\Sigma$ and 0.5% for $\chi$. Their difference shows the size of the statistical error, which `opendf` does not calculate. To measure it, repeat the runs with other seeds.

**How accurate are the numbers?** At $(\pi,0)$, runs of 128 CPU minutes give $\mathrm{Im}\,\Sigma = -0.1216(1)$. The susceptibility has a larger, systematic error: the vertex has only 10 positive frequencies. With more of them, $\chi(\pi,\pi)$ would grow by about 6%, to between 1.83 and 1.84.

All iterations of one `dca` call use the same `SEED`. Their noise is then nearly the same, and the small changes in the last iterations do not show the statistical error, which is about ten times larger.

### On a cluster

For longer calculations, give each step its own job, with its own resources. The directory [`cluster`](https://github.com/ALPSim/ALPS/tree/master/tutorials/dmft-10-opendf/cluster) of the tutorial has scripts for the batch system Slurm:

| Job | What it does | Resources | Needs | Gives |
| :-- | :----------- | :-------- | :---- | :---- |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_loop.sh" data-filename="job_loop.sh" target="_blank" rel="noopener">`job_loop.sh`</a> | converges the bath, without $G_4$ | 16 cores | – | `bath.h5` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_one_particle.sh" data-filename="job_one_particle.sh" target="_blank" rel="noopener">`job_one_particle.sh`</a> | one long iteration, for $G$ and $\Sigma$ | 16 cores | `bath.h5` | `one_particle/Greens_0.h5` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_four_point.sh" data-filename="job_four_point.sh" target="_blank" rel="noopener">`job_four_point.sh`</a> | four independent iterations with $G_4$ | 4 × 16 cores | `bath.h5` | `four_point_<i>/` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_opendf.sh" data-filename="job_opendf.sh" target="_blank" rel="noopener">`job_opendf.sh`</a> | averages the $G_4$ runs and runs `opendf` | 1 core | both | `df.h5` |

Copy them with the parameter files to a directory that all nodes can see. Put the path of ALPS and the modules of your cluster in <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/settings.sh" data-filename="settings.sh" target="_blank" rel="noopener">`settings.sh`</a>, adjust the times and numbers of cores at the top of each job, and submit all of them at once:

```bash
mkdir my_run && cd my_run
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/parm_* .
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/cluster/*.sh .
# edit settings.sh, then
sh submit.sh
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/submit.sh" data-filename="submit.sh" target="_blank" rel="noopener">`submit.sh`</a> makes each job wait for the ones it needs:

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
# Submits all stages; each waits for the ones it needs. After a stopped job, run
# it again in the same directory: complete stages end at once.
set -e
loop=$(sbatch --parsable job_loop.sh)
g=$(sbatch --parsable --dependency=afterok:$loop job_one_particle.sh)
g4=$(sbatch --parsable --dependency=afterok:$loop job_four_point.sh)
df=$(sbatch --parsable --dependency=afterok:$g:$g4 job_opendf.sh)
echo "loop $loop, one-particle run $g, four-point runs $g4, opendf $df"
```

The settings, and the function that runs one iteration from the converged bath:

```sh
# SPDX-License-Identifier: MIT
# Read by all jobs. Edit this file for your cluster.

# The modules ALPS was built with, for example:
# module load gcc openmpi hdf5 openblas
prefix=/path-to-alps-installation
export PATH=$prefix/bin:$PATH
library=$prefix/share/alps/dca/cluster.xml

# How dca starts the solver: with srun or with mpirun, as your cluster wants it.
solver="srun ctaux"

NITER=10                 # DMFT iterations

# One thread per MPI rank.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1

stop() { echo "$0: $*" >&2; exit 1; }
cd "${SLURM_SUBMIT_DIR:-.}" || exit 1
work=$PWD
for program in dca ctaux opendf; do
  command -v $program > /dev/null || stop "$program is not on the PATH, see settings.sh"
done
[ -f "$library" ] || stop "no cluster library at $library, see settings.sh"

# one_iteration DIR PARAMETER_FILE [--NAME=value ...]: one dca iteration from bath.h5.
# DIR appears only when the iteration is complete; a second call then does nothing.
one_iteration() {
  dir=$1; file=$work/$2; shift 2
  [ ! -d "$dir" ] || { echo "$dir is complete"; return 0; }
  # Without this file dca would start from U = 0, with a warning only.
  [ -s "$work/bath.h5" ] || stop "no bath.h5: run job_loop.sh first"
  rm -rf "$dir.partial" && mkdir "$dir.partial" && cd "$dir.partial" || exit 1
  dca "$file" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --dca.G0_OMEGA_INPUT="$work/bath.h5" --sc.MAX_IT=1 "$@" > dca.log 2>&1 || stop "dca failed, see $dir.partial/dca.log"
  ! grep -q "Input file could not be found" dca.log || stop "dca did not find bath.h5"
  cd "$work" && mv "$dir.partial" "$dir"
}
```

The first stage:

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 1: converge the DMFT bath, without the four-point measurement.
#SBATCH --job-name=df-loop
#SBATCH --ntasks=16
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=00:30:00
#SBATCH --output=%x-%j.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

# Iteration i reads G0_<i>.h5 and writes G0_<i+1>.h5. G0_<i+1>.h5 gets its name
# only when the iteration is complete, so a job that was stopped continues with
# the iteration it was in. G0_0.h5 is the noninteracting bath, made by dca.
mkdir -p loop && cd loop || exit 1
i=0
while [ -s G0_$((i + 1)).h5 ]; do i=$((i + 1)); done
while [ $i -lt "$NITER" ]; do
  dca "$work/parm_one_particle" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --dca.G0_OMEGA_INPUT=G0_$i.h5 --dca.G0_OMEGA_OUTPUT=G0_new.h5 --sc.MAX_IT=1 \
      --ctaux.SWEEPS=100000 --MAX_TIME=120 --SEED=$((100 + i)) > dca_$i.log 2>&1 || stop "dca failed, see loop/dca_$i.log"
  mv Greens_0.h5 Greens_it$i.h5 && mv G0_new.h5 G0_$((i + 1)).h5 || exit 1
  i=$((i + 1))
done
cp G0_$i.h5 ../bath.tmp && mv ../bath.tmp ../bath.h5
```

The two stages that start from `bath.h5`:

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 2a: one long iteration from the converged bath, for G and Sigma.
#SBATCH --job-name=df-g
#SBATCH --ntasks=16
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

# No limit on the sweeps: each rank stops after MAX_TIME seconds. ctaux writes
# its results only then, so MAX_TIME must be well below --time.
one_iteration one_particle parm_one_particle --ctaux.SWEEPS=1000000000 --MAX_TIME=3000 --SEED=200
```

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 2b: iterations from the same bath with the four-point measurement. The
# tasks of the array are independent runs, which opendf averages.
#SBATCH --job-name=df-g4
#SBATCH --array=1-4
#SBATCH --ntasks=16
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%A_%a.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

n=${SLURM_ARRAY_TASK_ID:-1}
one_iteration four_point_$n parm_four_point --ctaux.SWEEPS=1000000000 --MAX_TIME=3000 --SEED=$((300 + n))
```

And the last one:

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 3: opendf, on one core.
#SBATCH --job-name=df
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=2G
#SBATCH --time=00:30:00
#SBATCH --output=%x-%j.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

# All complete four-point runs, as a list.
sims=
for dir in four_point_*[0-9]; do
  [ -d "$dir" ] || stop "no complete four-point run"
  sims=$sims,$dir/sim.h5
done
echo "four-point runs: $sims"
opendf --lattice=square --kpts=32 --nbosonic=5 \
  --input="${sims#,}" --ctaux_one_particle=one_particle/Greens_0.h5 --output=df.h5
```

**If a job stops,** for example at its time limit, run `sh submit.sh` again in the same directory. First cancel the jobs that still wait for the stopped one (`scancel`). The loop continues with the iteration in which it was stopped. The other stages run again if they were not complete, and end at once if they were.

- `ctaux` writes its results only at the end. Keep `MAX_TIME` well below the time limit of the job, or the run is lost.
- To change a parameter, use a new directory. Otherwise the complete stages keep their old results.
- For smaller errors, add $G_4$ runs later: submit `job_four_point.sh` with `--array=5-8`, and then `job_opendf.sh` again. It takes all complete runs.

{{< callout type="warning" >}}
These scripts were tested without a batch system: the jobs were run one after the other on one computer, with a stand-in for `sbatch` and `srun`, including a stopped and a repeated job. They have not been run under Slurm yet.
{{< /callout >}}

### If something goes wrong

The messages you are most likely to meet:

| Message | What to do |
| :------ | :--------- |
| `cluster library: /path-to-alps-installation/... could not be opened.` | Give the real path with `--dca.LATTICE_LIBRARY=...`, as above. |
| `ctaux: not found`, then `System error code 32512` | `ctaux` is not on the `PATH`, or was not built (`-DALPS_ENABLE_NFFT=ON`). |
| `System error code 256 encountered when executing command` | `ctaux` stopped. The reason is a few lines above, after `ctaux: error`. |
| `no observable G4_... in sim.h5: was ctaux run with ctaux.FOURPOINT_MEAS_TYPE = ...?` | The run did not measure $G_4$. Use `parm_one_run` or `parm_four_point`, and check the spelling: `dca` and `ctaux` ignore parameters they do not know. |
| `start from an empty directory` | `run.sh` found results of an earlier run. Use a new directory. |

The [reference page](../../../documentation/methods/dmft/opendf#troubleshooting) has the complete list.

### Summary and outlook

Starting from a DMFT solution, dual fermions give a self-energy that depends on the momentum: at $U/t=2$ and $T/t=1/3$, $\lvert\mathrm{Im}\,\Sigma\rvert$ is larger at $(\pi,0)$ than at $(\pi/2,\pi/2)$, and both differ from the DMFT value. The spin susceptibility has its maximum at $(\pi,\pi)$.

1. Run `opendf` with `--nbosonic=1`, which keeps only the static fluctuations. Which changes more, the real or the imaginary part of $\Sigma$?
2. Lower the temperature to $T/t=0.25$ (`BETA = 4`). How do the largest eigenvalue of the ladder and the difference between $(\pi,0)$ and $(\pi/2,\pi/2)$ change?
3. The stored susceptibility misses the frequencies outside the box of `NOMEGA4`. Measure with `NOMEGA4` of 6, 8 and 10, plot $\chi(\pi,\pi)$ against $1/$`NOMEGA4` and extrapolate. Long runs give 1.83 to 1.84.
4. Repeat the four-point run with three other seeds. How large is the statistical error of $\Sigma(\pi,0)$ and of $\chi(\pi,\pi)$? Which of the two gains more from a longer one-particle run?
5. Add a next-nearest-neighbor hopping with `tprime = -0.25` and use `--lattice=square_nnn`. Where is $\lvert\mathrm{Im}\,\Sigma\rvert$ largest now? `MU = 0` is no longer half filling.
