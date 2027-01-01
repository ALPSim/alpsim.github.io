---
title: Dual Fermions (OpenDF)
linkTitle: OpenDF
description: "The opendf program: momentum-dependent self-energies and susceptibilities of the Hubbard model in the ladder dual fermion approximation."
math: true
weight: 30
---

`opendf` adds momentum dependence to a single-site DMFT solution of the Hubbard model. DMFT gives a self-energy $\Sigma(i\omega_n)$ that is the same for all momenta. `opendf` takes this solution and the two-particle vertex of the DMFT impurity, and computes $\Sigma(\mathbf k, i\omega_n)$, $G(\mathbf k, i\omega_n)$ and the static and dynamic spin and charge susceptibilities $\chi(\mathbf q, i\Omega_m)$ on a lattice of, for example, $32\times32$ momenta.

The method is the ladder dual fermion approximation. The difference between the lattice and the DMFT impurity is written in terms of new ("dual") fermions, which interact through the full vertex of the impurity. The ladder diagrams of these fermions describe repeated scattering of particle-hole pairs, which is how spin and charge fluctuations build up and act back on the electrons.

**Use it when**

- you want spatial correlations beyond DMFT, of a longer range than a [DCA](../dca) cluster can hold;
- you need smooth functions of the momentum, where DCA gives one value per patch;
- the spin or charge fluctuations are significant, but DMFT is still a reasonable starting point.

**Do not use it when**

