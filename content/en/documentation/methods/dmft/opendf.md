---
title: Dual Fermions (OpenDF)
linkTitle: OpenDF
description: "Momentum-dependent self-energies and susceptibilities of the Hubbard model with dual fermions, from one parameter file with opendf_run."
math: true
weight: 30
---

The dual fermion method adds momentum dependence to a single-site DMFT solution of the Hubbard model. DMFT gives a self-energy $\Sigma(i\omega_n)$ that is the same for all momenta. The ALPS program `opendf` starts from a DMFT solution and computes $\Sigma(\mathbf k, i\omega_n)$, $G(\mathbf k, i\omega_n)$ and the spin and charge susceptibilities $\chi(\mathbf q, i\Omega_m)$.

What DMFT leaves out is described by new ("dual") fermions. They interact through the **vertex**: the effective interaction of two electrons on the DMFT impurity, which is computed from its two-particle Green's function. `opendf` uses the ladder approximation: it includes the repeated scattering of two particles, which is how spin and charge fluctuations build up, and leaves out more complicated processes.

**`opendf_run` is a script that comes with ALPS and runs the ALPS programs for you**, from one parameter file, in three steps:

1. The program `dca` with the solver `ctaux` converges DMFT (directory `dmft/`).
2. The same programs run one longer iteration, which measures the two-particle Green's function (`vertex/`).
3. `opendf_run` then runs the ALPS `opendf` code on that result (`df/`).

The script contains no physics of its own. It passes files and parameters from one program to the next, and keeps them in the three directories.

**Use dual fermions when**

- you want spatial correlations beyond DMFT, of a longer range than a [DCA](../dca) cluster can hold;
- you need smooth functions of the momentum, where DCA gives one value per patch;
- DMFT is a reasonable starting point.

**Do not use them when**

