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
- you need a [controlled error](#known-limits-and-accuracy).

{{< callout type="info" >}}
The programs are not in ALPS 3.1.0 or in the `pyalps` package. [Build the `master` branch from source](../../../../start/source) with the libraries Eigen, FFTW and NFFT and the CMake option `-DALPS_ENABLE_NFFT=ON`. Parallel runs need `-DALPS_ENABLE_MPI=ON`.
{{< /callout >}}

## Run a calculation

Write a parameter file `params.ini` in an empty directory. Only the first three lines are required:

```ini
lattice = square
U = 2
BETA = 3

MAX_TIME = 20
processes = 4
```

The others make this a first try of about nine minutes on four cores. Start it with

```ShellSession
opendf_run params.ini
```

It prints:

```text
square lattice, U = 2, t = 1, BETA = 3, MU = 0

DMFT: 10 iterations of 20 s on each of 4 processes, in dmft/
  iteration   Im Sigma(iw0)   change of the bath        sweeps
          1        -0.10109                           ~1019760
          2        -0.10418              0.01863      ~1041488
          3        -0.10201              0.00049      ~1029696
        ...
          9        -0.10293              0.00020      ~1073760
         10        -0.10365              0.00015      ~1017136
  Settled: in each of the last two iterations the bath (1/G0 at the ten lowest frequencies)
  changed by less than 0.02 t, and Sigma(iw0) by less than 5 % or 0.005 t.

Four-point measurement: one iteration of 240 s (12 x MAX_TIME) on each of 4 processes from the last bath, in vertex/
  done in 240 s, ~309744 sweeps

OpenDF: runs the ALPS code opendf, in df/
  done in 102 s

  Dual fermion iterations: converged after 11, residual 6.46973e-08
  Ladder: converges, largest leading eigenvalue 0.362321
  Bosonic frequencies in the self-energy: 9 of the 9 non-negative ones of the vertex
  Self-energy at the lowest Matsubara frequency, mu = 0:
    k = (0.500 pi, 0.500 pi): Re 0, Im -0.105853
    k = (1.000 pi, 0.000 pi): Re 0, Im -0.119621
  Largest static susceptibility, with the lattice bubble:
    spin_susc_full 0.452879 at q = (1.000 pi, 1.000 pi)
    charge_susc_full 0.187865 at q = (1.000 pi, 1.000 pi)
    (the susceptibility of n_up - n_dn is 4 times that of spin)
```

Check four things:

- **`Settled`:** the bath and $\Sigma$ changed little in the last two iterations. Near the Mott transition or with very short iterations this can happen by chance, so look at the table too: the last numbers should neither drift nor scatter much.
- **`Dual fermion iterations: converged`.**
- **`Ladder: converges`:** the contributions of repeated scattering add up to a finite result. This must be so, otherwise the numbers have no meaning. The eigenvalue in this line must be below 1.
- There is no line with `Warning`. Only one about the ladder in an early iteration [can be harmless](#can-the-result-be-trusted).

The result is in `df/df.h5`. The tutorial [DMFT-10](../../../../tutorials/dmft/dmft10) goes through a complete example with plots.

## Parameters

`opendf_run --help` lists all parameters. These are the ones you normally change:

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| lattice | required | `square`, `square_nnn` (with $t'$ on both diagonals) or `cubic1d`. |
| U | required | On-site interaction. |
| BETA | required | Inverse temperature. |
| MU | 0 | Chemical potential. 0 is half filling for $t'=0$. |
| t, tprime | 1, none | Nearest-neighbor hopping $t$, and $t'$ for `square_nnn`, with the sign convention of [`dca`](../dca#the-dca-program). |
| kpts | 32 | Number of momenta in each direction, see [below](#frequencies-and-momenta). |
| MAX_IT | 10 | Number of DMFT iterations. |
| MAX_TIME | 300 | Seconds per DMFT iteration. |
| SWEEPS | none | Monte Carlo sweeps of each MPI process per DMFT iteration, see [below](#time-and-sweeps). |
| vertex_factor | 12 | Length of step 2, the measurement for the vertex, in units of one DMFT iteration. |
| NOMEGA4 | 64 | Positive fermionic frequencies of the vertex, see [below](#frequencies-and-momenta). |
| NOMEGA4_BOSE | 8 | Positive bosonic frequencies of the vertex. |
| df_sc_mix | 0.5 | Mixing of the dual fermion iterations at the start: the share of the new Green's function in each iteration, above 0 and at most 1. |
| update_df_mixing | true | `opendf` reduces this mixing by itself if the iterations cycle. `false` keeps it fixed. |
| SEED | 1 | Random seed. |
| processes | 1 | MPI processes: passed to `mpirun -n` for `ctaux`, and for the DF loop of `opendf`. Needs ALPS built with MPI. |

Names shared with the programs `dmft`, `dca` and `ctaux` mean the same, and the prefixed forms `sc.MAX_IT`, `ctaux.SWEEPS`, `ctaux.NOMEGA4`, `ctaux.NOMEGA4_BOSE` and `dca.L` (= `kpts`) are accepted too. `opendf` on its own calls $t'$ `tp`.

With the defaults, a calculation takes almost two hours. Started with `nohup opendf_run params.ini &`, it goes on after you log out.

- **A larger `MAX_IT`** is needed if the numbers in the DMFT table still drift in one direction, **a longer `MAX_TIME`** if they scatter.
- **A larger `vertex_factor`** is needed if the dual fermion results change visibly with the `SEED`. Low temperature needs more frequencies, and then each sweep takes longer. To repeat only steps 2 and 3, rename `vertex` and `df` and start again, for example with `opendf_run params.ini --vertex_factor=30`.
- **A fixed density** instead of `MU`: set `sc.ADJUST_MU = true` and `sc.TARGET_DENSITY`, for example to `0.9`. The loop then needs more iterations. The summary shows the $\mu$ that was found.
- **Other parameters** of `dca`, `ctaux` and `opendf` can be given too, for example `df_sc_iter`, the largest number of dual fermion iterations. `opendf_run` sets `ctaux.FOURPOINT_BINNING = false`, which makes step 2 faster; the error bars of the two-particle Green's function are then not reliable. `opendf` does not use them. Set it to `true` if you need them.
- **Mixing:** set `df_sc_mix` in `params.ini`, or on the command line. At low temperature the dual fermion iterations may cycle or pass through a diverging ladder before they converge. `opendf` then reduces the mixing by itself. If it still takes long, try `df_sc_mix = 0.2`. At high temperature `df_sc_mix = 1` is faster and gives the same result. To repeat only this step, rename `df` and run `opendf_run params.ini --stage=df --df_sc_mix=0.2`.

Any parameter can be replaced on the command line, as in `opendf_run params.ini --U=3`.

### Time and sweeps

Normally you set the time, `MAX_TIME`; more processes then do more sweeps. If `SWEEPS` is given too, an iteration ends at the first limit that is reached. With `SWEEPS` alone, without `MAX_TIME` in the file, the results are reproducible; with a time limit, they differ from run to run within the statistical errors. `vertex_factor` multiplies both limits for step 2; `vertex_time` and `vertex_sweeps` set them directly.

The output shows the sweeps done by all processes together (`~`: an estimate). Their speed depends on `BETA` and `U`. At $U/t=2$ and `BETA = 3`, one core (Ryzen 7 5800X) does about 12,700 sweeps per second in step 1. In step 2 it does 9,000 to 10,000 with `NOMEGA4 = 10` and `NOMEGA4_BOSE = 4`, but only about 340 with the defaults 64 and 8: **there a sweep takes about 35 times as long as in step 1, which is why step 2 needs the longer time set by `vertex_factor`.**

### Frequencies and momenta

| Grid | Default | Covers, at `BETA = 3` | at `BETA = 10` |
| :--- | :------ | :-------------------- | :------------- |
| `NOMEGA4 = 64` | 128 fermionic frequencies, $n=-64\ldots63$ | $\lvert\omega_n\rvert \le 133\,t$ | $40\,t$ |
| `NOMEGA4_BOSE = 8` | 17 bosonic frequencies, $m=-8\ldots8$ | $\lvert\Omega_m\rvert \le 17\,t$ | $5\,t$ |
| `kpts = 32` | $32\times32$ momenta, for DMFT and `opendf` alike | | |

- **Low temperature needs more frequencies**, because the energy that a fixed number of them covers falls with the temperature. `NOMEGA4_BOSE` mainly affects $\mathrm{Re}\,\Sigma$.
- **Cost:** with twice the `NOMEGA4`, step 2 takes about 4 times as long for the same number of sweeps, and `opendf` took 6.5 times as long in a test. Raising `NOMEGA4_BOSE` from 3 to 8 makes step 2 almost twice as long.
- **Raise `kpts`** close to magnetic order and at low temperature: use at least $5\,\beta t$ on the square lattice, $8\,\beta t$ for the chain. Below that, `dca` and `opendf`, which sum over $\mathbf k$ in different ways, can disagree, and `opendf_run` suggests a larger value. `kpts` must be even; a multiple of 4 has $(\pi/2,\pi/2)$ on the mesh. At $U/t=2$, $\beta t=14$ and half filling, $\mathrm{Im}\,\Sigma(i\omega_0)$ at $(\pi/2,\pi/2)$ is $-0.061\,t$ with `kpts = 32` and $-0.052\,t$ with 80. A mesh that is too coarse can even make a metallic self-energy look insulating.
- `N` and `NMATSUBARA`, the DMFT grids, are set from `BETA`, `U` and `t`.

## Stages, restarts and clusters

**One stage at a time.** `--stage=dmft`, `--stage=vertex` and `--stage=df` run only step 1, 2 or 3. The results are in the directory of the same name. `--dry-run` shows what would be done.

**After a stop**, start the same command again. Finished stages and DMFT iterations are kept; the interrupted one starts again, because the solver saves its results only at the end.

**Use a new directory for each set of parameters.** If a directory was computed with other parameters, `opendf_run` stops and names the difference. To repeat only the last steps, rename their directories. This runs `opendf` again with the static fluctuations only:

```ShellSession
mv df df_all
opendf_run params.ini --stage=df --nbosonic=1
```

Likewise, rename `vertex` and `df` to continue the DMFT loop with a larger `MAX_IT`.

### On a cluster

ALPS must be built with MPI. Call `opendf_run` once, without `mpirun` or `srun`; it starts the parallel programs itself:

```ShellSession
opendf_run params.ini --processes="$SLURM_NTASKS" --launcher=srun
```

The Slurm script <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/job.sh" data-filename="job.sh" target="_blank" rel="noopener">`job.sh`</a> runs everything in one job, or one job per stage. It was tested with a stand-in for `srun`, not yet under Slurm. The job must have more time than (`MAX_IT` + `vertex_factor`) × `MAX_TIME`.

**How `opendf` uses the processes.** It divides the pairs of a bosonic frequency and a momentum $\mathbf q$, where momenta related by symmetry count once: 153 for $32\times32$ on the square lattice. So you can use more processes than bosonic frequencies, and a larger `NOMEGA4_BOSE` gives more work that divides well. Start-up and file access are not divided, and every process holds all data. With $64\times64$ momenta, `NOMEGA4 = 32` and `NOMEGA4_BOSE = 4`, `opendf` took 63 s on one core, 17 s on four and 9.2 s on eight (measured with `df_sc_mix = 1`; the default 0.5 needs more iterations at this temperature).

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
| `converged` | 1 | The dual fermion iterations converged. If not, do not use the results, even if they were saved with a warning. |
| `ladder_valid` | 1 | The ladder converges: the self-energy is a finite, meaningful sum. |
| `susc_valid` | 1 | The same for the susceptibilities. |
| `max_eigenvalue` | below 1 | At 1 the ladder stops converging. Close to 1, all errors are amplified. |
| `dmft_mismatch` | below 1e-3 | How far the input is from a converged DMFT solution. Statistical noise and a too small [`kpts`](#frequencies-and-momenta) contribute to it. |

These entries do not tell how accurate the result is, see [below](#known-limits-and-accuracy).

**If the ladder does not converge**, `opendf_run` stops with exit code 2 (1 for all other errors), and only the status is saved, in `df.partial/df.h5`. Usually the DMFT solution is then unstable towards antiferromagnetism: use a higher temperature or a smaller $U$. Runs that are too short can also be the reason.

**A warning that the ladder diverges in an early iteration** is harmless if the final result is valid (`ladder_valid` is 1). Where `opendf` detects this during the iterations, it continues with a ladder series cut off after 100 steps, which usually leads back to a solution with a convergent ladder. A result that still depends on the cut-off series is refused, also if the run stopped before it converged. To save such a run, set `allow_bs_divergence = 1`.

After such a warning, repeat the calculation with another `df_sc_mix`. It should give the same solution: `ladder_valid` checks neither that the solution is unique nor that it is causal. `opendf` warns if $\mathrm{Im}\,G(\mathbf k, i\omega) > 0$ at some $\omega > 0$.

## Known limits and accuracy

- One band, paramagnetic phase, local interaction only.
- Only the frequencies given by `NOMEGA4` and `NOMEGA4_BOSE` are included, without a correction for the rest.

**The accuracy of a dual fermion result cannot be estimated cleanly**, and `opendf` gives no error bars. Vary the parameters and the quality of the DMFT input, each calculation in its own directory, and check that the results do not change:

- **frequencies and momenta:** `NOMEGA4`, `NOMEGA4_BOSE`, `kpts`;
- **DMFT input:** `MAX_TIME`, `MAX_IT`, `vertex_factor`, and `SEED` for the statistical errors.

Stable results do not show how good the dual fermion approximation itself is.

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