- the system is ordered: `opendf` treats the paramagnetic phase only;
- the fluctuations are so strong that the ladder diverges. `opendf` stops in this case (see [Status and exit codes](#status-and-exit-codes));
- you need a controlled error: dual fermions are an approximation, and only a comparison with other methods, such as DCA on growing clusters, shows how good it is at your parameters.

{{< callout type="info" >}}
`opendf` is not in ALPS 3.1.0. It is built [from source](../../../../start/source) with the ALPS applications when CMake finds Eigen and FFTW, and is not part of the `pyalps` package. The solver `ctaux`, which supplies the vertex, needs the CMake option `ALPS_ENABLE_NFFT=ON` and the NFFT library. Parallel runs need `ALPS_ENABLE_MPI=ON`.
{{< /callout >}}

## The shortest way to a result

Three steps lead from nothing to $\Sigma(\mathbf k, i\omega_n)$:

1. **Converge DMFT** with [`dca`](../dca) on one site and the solver `ctaux`, without the two-particle Green's function $G_4$, which is expensive. Keep a copy of the converged bath.
2. **Measure $G_4$** in one more iteration, which starts from this bath (`dca.G0_OMEGA_INPUT`, `sc.MAX_IT = 1`), in a directory of its own. These lines in the parameter file switch it on:

   ```ini
   ctaux.FOURPOINT_MEAS_TYPE = MEAS_SPIN_CHANNEL_VERTEX
   ctaux.FOURPOINT_CHANNELS = PH
   ctaux.NOMEGA4 = 10
   ctaux.NOMEGA4_BOSE = 4
   ```

3. **Run `opendf`** on the result of this iteration:

   ```ShellSession
   opendf --lattice=square --kpts=32 --nbosonic=5 --input=vertex/sim.h5 --output=df.h5
   ```

It ends with a summary: whether the iterations and the ladder converged, the self-energy at two momenta and the largest static susceptibilities. All results are in the group `/df` of `df.h5`. The tutorial [DMFT-10](../../../../tutorials/dmft/dmft10) has the complete files and commands, for a run of a few minutes.

To try the program without any Monte Carlo run, use the exact solution of the isolated Hubbard atom as input:

```ShellSession
opendf_atomic --U=4 --beta=1 --nbosonic=3 --output=atomic.h5
opendf --lattice=square --nbosonic=3 --input=atomic.h5 --inp_section=atomic --output=df_atomic.h5
```

The warning about the DMFT lattice Green's function is expected here: an isolated atom is not a DMFT solution of the lattice. For another lattice, give `opendf_atomic` its dimension and hopping: `--dim=1` for `cubic1d`, and `--t` as in `opendf`. The default, `--dim=2`, is for `square`. If they do not match, the susceptibilities can even be negative.

## Input

### From `dca` and `ctaux`

`opendf` reads the files of a `dca` run with one site. Nothing has to be converted. Two files are needed, and a third one is optional:

| Option | File | Written by |
| :----- | :--- | :--------- |
| `input` | `sim.h5` | `ctaux`, in the iteration that measured $G_4$ |
| `ctaux_greens` | `Greens_<n>.h5` of the same iteration. You only have to give it if it is not the last one in the directory of `sim.h5` | `dca` |
| `ctaux_one_particle` (optional) | `Greens_<n>.h5` of a longer run without $G_4$ | `dca` |

`sim.h5` is overwritten in every iteration, so it belongs to the last one. The files supply:

| Quantity | From one run | With `ctaux_one_particle` |
| :------- | :-------- | :------------------------ |
| $G$ and $\Sigma$ of the impurity | `input` | `ctaux_one_particle` |
| bath $G_0$, and from it $\Delta$ and $\mu$ | `ctaux_greens` | `ctaux_one_particle` |
| $G_4$, and the $G$ used to turn it into the vertex | `input` | `input` |

#### One or two runs

Measuring $G_4$ makes every sample of `ctaux` 1.7 to 5.5 times slower. Therefore converge DMFT without it.

**First choice: one run.** Do one iteration with $G_4$ from the converged bath, and take everything from it. The errors of $G$ and $G_4$ then come from the same samples, and largely cancel in the susceptibilities.

**Second option: two runs.** Take $G$, $G_0$ and $\Sigma$ from a separate run without $G_4$, with `ctaux_one_particle`. For $G$ and $\Sigma$ of the impurity, and for the dual fermion self-energy above the lowest frequency, this is as good or better. Both runs must start from the same bath, or from baths that differ little (`ctaux_bath_tolerance`), and need different seeds.

Both options converge to the same values. Measured error of two runs, relative to one run of the same total time, at half filling and $T/t = 1/3$:

| | $U/t=2$, `NOMEGA4 = 10` | $U/t=6$, `NOMEGA4 = 32` |
| :-- | :-- | :-- |
| Spin susceptibility at $(\pi,\pi)$, vertex part | 2.4 times larger | 5 to 6 times larger |
| $\mathrm{Im}\,\Sigma(\mathbf k, i\omega_0)$ of `opendf` | 1.4 times smaller, hardly significant | 1.2 to 1.8 times larger |

#### Smaller errors in less time

- **Average several runs** with $G_4$ from the same bath. Give them as a list, and use a different `SEED` for each run:

  ```ShellSession
  opendf --lattice=square --kpts=32 --nbosonic=5 --input=a/sim.h5,b/sim.h5 --output=df.h5
  ```

- **Measure only the particle-hole channel** (`ctaux.FOURPOINT_CHANNELS = PH`), which is all `opendf` needs.
- **Switch off the binning analysis of $G_4$** with `ctaux.FOURPOINT_BINNING = false`. In a test with `NOMEGA4 = 64` on 7 cores, this gave 2.2 times as many samples in the same time. The values of $G_4$ do not depend on this setting, and `opendf` reads only the values, so it is safe for `opendf`. It is not safe if you use the error bars of $G_4$ itself: they ignore the correlation between samples, and can be too small without a warning. Compare with a short run with binning first.

### Which parameters have to match

| In the `dca` parameter file | In `opendf` |
| :-------------------------- | :---------- |
| `dca.SITES = 1`, for example `dca.LATTICE = Betts2D-1A` | – (larger clusters are refused) |
| `t` | read from the file |
| `tprime = 0` | `lattice=square` |
| `tprime` not 0 | `lattice=square_nnn`; `tp` is read from the file |
| a one-site cluster in one or three dimensions | `lattice=cubic1d` or `cubic3d` (`ctaux` measures $G_4$ in one and two dimensions only) |
| `ctaux.NOMEGA4` | the fermionic frequencies: $n = -$`NOMEGA4` $\ldots$ `NOMEGA4`$-1$ |
| `ctaux.NOMEGA4_BOSE` | `nbosonic` up to `NOMEGA4_BOSE`$+1$ |
| `NMATSUBARA` at least `NOMEGA4` + `NOMEGA4_BOSE` | – |
| `BETA`, `U`, `MU` | read from the files; leave out `mu` |

Use `dca.L` also for `kpts`. Choose an even number, so that $(\pi,\pi)$ is on the mesh, and a multiple of 4 for $(\pi/2,\pi/2)$. A mesh that is too coarse shows up as a large `dmft_mismatch`. At low temperature, check that a finer one gives the same result.

`opendf` checks that the files and the lattice belong together and stops if they do not. It cannot see whether DMFT was converged or whether the runs were long enough.

### From another solver

`opendf` can also read one group (`inp_section`, default `dmft`) of an HDF5 file:

| Dataset | Content |
| :------ | :------ |
| `gw0`, `gw1` | impurity Green's function $g(i\omega)$ for spin up and down; they must be equal |
| `delta0`, `delta1` | hybridization function $\Delta(i\omega)$ |
| `F00`, `F01` | full impurity vertex $F(\Omega, \nu, \nu')$ with amputated legs, for $\uparrow\uparrow\uparrow\uparrow$ and $\uparrow\uparrow\downarrow\downarrow$ |

Each is stored as `<name>/data`, with the real and imaginary part in a last dimension of size 2 and the attribute `__complex__`, and `<name>/grids/<i>/values`, the Matsubara frequencies. The fermionic frequencies must be symmetric, $n=-N\ldots N-1$. To lowest order $F_{\uparrow\downarrow} = -U$, and the legs carry $(\nu, \nu+\Omega, \nu'+\Omega, \nu')$. The file that `opendf_atomic` writes is an example to compare with. The file does not contain the chemical potential: **give `--mu` if it is not 0**, or the saved self-energies are shifted by a constant.

## Options

Options are given as `--name=value` (not `--name value`), or as `name = value` in a parameter file (`opendf params.ini`). `opendf --help` lists all of them. An option that does not exist is an error.

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| lattice | required | `square` (= `cubic2d`), `square_nnn` ($t'$ on both diagonals), `triangular` ($t'$ on one diagonal), `cubic1d`, `cubic3d`, `cubic4d`. |
| t | that of the `ctaux` run, or 1 | Nearest-neighbor hopping. |
| tp | that of the `ctaux` run, or required | Hopping $t'$ of `square_nnn` and `triangular`. `tp` equal to `t` gives the isotropic triangular lattice. |
| mu | that of the `ctaux` run, or 0 | Chemical potential of the DMFT calculation. Needed only for input [from another solver](#from-another-solver). |
| kpts | 16 | Number of momenta in each direction. |
| nbosonic | 1 | Number of bosonic frequencies in the self-energy: $\lvert m\rvert <$ `nbosonic`. **Set it to `NOMEGA4_BOSE` + 1.** The default keeps only $\Omega = 0$, and `opendf` warns if the vertex has more. |
| input, inp_section | `output.h5`, `dmft` | See [Input](#input). |
| input_format | recognized | `ctaux` or `opendf`. |
| ctaux_greens, ctaux_one_particle | the last one next to `sim.h5`, none | See [Input](#input). |
| ctaux_bath_tolerance | 0.01 | Largest accepted difference of the baths of the two runs, with `ctaux_one_particle`. |
| output | `output.h5` | Output file. Its group `/df` is replaced. |
| df_sc_cutoff | 1e-7 | The iterations stop when the residual of the dual Green's function is below this. |
| df_sc_iter | 1000 | Largest number of iterations. With 0, the results are those of DMFT: its self-energy, and the susceptibilities with the DMFT vertex. This run is reported as not converged. |
| df_sc_mix | 1 | Mixing between iterations. Use 0.5 or less if they do not converge. |
| resume | false | Continue from `/df` of the output file. |
| save_susc | true | Save the susceptibilities. |
| allow_bs_divergence | false | Save the results even if the ladder diverges. |

## Output

The group `/df` of the output file contains:

| **Path** | **Content** |
| :------- | :---------- |
| `status/` | Did it work? See below. |
| `sigma_lat`, `glat` | $\Sigma(\mathbf k, i\omega_n)$ and $G(\mathbf k, i\omega_n)$ of the lattice |
| `sigma_w0` | $\Sigma(\mathbf k, i\omega_0)$ |
| `sigma_dmft` | the self-energy of the DMFT impurity |
| `sigma_local`, `gloc` | averages of $\Sigma$ and $G$ over the momenta |
| `spin_susc_full_W<Ω>_k`, `charge_susc_full_W<Ω>_k` | **susceptibilities** as a function of $\mathbf q$; the static ones are `spin_susc_full_W0.000000_k` and `charge_susc_full_W0.000000_k` |
| `spin_susc_W<Ω>_k`, `charge_susc_W<Ω>_k` | only their vertex parts; also with `_r`, as a function of the distance |
| `spin_eigenvalue_W<Ω>_k`, `charge_eigenvalue_W<Ω>_k` | leading eigenvalue of the ladder at each $\mathbf q$; 1 is an instability |
| `delta_update` | hybridization function for a further DMFT step |
| `gd`, `gd0`, `sigma_d` | dual Green's functions and self-energy |
| `parameters/`, `input_sources/` | all options, and the files that were read |

Each function has `data`, with the real and imaginary part in the last dimension, and `grids/<i>/values`, the frequencies or momenta of dimension `i`. Momenta run from 0 to $2\pi$. This reads $\Sigma$ at the lowest positive frequency at $\mathbf k=(\pi,0)$:

```python
import h5py

with h5py.File("df.h5", "r") as f:
    d = f["df/sigma_lat/data"][()]      # (frequency, kx, ky, 2)
sigma = d[..., 0] + 1j * d[..., 1]
n0 = sigma.shape[0] // 2                # the first positive frequency
pi = sigma.shape[1] // 2                # the index of k = pi
print(sigma[n0, pi, 0])
```

### Status and exit codes

| Exit code | Meaning |
| :-------- | :------ |
| 0 | The results were saved. **Also if the iterations did not converge**: see `converged`. |
| 1 | Wrong options or input files. The message says which. Nothing was calculated. |
| 2 | The ladder diverges, or could not be checked. Only `/df/status` was saved. |

Check these entries of `/df/status` before you use a result:

| Entry | Good value | Meaning |
| :---- | :--------- | :------ |
| `converged` | 1 | The dual fermion iterations reached `df_sc_cutoff`. |
| `ladder_valid` | 1 | The ladder converges for all frequencies in the self-energy. |
| `susc_valid` | 1 | The same for all bosonic frequencies of the vertex, which the susceptibilities use. |
| `max_eigenvalue` | below 1 | Largest eigenvalue of the ladder. Close to 1, the system is near an instability and all errors are amplified. |
| `dmft_mismatch` | below 1e-3 | How far the input is from a converged DMFT solution on this lattice. Statistical noise contributes to it. |
| `nbosonic` | as requested | The number of bosonic frequencies that was used. |

## Normalization of the susceptibilities

With $m = n_\uparrow - n_\downarrow = 2S_z$ and $n = n_\uparrow + n_\downarrow$, at zero frequency:

| Stored | Is | To get |
| :----- | :- | :----- |
| `spin_susc_full` | $\int_0^\beta d\tau\, \langle S_z(\tau) S_z\rangle = \frac14 \int_0^\beta d\tau\, \langle m(\tau) m\rangle$ | multiply by 4 for $m = n_\uparrow - n_\downarrow$ |
| `charge_susc_full` | $\frac12 \int_0^\beta d\tau\, \langle \delta n(\tau)\, \delta n\rangle$ | multiply by 2 for $n = n_\uparrow + n_\downarrow$ |

They are the sum of two parts:

- **The bubble**, $-\frac{T}{2N}\sum_{\mathbf k, n} G(\mathbf k, i\omega_n)\, G(\mathbf k + \mathbf q, i\omega_n + i\Omega)$ for spin, summed over all Matsubara frequencies. It needs no extrapolation.
- **The vertex part**, summed over the frequencies of the vertex only. Its error falls as about $1/$`NOMEGA4`. At $U/t=2$, $T/t=1/3$, half filling and $\mathbf q = (\pi,\pi)$, `NOMEGA4 = 10` gives a spin susceptibility that is 6% too small, and a charge susceptibility that is 6% too large. For precise values, use several `NOMEGA4` and extrapolate.

`spin_susc` and `charge_susc`, without `full`, are the vertex parts alone, in the same units. They can be negative.

## Known limits

- One band, paramagnetic phase, local interaction $U$ only.
- The frequency sums have no correction for the frequencies left out. Repeat the calculation with a larger `NOMEGA4` and `NOMEGA4_BOSE`.
- Statistical errors of the Monte Carlo input are not propagated. Repeat the $G_4$ run with other seeds to see their effect.
- The results were compared with DCA on clusters of up to 50 sites and with the original OpenDF program at one point: the square lattice at $U/t=2$, $T/t=1/3$ and half filling. There $\Sigma$ agrees with the largest cluster within about 3% at $(\pi,\pi)$. Other fillings, temperatures and $t'$ have not been compared.
- The susceptibilities were compared with exact results at the same point only, from determinant quantum Monte Carlo. The dual fermion values are extrapolated in `NOMEGA4`:

  | Static susceptibility | Exact | Dual fermions |
  | :-- | :-- | :-- |
  | spin ($m$), $\mathbf q=(\pi,\pi)$ | 1.846(3) | 1.832 to 1.842 |
  | spin ($m$), $\mathbf q=(0,0)$ | 0.5796(9) | 0.578 to 0.579 |
  | charge ($n$), $\mathbf q=(\pi,\pi)$ | 0.3697(3) | 0.3720 to 0.3725 |
  | charge ($n$), $\mathbf q=(0,0)$ | 0.2548(2) | 0.2566 to 0.2569 |

## Running on a cluster

The calculation has three stages with very different needs, so give each one its own job:

| Stage | Program | Resources | Reads | Passes on |
| :---- | :------ | :-------- | :---- | :-------- |
| 1. Converge DMFT | `dca` with `ctaux`, no $G_4$ | MPI | – | the bath, `bath.h5` |
| 2. Measure $G_4$ | one `dca` iteration each, with $G_4$ | MPI, several independent jobs | `bath.h5` | `four_point_<i>/sim.h5` and `four_point_<i>/Greens_0.h5` |
| 3. Dual fermions | `opendf` | one core, or MPI | the files of stage 2 | `df.h5` |
| optional: one-particle run | one `dca` iteration, no $G_4$ | MPI | `bath.h5` | `one_particle/Greens_0.h5`, for `ctaux_one_particle` |

Job scripts for Slurm are in `tutorials/dmft-10-opendf/cluster` of ALPS, and are shown in [DMFT-10](../../../../tutorials/dmft/dmft10#on-a-cluster).

### Parallel runs

- **`ctaux`** runs on many MPI ranks. Each rank is an independent simulation, so the error falls as one over the square root of the number of ranks. Only the thermalization is repeated on each rank.
- **`dca`** itself runs on one core. Start it once, without `mpirun` or `srun`; it starts the solver with the command in `solver.SOLVER`, for example `srun ctaux` or `mpirun -np 16 ctaux`.
- **`opendf`** runs on one core or with MPI, with identical results: `mpirun -n 8 opendf params.ini`. ALPS must be built with `ALPS_ENABLE_MPI=ON`. The output then has the line `Running on 8 MPI processes`. Without MPI in ALPS, `mpirun` starts independent copies that all write the same file.

Use MPI for `opendf` when the serial run takes more than about ten seconds, and at most one process per physical core. Every process holds all data. Wall time in seconds on 8 cores (AMD Ryzen 7 5800X), with `nbosonic = 5`:

| Momenta, `NOMEGA4` | Serial | 2 processes | 4 | 8 | Memory per process |
| :-- | --: | --: | --: | --: | --: |
| $32\times32$, 10 | 0.84 | 0.79 | 0.63 | 0.55 | 36 MB |
| $128\times128$, 10 | 11 | 6.2 | 3.6 | 2.4 | 87 MB |
| $64\times64$, 32 | 63 | 32 | 17 | 9.2 | 71 MB |

For many parameter sets, serial runs side by side use the cores better.

Set `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`, or the linear algebra library may start many threads on each rank.

### After a stopped job

- **Stage 1** continues from the last complete iteration, if every iteration writes its bath to a new file.
- **Stage 2:** `ctaux` writes its results only at the end, so a run that is killed is lost. Set `MAX_TIME` (in seconds) well below the time limit of the job, and prefer several shorter $G_4$ runs with different seeds to one long run.
- **Stage 3:** `opendf` also writes only at the end. If it finished without convergence (`converged` is 0), run it again with `--resume=1` and the same output file, and it continues from there.

{{< callout type="warning" >}}
**Check that the bath file exists before each job of stage 2.** If `dca` does not find `dca.G0_OMEGA_INPUT`, it does not stop. It prints a warning, starts from the noninteracting bath, and writes that bath to the missing path, where the next job finds it.
{{< /callout >}}

## Troubleshooting

Messages from `dca` and `ctaux` are in the file to which you sent the output of `dca`. The solver usually says what is wrong a few lines **above** the last line.

### `dca` and `ctaux`

| Message | Meaning and what to do |
| :------ | :--------------------- |
| `cluster library: ... could not be opened.` | `dca.LATTICE_LIBRARY` is not the path of `cluster.xml`. It is in `share/alps/dca` of the installation. |
| `the graph: Betts2D-1A unit cell volume is not :4` | `dca.SITES` does not fit to `dca.LATTICE`. For `opendf` use `Betts2D-1A` and 1. |
| `ctaux: not found`, then `System error code 32512` | `ctaux` is not on the `PATH`, or was not built. It needs `-DALPS_ENABLE_NFFT=ON`. |
| `System error code 256 encountered when executing command` | The solver stopped. The reason is a few lines above, after `ctaux: error`. |
| `Key 'solver.INFILE_H5GF': Attempt to read uninitialized value` | `ctaux` needs `solver.INFILE_H5GF` and `solver.OUTFILE_H5GF` in the parameter file, for example `alps_solver_in.h5gf` and `alps_solver_out.h5gf`. |
| `the two-particle measurement needs NMATSUBARA >= NOMEGA4 + NOMEGA4_BOSE` | Increase `NMATSUBARA`. |
| `WARNING: Input file could not be found, computing initial solution.` | `dca` did not find `dca.G0_OMEGA_INPUT` and started from the noninteracting bath. This is right for the first iteration of a new calculation only. Otherwise, correct the path and **delete the file that `dca` has just written there**. |
| `The G0 in ... was computed for another BETA, NMATSUBARA, cluster or FLAVORS.` | The bath file belongs to another calculation. Use a new directory. `dca` does not notice a different `U` or `MU`. |
| no message, but a setting has no effect | `dca` and `ctaux` ignore parameters they do not know. Compare the spelling with `dca --help` and `ctaux --help`. |
| `Authorization required, but no authorization protocol specified` | Harmless. The MPI library looks for a display. `export HWLOC_COMPONENTS=-gl` removes it. |

### Input of `opendf`

| Message | Meaning and what to do |
| :------ | :--------------------- |
| `Error: No file ...` | Wrong path in `input`, `ctaux_greens` or `ctaux_one_particle`. |
| `no observable G4_... in sim.h5: was ctaux run with ctaux.FOURPOINT_MEAS_TYPE = ...?` | This run did not measure $G_4$. Add the four lines of [the shortest way](#the-shortest-way-to-a-result) to its parameter file and run it again. |
| `No Greens_<iteration>.h5 of dca next to sim.h5` | The file was moved, or `sc.WRITE_ITERATIONS` is off. Name it with `ctaux_greens`. |
| `... are not from the same run and iteration: G differs` | `sim.h5` belongs to the last iteration. Use the `Greens_<n>.h5` with the highest `n` from the same directory. If a run was started twice in one directory, old files may be left: use a new directory for each run. |
| `t of the ctaux run and of the requested lattice differ` | Leave out `--t`, or give the value of the DMFT run. |
| `tprime of the ctaux run and the next-nearest-neighbor hopping ... differ` | The DMFT run had `tprime` not 0: use `--lattice=square_nnn`. |
| `tprime of the ctaux run and tp of the requested lattice differ` | Leave out `--tp`, or give the value of the DMFT run. |
| `the second moment of the dispersion ... differ` | The DMFT run was for another lattice or dimension, or the bath is not from a lattice yet, as in the first iteration from `dca.INITIAL_G0 = ISOLATED`. |
| `1/G0 of the one-particle and of the two-particle run differ by up to ...` | The two runs had different baths. Start both from the same bath file. Increase `ctaux_bath_tolerance` only if you have checked that the result does not change. |
| `mu = ... is not the chemical potential of the ctaux run, ...` | Leave out `--mu`. |
| `ctaux_greens needs input_format=ctaux, but the input is read in the opendf layout` | The options `ctaux_...` are only for a `sim.h5` of `ctaux`. Leave them out, or correct `input`. |
| `inp_section is for the opendf layout, but the input is from ctaux` | Leave out `--inp_section`. |
| `ctaux_bath_tolerance needs ctaux_one_particle` | There is only one bath. Leave out `--ctaux_bath_tolerance`. |
| `sim.h5: no average Sign. Is the run complete?` | The `ctaux` run was stopped, or is still running. |
| `... have the same SEED or the same results: they are not independent` | Runs to be averaged need different values of `SEED`. |
| `nbosonic = 9 needs the vertex at the bosonic frequencies m = -8 ... 8, but it is given for m = -4 ... 4` | Use at most `NOMEGA4_BOSE` + 1. |
| `lattice=triangular needs the hopping tp` | Add `--tp=...`. |
| `No group /dmft in ...` | The message says what is missing: give the `sim.h5` of a `ctaux` run, or the name of the group with `inp_section`. |
| `The following arguments are supplied, but never referenced` | A misspelled option. |
| `Write --lattice=square, with = between the name and the value` | Options need the form `--name=value`, without spaces. |
| `... must be a finite number`, `... must be at least ...`, `... must not be negative`, `... must be positive` | Correct the value of this option. |
| `Cannot write output=...` | The message ends with the reason: the directory does not exist, you have no permission, the output is a directory, or the file exists and is not HDF5, or another run is still writing it. An existing HDF5 file is accepted: only its group `/df` is replaced. |
| `section must have a name` (from `opendf_atomic`) | Leave out `--section`, or give a name. |

### Results of `opendf`

| Message | Meaning and what to do |
| :------ | :--------------------- |
| `Warning: the local part of the DMFT lattice Green's function differs from the impurity Green's function by up to ...` | The input is not a converged DMFT solution of this lattice, or is noisy. Do more DMFT iterations, check that the run started from the right bath, and that `kpts` is not smaller than `dca.L`. Close to the limit of 0.001, a longer run may be enough. If the input is far from a DMFT solution, the susceptibilities can even be negative. |
| `Warning: the vertex has 5 non-negative bosonic frequencies, but by default only W = 0 enters the self-energy.` | Add `--nbosonic=5`. |
| `Warning: the dual fermion iterations did NOT converge` | The results were saved, but do not use them. Continue with `--resume=1`, a larger `--df_sc_iter` or a smaller `--df_sc_mix`, such as 0.5. |
| `The iterations cycle. Reducing the DF mixing to ...` | `opendf` helps itself. Only the final status counts. |
| `Warning: in DF iteration ... the ladder series diverges or was not summed at ...` | Appears once. The iterations go on, and a later one may return below the instability. If not, the result is refused at the end. Close to an instability this can take many iterations: limit them with `--df_sc_iter`. |
| `Error: the ladder series diverges or was not summed` (exit code 2) | The system is at or beyond an instability of the DMFT solution, usually antiferromagnetism. Use a higher temperature or a smaller $U$. First make sure that the input is converged and not too noisy. `allow_bs_divergence=1` saves the numbers for inspection; they are not a solution. |
| `Error: the self-energy is valid, but the susceptibilities ... are not` (exit code 2) | `--save_susc=0` saves the self-energy. |
| a negative `charge_susc` | This is only the vertex part. Use `charge_susc_full`. |

## Authors, license and references

OpenDF was written by Andrey E. Antipov, with contributions by James LeBlanc, Yang Yu and GitHub user kpwh23 ([CQMP/opendf](https://github.com/CQMP/opendf)). Tobias Wolf rewrote it with the libraries Eigen and FFTW, built it into ALPS, added the reader for the output of `dca` and `ctaux`, and corrected some of the numerics. The contribution to ALPS is MIT-licensed. Its results differ slightly from those of the original program; the [README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md) lists the changes.

When you publish results obtained with `opendf`, cite the ALPS release paper on the [Papers](../../../pubs/papers/) page, the papers listed for `opendf` on the [Implementation and Algorithm Papers](../../../pubs/refs/#opendf) page, and the papers of the impurity solver. `opendf --citations` prints them, and `opendf --bibtex` gives them in BibTeX format.

- A. N. Rubtsov, M. I. Katsnelson and A. I. Lichtenstein, Dual fermion approach to nonlocal correlations in the Hubbard model, [Phys. Rev. B 77, 033101 (2008)](https://doi.org/10.1103/PhysRevB.77.033101).
- H. Hafermann, G. Li, A. N. Rubtsov, M. I. Katsnelson, A. I. Lichtenstein and H. Monien, Efficient perturbation theory for quantum lattice models, [Phys. Rev. Lett. 102, 206401 (2009)](https://doi.org/10.1103/PhysRevLett.102.206401).
- A. E. Antipov, J. P. F. LeBlanc and E. Gull, opendf – an implementation of the dual fermion method for strongly correlated systems, [Physics Procedia 68, 43 (2015)](https://doi.org/10.1016/j.phpro.2015.07.107).
