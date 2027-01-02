---
title: DMFT-10 Dual Fermions
math: true
toc: true
---

## Spatial correlations beyond DMFT with OpenDF

The half-filled Hubbard model on the square lattice has strong antiferromagnetic fluctuations at low temperature, with the wave vector $\mathbf Q = (\pi,\pi)$. They scatter the electrons, and how strongly depends on the momentum: on the Fermi surface, the self-energy at the antinode $(\pi,0)$ becomes larger than at the node $(\pi/2,\pi/2)$. Single-site DMFT cannot show this: its self-energy is the same for all momenta.

In this tutorial we add these fluctuations to a DMFT solution with dual fermions ([Rubtsov *et al.* (2008)](https://doi.org/10.1103/PhysRevB.77.033101), [Hafermann *et al.* (2009)](https://doi.org/10.1103/PhysRevLett.102.206401)). The results are the self-energy $\Sigma(\mathbf k, i\omega_0)$ and the static spin susceptibility $\chi(\mathbf q)$. The whole calculation takes about four minutes on one core.

{{< callout type="info" >}}
The programs are not in ALPS 3.1.0. [Build the `master` branch from source](../../../start/source) with the additional CMake option `-DALPS_ENABLE_NFFT=ON` and the libraries FFTW and NFFT (`libfftw3-dev` and `libnfft3-dev` on Ubuntu). The tutorial files are installed with `cmake --install <build directory> --component tutorials`. The analysis needs Python with `numpy`, `h5py` and `matplotlib`.
{{< /callout >}}

### Model

We study the Hubbard model on the square lattice,

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

with the dispersion $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y)$, at $U/t=2$ and $T/t=1/3$. With the interaction in this form, $\mu=0$ is half filling. [Schäfer *et al.* (2021)](https://doi.org/10.1103/PhysRevX.11.011058) compared many methods, including dual fermions, at this $U$.

DMFT replaces the lattice by one interacting site in a bath with the hybridization function $\Delta(i\omega_n)$. Dual fermions start from this solution and treat what it leaves out, the difference $\varepsilon_{\mathbf k} - \Delta(i\omega_n)$, as a perturbation. The interaction in this expansion is the **vertex**: the effective interaction of two electrons on the DMFT impurity, which is computed from its two-particle Green's function. We use the ladder approximation: it includes the repeated scattering of two particles, which is how spin and charge fluctuations build up, and leaves out more complicated processes.

### What `opendf_run` does

`opendf_run` is a script that comes with ALPS. It runs the ALPS programs for you, from one parameter file, in three steps:

1. The program `dca` with the solver `ctaux` converges DMFT (directory `dmft/`).
2. The same programs run one longer iteration, which measures the two-particle Green's function (`vertex/`).
3. `opendf_run` then runs the ALPS `opendf` code on that result (`df/`).

The script contains no physics of its own. It passes files and parameters from one program to the next, and keeps them in the three directories.

### The parameter file

The file <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/params.ini" data-filename="params.ini" target="_blank" rel="noopener">`params.ini`</a> describes the whole calculation:

```ini
lattice = square
U = 2
t = 1
BETA = 3
MU = 0                   # half filling
kpts = 32

MAX_IT = 6               # DMFT iterations
MAX_TIME = 18            # seconds per DMFT iteration
vertex_factor = 8        # the four-point run is 8 times as long: 144 seconds
NOMEGA4 = 10             # fermionic frequencies of the vertex
NOMEGA4_BOSE = 4         # bosonic frequencies of the vertex
SEED = 21

# MPI processes: passed to mpirun -n for ctaux, and for the DF loop of opendf; needs ALPS built with MPI
processes = 1
```

`NOMEGA4` and `NOMEGA4_BOSE` say at how many frequencies step 2 measures: here 20 fermionic ($n=-10\ldots9$) and 9 bosonic ones ($m=-4\ldots4$). The cost of a Monte Carlo sweep in this step grows quickly with `NOMEGA4`: we use 10 instead of the default 64 to keep the run short.

`MAX_TIME` fixes the time, not the number of sweeps, so your numbers will differ slightly from those below. With `SWEEPS` instead of `MAX_TIME`, the results are reproducible ([details](../../../documentation/methods/dmft/opendf#time-and-sweeps)).

### Running the simulation

Start in an empty directory:

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dmft10 && cd dmft10
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/* .
opendf_run params.ini
```

With `--processes=4` at the end of the last line, the programs run on four cores.

Step 1 converges DMFT:

```text
square lattice, U = 2, t = 1, BETA = 3, MU = 0

DMFT: 6 iterations of 18 s, in dmft/
  iteration   Im Sigma(iw0)   change of the bath        sweeps
          1        -0.10065                             236800
          2        -0.10466              0.01924        237384
          3        -0.10627              0.00084        233192
          4        -0.10499              0.00063        236796
          5        -0.10503              0.00040        231208
          6        -0.10407              0.00025        239192
  Settled: in each of the last two iterations the bath (1/G0 at the ten lowest frequencies)
  changed by less than 0.02 t, and Sigma(iw0) by less than 5 % or 0.005 t.
```

The column `change of the bath` must fall until only statistical noise is left. Here this takes two or three iterations, but more at lower temperature or larger $U$. `Settled` can also appear by chance, so always look at the table too. Step 2 measures the two-particle Green's function, and step 3 runs `opendf`:

```text
Four-point measurement: one iteration of 144 s (8 x MAX_TIME) from the last bath, in vertex/
  done in 144 s, 1452376 sweeps

OpenDF: runs the ALPS code opendf, in df/
  done in 1 s

  Dual fermion iterations: converged after 14, residual 5.57588e-08
  Ladder: converges, largest leading eigenvalue 0.364616
  Bosonic frequencies in the self-energy: 5 of the 5 non-negative ones of the vertex
  Self-energy at the lowest Matsubara frequency, mu = 0:
    k = (0.500 pi, 0.500 pi): Re 0, Im -0.107879
    k = (1.000 pi, 0.000 pi): Re 0, Im -0.121824
  Largest static susceptibility, with the lattice bubble:
    spin_susc_full 0.432304 at q = (1.000 pi, 1.000 pi)
    charge_susc_full 0.197075 at q = (1.000 pi, 1.000 pi)
    (the susceptibility of n_up - n_dn is 4 times that of spin)
```

Check that the dual fermion iterations converged and that there is no warning. `Ladder: converges` means that the contributions of repeated scattering add up to a finite result. This must be so, otherwise the numbers have no meaning. The eigenvalue in this line tells how close the system is to magnetic order: it must be below 1. The result is in `df/df.h5`.

If you stop the run, start the same command again and it continues. On a cluster, use the job script <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/job.sh" data-filename="job.sh" target="_blank" rel="noopener">`job.sh`</a> ([details](../../../documentation/methods/dmft/opendf#on-a-cluster)).

### Output data and plots

The script <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a> checks the status of the result, prints the values at a few momenta and writes the figure `opendf.png`:

```bash
python3 analyze.py
```

```text
Status of opendf, df/df.h5
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.365  dmft_mismatch = 3.49e-05

Self-energy at the lowest Matsubara frequency, and static spin susceptibility
                                      df/df.h5
  k or q         Re Sigma  Im Sigma   chi_spin
  (0,0)            -0.0333   -0.0913     0.5448
  (pi,0)            0.0000   -0.1218     0.5085
  (pi,pi)           0.0333   -0.0913     1.7292
  (pi/2,pi/2)       0.0000   -0.1079     0.6982
  DMFT              0.0000   -0.1044           
```

`chi_spin` is the susceptibility of $n_\uparrow - n_\downarrow$, four times the saved one of $S_z$.

![Real and imaginary part of the self-energy at the lowest Matsubara frequency, and static spin susceptibility, along (0,0), (pi,0), (pi,pi), (0,0)](/figs/dmft10_dual_fermions.png)

The dotted lines are DMFT, the curves dual fermions.

- **Self-energy.** DMFT gives one value for all momenta. With dual fermions, $\lvert\mathrm{Im}\,\Sigma\rvert$ is 13% larger at the antinode $(\pi,0)$ than at the node $(\pi/2,\pi/2)$. Away from the Fermi surface it is smaller than in DMFT. The real part has the same sign as $\varepsilon_{\mathbf k}$, so it makes the band wider.
- **Spin susceptibility.** The sharp maximum at $\mathbf Q=(\pi,\pi)$ shows the antiferromagnetic fluctuations.

### Summary and outlook

Dual fermions turn a DMFT solution into a self-energy that depends on the momentum. To go on, use a new directory for each calculation, and compare results with `python3 analyze.py A/df/df.h5 B/df/df.h5`.

1. Lower the temperature to $T/t=0.25$ with `--BETA=4`. How do the eigenvalue in the line `Ladder` and the difference between $(\pi,0)$ and $(\pi/2,\pi/2)$ change?
2. Repeat the calculation with three other values of `--SEED`. How large are the statistical errors of $\Sigma(\pi,0)$ and $\chi(\pi,\pi)$, which `opendf` does not calculate?
3. Use `--NOMEGA4` of 6, 8 and 10, and plot $\chi(\pi,\pi)$ against $1/$`NOMEGA4`. How much does it still change, and what do you get by extrapolating to $1/$`NOMEGA4`$\,=0$?
4. Keep only the static fluctuations: rename `df` and run `opendf_run params.ini --stage=df --nbosonic=1`. Which changes more, the real or the imaginary part of $\Sigma$?
5. Add a next-nearest-neighbor hopping with `--lattice=square_nnn --tprime=-0.25`. Where is $\lvert\mathrm{Im}\,\Sigma\rvert$ largest now? `MU = 0` is no longer half filling.

The [reference page](../../../documentation/methods/dmft/opendf) describes the parameters, the output and the limits.