- the system is ordered: only the paramagnetic phase is treated;
- the system is close to ordering: with very strong fluctuations the method breaks down, and `opendf` [refuses](#can-the-result-be-trusted) the result;
- you need a controlled error: only a comparison with other methods shows how good the approximation is.

{{< callout type="info" >}}
The programs are not in ALPS 3.1.0 or in the `pyalps` package. [Build the `master` branch from source](../../../../start/source) with the libraries Eigen, FFTW and NFFT and the CMake option `-DALPS_ENABLE_NFFT=ON`. Parallel runs need `-DALPS_ENABLE_MPI=ON`.
{{< /callout >}}

## Run a calculation

Write a parameter file `params.ini` in an empty directory. Only the first three lines are required:

```ini
lattice = square
U = 2
BETA = 3

dmft_time = 20
processes = 4
```

The others make this a first try of about nine minutes on four cores. Start it with

```ShellSession
opendf_run params.ini
```

It prints:

```text
square lattice, U = 2, t = 1, BETA = 3, MU = 0

DMFT: 10 iterations of 20 s on 4 processes, in dmft/
  iteration   Im Sigma(iw0)   change of the bath
          1        -0.10110   
          2        -0.10419              0.01854
          3        -0.10192              0.00063
        ...
          9        -0.10303              0.00020
         10        -0.10325              0.00006
  Settled: the bath (1/G0 at the ten lowest frequencies) changed by less than 0.02 t in each of the last two iterations.

Four-point measurement: one iteration of 240 s (12 x dmft_time) on 4 processes from the last bath, in vertex/
  done in 240 s

OpenDF: runs the ALPS code opendf, in df/
  done in 55 s

  Dual fermion iterations: converged after 3, residual 6.79061e-08
  Ladder: converges, largest leading eigenvalue 0.363926
  Bosonic frequencies in the self-energy: 9 of the 9 non-negative ones of the vertex
  Self-energy at the lowest Matsubara frequency, mu = 0:
    k = (0.500 pi, 0.500 pi): Re 0, Im -0.107414
    k = (1.000 pi, 0.000 pi): Re 0, Im -0.121308
  Largest static susceptibility, with the lattice bubble:
    spin_susc_full 0.454454 at q = (1.000 pi, 1.000 pi)
    charge_susc_full 0.187744 at q = (1.000 pi, 1.000 pi)
    (the susceptibility of n_up - n_dn is 4 times that of spin)
```

Check four things:

- **`Settled`:** the DMFT no longer changes from one iteration to the next. This does not test the statistical error: the numbers in the column `Im Sigma(iw0)` should scatter little in the last iterations.
- **`Dual fermion iterations: converged`.**
- **`Ladder: converges`:** the contributions of repeated scattering add up to a finite result. This must be so, otherwise the numbers have no meaning. The eigenvalue in this line must be below 1.
- There is no line with `Warning`.

The result is in `df/df.h5`. The tutorial [DMFT-10](../../../../tutorials/dmft/dmft10) goes through a complete example with plots.

## Parameters

`opendf_run --help` lists all parameters. These are the ones you normally change:

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| lattice | required | `square`, `square_nnn` (with $t'$ on both diagonals) or `cubic1d`. |
| U | required | On-site interaction. |
| BETA | required | Inverse temperature. |
| MU | 0 | Chemical potential. 0 is half filling for $t'=0$. |
| t, tp | 1, none | Nearest-neighbor hopping $t$, and $t'$ for `square_nnn`, with the sign convention of [`dca`](../dca#the-dca-program). |
| kpts | 32 | Number of momenta in each direction, see [below](#frequencies-and-momenta). |
| dmft_iterations | 10 | Number of DMFT iterations. |
| dmft_time | 300 | Seconds per DMFT iteration. |
| vertex_factor | 12 | Length of step 2, the measurement for the vertex, in units of one DMFT iteration. |
| NOMEGA4 | 64 | Positive fermionic frequencies of the vertex, see [below](#frequencies-and-momenta). |
| NOMEGA4_BOSE | 8 | Positive bosonic frequencies of the vertex. |
| SEED | 1 | Random seed. |
| processes | 1 | Number of MPI processes. |

With the defaults, a calculation takes one hour and 50 minutes: more processes give smaller errors, not a shorter run. `dmft_sweeps` instead of `dmft_time` fixes the number of Monte Carlo sweeps, which makes the results reproducible. `vertex_time` or `vertex_sweeps` instead of `vertex_factor` sets the length of the vertex measurement directly.

- **More `dmft_iterations`** are needed if the numbers in the DMFT table still drift in one direction, **a longer `dmft_time`** if they scatter.
- **A larger `vertex_factor`** is needed if the dual fermion results change visibly with the `SEED`. The right value depends on the problem: low temperature needs more frequencies, and then each sample takes longer. To repeat only steps 2 and 3, rename `vertex` and `df` and start again, for example with `opendf_run params.ini --vertex_factor=30`.
- **A fixed density** instead of `MU`: set `sc.ADJUST_MU = true` and `sc.TARGET_DENSITY`, for example to `0.9`. The loop then needs more iterations. The summary shows the $\mu$ that was found.
- **Other parameters** of `dca`, `ctaux` and `opendf` can be given too, for example `df_sc_mix = 0.5` if the dual fermion iterations do not converge. `opendf_run` sets `ctaux.FOURPOINT_BINNING = false`, which makes step 2 faster; the error bars of the two-particle Green's function are then not reliable. `opendf` does not use them. Set it to `true` if you need them.

Any parameter can be replaced on the command line, as in `opendf_run params.ini --U=3`.

### Frequencies and momenta

| Grid | Default | Covers, at `BETA = 3` | at `BETA = 10` |
| :--- | :------ | :-------------------- | :------------- |
| `NOMEGA4 = 64` | 128 fermionic frequencies, $n=-64\ldots63$ | $\lvert\omega_n\rvert \le 133\,t$ | $40\,t$ |
| `NOMEGA4_BOSE = 8` | 17 bosonic frequencies, $m=-8\ldots8$ | $\lvert\Omega_m\rvert \le 17\,t$ | $5\,t$ |
| `kpts = 32` | $32\times32$ momenta, for DMFT and `opendf` alike | | |

- **At low temperature, raise `NOMEGA4_BOSE` until $\mathrm{Re}\,\Sigma$ stops changing**, and check `NOMEGA4` in the same way. Their number is fixed, so the energy they cover falls with the temperature. At $U/t=2$, going from 8 to 12 changed $\mathrm{Re}\,\Sigma(\pi,\pi)$ by 0.3% at `BETA = 3`, but by 4% at `BETA = 10`. $\mathrm{Im}\,\Sigma$ at $(\pi,0)$ hardly depends on it.
- **Cost:** with twice the `NOMEGA4`, step 2 takes about 4 times as long for the same number of sweeps, and `opendf` took 6.5 times as long in a test. Raising `NOMEGA4_BOSE` from 3 to 8 makes step 2 almost twice as long.
- **Raise `kpts`** at low temperature and close to magnetic order, where the results vary sharply with momentum. It must be even; a multiple of 4 has $(\pi/2,\pi/2)$ on the mesh.
- `N` and `NMATSUBARA`, the DMFT grids, are set from `BETA`, `U` and `t`.

## Stages, restarts and clusters

**One stage at a time.** `--stage=dmft`, `--stage=vertex` and `--stage=df` run only step 1, 2 or 3. The results are in the directory of the same name. `--dry-run` shows what would be done.

**After a stop**, start the same command again. Finished stages and DMFT iterations are kept; the interrupted one starts again, because the solver saves its results only at the end.

**Use a new directory for each set of parameters.** If a directory was computed with other parameters, `opendf_run` stops and names the difference. To repeat only the last steps, rename their directories. This runs `opendf` again with the static fluctuations only:

```ShellSession
mv df df_all
opendf_run params.ini --stage=df --nbosonic=1
```

Likewise, rename `vertex` and `df` to continue the DMFT loop with a larger `dmft_iterations`.

### On a cluster

ALPS must be built with MPI. Call `opendf_run` once, without `mpirun` or `srun`; it starts the parallel programs itself:

```ShellSession
opendf_run params.ini --processes="$SLURM_NTASKS" --launcher=srun
```

The Slurm script <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/job.sh" data-filename="job.sh" target="_blank" rel="noopener">`job.sh`</a> runs everything in one job, or one job per stage. It was tested with a stand-in for `srun`, not yet under Slurm. The job must have more time than (`dmft_iterations` + `vertex_factor`) × `dmft_time`.

**How `opendf` uses the processes.** It divides the pairs of a bosonic frequency and a momentum $\mathbf q$, where momenta related by symmetry count once: 153 for $32\times32$ on the square lattice. So you can use more processes than bosonic frequencies, and a larger `NOMEGA4_BOSE` gives more work that divides well. Start-up and file access are not divided, and every process holds all data. With $64\times64$ momenta, `NOMEGA4 = 32` and `NOMEGA4_BOSE = 4`, `opendf` took 63 s on one core, 17 s on four and 9.2 s on eight.

## Results

Everything is in the group `/df` of `df/df.h5`. Most people need:

| **Path** | **Content** |
| :------- | :---------- |
| `status/` | what is valid, see [below](#can-the-result-be-trusted) |
| `sigma_lat`, `glat` | $\Sigma(\mathbf k, i\omega_n)$ and $G(\mathbf k, i\omega_n)$ |
| `sigma_dmft` | $\Sigma(i\omega_n)$ of DMFT |
| `spin_susc_full_W<Ω>_k`, `charge_susc_full_W<Ω>_k` | susceptibilities as functions of $\mathbf q$; the static ones have `W0.000000` |
| `spin_eigenvalue_W<Ω>_k`, `charge_eigenvalue_W<Ω>_k` | how close the system is to ordering with the wave vector $\mathbf q$; 1 is an instability |

The [README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md#output) lists the others. Do not use `spin_susc` and `charge_susc` without `full`: they are only a part of the susceptibilities and can be negative.

Each function has `data`, with the real and imaginary part in the last dimension, and `grids/<i>/values`, the frequencies or momenta of dimension `i`. Momenta run from 0 to $2\pi$:

```python
import h5py

with h5py.File("df/df.h5", "r") as f:
    status = {name: value[()] for name, value in f["df/status"].items()}
    sigma = f["df/sigma_lat/data"][()]  # (frequency, kx, ky, re/im)
    chi = f["df/spin_susc_full_W0.000000_k/data"][()]  # (qx, qy, re/im)

assert status["converged"] and status["ladder_valid"] and status["susc_valid"]
w0 = sigma.shape[0] // 2    # the first positive frequency
pi = sigma.shape[1] // 2    # the index of k = pi
print("Im Sigma at (pi, 0):", sigma[w0, pi, 0, 1])
print("spin susceptibility of n_up - n_dn at (pi, pi):", 4 * chi[pi, pi, 0])
```

### Normalization of the susceptibilities

- `spin_susc_full` is $\int_0^\beta d\tau\, \langle S_z(\tau) S_z\rangle$. **Multiply it by 4** for the susceptibility of $m = n_\uparrow - n_\downarrow = 2S_z$.
- `charge_susc_full` is $\frac12 \int_0^\beta d\tau\, \langle \delta n(\tau)\, \delta n\rangle$. **Multiply it by 2** for the susceptibility of $n = n_\uparrow + n_\downarrow$.

### Can the result be trusted?

| Entry of `/df/status` | Good value | Meaning |
| :---- | :--------- | :------ |
| `converged` | 1 | The dual fermion iterations converged. If not, the results are saved with a warning; do not use them. |
| `ladder_valid` | 1 | The ladder converges: the self-energy is a finite, meaningful sum. |
| `susc_valid` | 1 | The same for the susceptibilities. |
| `max_eigenvalue` | below 1 | At 1 the ladder stops converging. Close to 1, all errors are amplified. |
| `dmft_mismatch` | below 1e-3 | How far the input is from a converged DMFT solution. Statistical noise contributes to it. |

These entries do not tell whether the runs were long enough. Repeat the calculation in another directory with another `SEED` to see the statistical errors, which `opendf` does not calculate.

**If the ladder does not converge**, `opendf_run` stops with exit code 2 (1 for all other errors), and only the status is saved, in `df.partial/df.h5`. Usually the DMFT solution is then unstable towards antiferromagnetism: use a higher temperature or a smaller $U$. Runs that are too short can also be the reason.

## Known limits and accuracy

- One band, paramagnetic phase, local interaction only.
- Only the frequencies given by `NOMEGA4` and `NOMEGA4_BOSE` are included, without a correction for the rest. With `NOMEGA4 = 10`, the spin susceptibility at $(\pi,\pi)$ is 6% too small, the charge susceptibility 6% too large. For precise values, extrapolate in $1/$`NOMEGA4`.
- **The results have been compared with other methods at one point only:** the square lattice at $U/t=2$, $T/t=1/3$ and half filling. There $\Sigma$ agrees with DCA on 50 sites within about 3% at $(\pi,\pi)$. The static spin and charge susceptibilities at $(0,0)$ and $(\pi,\pi)$, extrapolated in `NOMEGA4`, agree within 1% with exact values from determinant quantum Monte Carlo.

## How the programs work together

The three programs and the files they exchange:

| Program | Task | Reads | Writes |
| :------ | :--- | :---- | :----- |
| [`dca`](../dca) | the DMFT loop (DCA with one site); starts `ctaux` in each iteration | `G0_next.h5` of the iteration before | the bath for the next iteration, `G0_next.h5`; $G$, $\mathcal G_0$ and $\Sigma$ in `Greens_0.h5` |
| `ctaux` | solves the impurity problem by Monte Carlo; in step 2, also measures the two-particle Green's function $G_4$ | $\mathcal G_0$ from `dca` | `sim.h5` |
| `opendf` | computes the vertex from $G$ and $G_4$, then the dual fermion results | `vertex/sim.h5`, `vertex/Greens_0.h5` | `df/df.h5` |

DMFT is converged without $G_4$, which makes every Monte Carlo sample several times slower.

**Going on by hand.** Every directory holds the parameter file (`dca.ini` or `opendf.ini`), the command (`command.sh`) and the log. Copy these files to a new directory next to the original, edit them and run `sh command.sh` there. This measures $G_4$ again with another seed, and averages both runs:

```ShellSession
mkdir vertex2
cp vertex/dca.ini vertex/command.sh vertex2/
sed -i 's/^SEED = .*/SEED = 101/' vertex2/dca.ini
(cd vertex2 && sh command.sh)
opendf --lattice=square --kpts=32 --input=vertex/sim.h5,vertex2/sim.h5 --output=df2.h5
```

`opendf_run` takes $G$, $\Sigma$ and $G_4$ from one run, which is best for the susceptibilities. By hand, $G$ and $\Sigma$ can come from a separate run. `opendf` also reads the input of other impurity solvers, for more lattices: triangular, and cubic in three and four dimensions. See the [README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md).

## References

OpenDF was written by Andrey E. Antipov, with contributions by James LeBlanc, Yang Yu and GitHub user kpwh23 ([CQMP/opendf](https://github.com/CQMP/opendf)). Tobias Wolf built it into ALPS and corrected some of the numerics, so its results differ slightly from those of the original program.

When you publish results obtained with `opendf_run`, cite the ALPS release paper on the [Papers](../../../pubs/papers/) page and the papers listed at the beginning of `vertex/dca.log` and `df/opendf.log`.

- A. N. Rubtsov, M. I. Katsnelson and A. I. Lichtenstein, Dual fermion approach to nonlocal correlations in the Hubbard model, [Phys. Rev. B 77, 033101 (2008)](https://doi.org/10.1103/PhysRevB.77.033101).
- H. Hafermann, G. Li, A. N. Rubtsov, M. I. Katsnelson, A. I. Lichtenstein and H. Monien, Efficient perturbation theory for quantum lattice models, [Phys. Rev. Lett. 102, 206401 (2009)](https://doi.org/10.1103/PhysRevLett.102.206401).
- A. E. Antipov, J. P. F. LeBlanc and E. Gull, opendf – an implementation of the dual fermion method for strongly correlated systems, [Physics Procedia 68, 43 (2015)](https://doi.org/10.1016/j.phpro.2015.07.107).
