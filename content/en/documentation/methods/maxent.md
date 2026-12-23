---
title: Maximum Entropy Analytic Continuation
linkTitle: MaxEnt
description: "The maxent program: real-frequency spectra from imaginary-time or Matsubara data by the maximum entropy method."
math: true
weight: 6
---

Quantum Monte Carlo and DMFT calculations give Green's functions in imaginary time, $G(\tau)$, or at Matsubara frequencies, $G(i\omega_n)$. What experiments measure is the spectral function $A(\omega)$ on the real axis. The two are related by

$$G(\tau) = -\int d\omega \, \frac{e^{-\tau\omega}}{1 + e^{-\beta\omega}} \, A(\omega), \qquad G(i\omega_n) = \int d\omega \, \frac{A(\omega)}{i\omega_n - \omega}.$$

Inverting these relations is ill-posed: the kernel has only a few singular values above the noise of the data, so many spectra fit the data within their error bars. The maximum entropy method (MaxEnt) picks the most probable one. For a given $\alpha$ it minimizes

$$Q[A] = \tfrac12 \chi^2[A] - \alpha S[A], \qquad S[A] = \int d\omega \left[ A(\omega) - D(\omega) - A(\omega) \ln \frac{A(\omega)}{D(\omega)} \right],$$

where $\chi^2$ measures the misfit to the data in units of their error bars and the entropy $S$ measures the deviation from a default model $D(\omega)$, the spectrum expected in the absence of data. $A$ stays positive, and where the data say nothing it relaxes to $D$. A large $\alpha$ keeps $A$ close to $D$; a small $\alpha$ fits the data, and their noise, more closely.

## The `maxent` program

`maxent` follows Bryan's algorithm: it works in the space spanned by the singular vectors of the kernel, minimizes $Q$ for each $\alpha$ on a logarithmic grid, and computes the posterior probability $P(\alpha \mid G)$ of each $\alpha$. From these it reports three spectra:

| Spectrum | Choice of $\alpha$ |
| :-- | :-- |
| `average` | Average over $\alpha$, weighted by $P(\alpha \mid G)$ (Bryan's method). Usually the one to use. |
| `maximum` | The $\alpha$ of maximum $P(\alpha \mid G)$ ("classic" MaxEnt). |
| `chi` | The $\alpha$ at which $\chi^2$ is closest to the number of data points ("historic" MaxEnt). |

It handles fermionic and bosonic functions in imaginary time, at Matsubara frequencies, or as Legendre coefficients, with independent error bars or a full covariance matrix. `maxent` is included in the `pyalps` package from pip, as a program and as the Python function `pyalps.maxent.AnalyticContinuation`. The implementation is that of Levy, LeBlanc and Gull (CQMP/Maxent), adapted to ALPS.

## An example

This script makes test data from a known spectrum, two Gaussian peaks at $\omega = \pm 2$, adds noise of $10^{-4}$, and continues it:

```python
import numpy as np
import pyalps.maxent

# A test spectrum: two Gaussian peaks at omega = -2 and 2, each of weight 1/2
beta, ndat, sigma = 10.0, 101, 1e-4
omega = np.linspace(-8, 8, 4001)
A = (np.exp(-(omega + 2)**2 / 0.32) + np.exp(-(omega - 2)**2 / 0.32)) / (2 * np.sqrt(0.32 * np.pi))

# G(tau) on a uniform grid of NDAT points from 0 to beta, with Gaussian noise
tau = np.linspace(0, beta, ndat)
K = -np.exp(-np.outer(tau, omega)) / (1 + np.exp(-beta * omega))
G = K @ A * (omega[1] - omega[0])
G += sigma * np.random.default_rng(1).standard_normal(ndat)

# Rows: index, value, error
np.savetxt("G_tau.dat", np.column_stack([np.arange(ndat), G, np.full(ndat, sigma)]),
           fmt=["%d", "%.12e", "%.12e"])

pyalps.maxent.AnalyticContinuation({
    "BETA": beta,
    "NDAT": ndat,
    "DATA": "G_tau.dat",
    "OMEGA_MAX": 6.0,
    "NFREQ": 400,
    "TEXT_OUTPUT": True,
    "BASENAME": "twopeaks",
})
```

The defaults do the rest: imaginary-time data (`DATASPACE = time`), a fermionic kernel, a flat default model, and a linear grid of `NFREQ` frequencies from `-OMEGA_MAX` to `OMEGA_MAX`. `maxent` prints the singular values of the kernel and, for each $\alpha$, the value of $Q$ and the norm of $A$. The result is in `twopeaks.out.h5`, and with `TEXT_OUTPUT` also in text files. To find the peaks of the average spectrum:

```python
import numpy as np

omega, A, default = np.loadtxt("twopeaks.avspec.dat", unpack=True)
for side in (omega < 0, omega > 0):
    i = np.argmax(np.where(side, A, 0))
    print(f"peak at omega = {omega[i]:.2f}, A = {A[i]:.3f}")
print(f"weight: {np.sum(A) * (omega[1] - omega[0]):.4f}")
```

```text
peak at omega = -1.97, A = 0.514
peak at omega = 1.97, A = 0.506
weight: 1.0001
```

The exact peaks are at $\pm 2$ with height $0.499$. With larger error bars the peaks come out broader and lower: MaxEnt does not resolve structure that the data do not support.

### From the command line

The `maxent` program reads its parameters from the group `/parameters` of an HDF5 file. With `h5py`:

```python
import h5py
import numpy as np

parms = {"BETA": 10.0, "NDAT": 101, "DATA": "G_tau.dat",
         "OMEGA_MAX": 6.0, "NFREQ": 400, "TEXT_OUTPUT": 1, "BASENAME": "twopeaks"}
with h5py.File("twopeaks.in.h5", "w") as f:
    for name, value in parms.items():
        # Integers as 32-bit, as ALPS stores them
        f["/parameters/" + name] = np.int32(value) if isinstance(value, int) else value
```

```ShellSession
maxent twopeaks.in.h5
```

This gives the same result as the Python function. Set `BASENAME`: the output goes to `BASENAME.out.h5`. `maxent --citations` prints the papers to cite.

## Input data

`NDAT` data points are read in one of three ways:

- **Text file** (`DATA = file`): one row per point, `index value error`, with the index an integer from 0 to `NDAT - 1`. Rows may come in any order. A covariance matrix, if any, goes in a separate file given by `COVARIANCE_MATRIX`, with rows `i j value`.
- **HDF5 file** (`DATA = file`, `DATA_IN_HDF5 = true`): the values in the dataset `/Data` and the errors in `/Error`. With `COVARIANCE_MATRIX` given (any value), the covariance matrix is read instead from `/Covariance`, as `NDAT`×`NDAT` values in row-major order.
- **Parameters** (no `DATA`): `X_0`, `X_1`, ... and `SIGMA_0`, `SIGMA_1`, .... ALPS 3.1.0 lists `X_i` and `SIGMA_i` for $i \ge 1$ as parameters that are "never referenced", although it uses them.

`DATASPACE`, `KERNEL` and `PARTICLE_HOLE_SYMMETRY` say what the data are:

| `DATASPACE` | `KERNEL` | Data point `i` |
| :-- | :-- | :-- |
| `time` | `fermionic` | $G(\tau_i)$, with $G(\tau) = -\int d\omega\, e^{-\tau\omega} A(\omega) / (1 + e^{-\beta\omega})$, so $G(0) + G(\beta) = -1$. |
| `time` | `bosonic` | $\chi(\tau_i) = \int d\omega\, \frac{\omega}{2} \frac{e^{-\tau\omega} + e^{-(\beta-\tau)\omega}}{1 - e^{-\beta\omega}} A(\omega)$, with $A(\omega) = \mathrm{Im}\,\chi(\omega)/(\pi\omega)$. |
| `time` | `tzero` | $G(\tau_i)$ at zero temperature, kernel $-e^{-\tau\omega}$; use with `OMEGA_MIN = 0`. |
| `frequency` | `fermionic` | With `PARTICLE_HOLE_SYMMETRY = true`: $\mathrm{Im}\, G(i\omega_i)$, $\omega_i = (2i+1)\pi/\beta$. Otherwise rows $2n$ and $2n+1$ are $\mathrm{Re}$ and $\mathrm{Im}\, G(i\omega_n)$, and `NDAT` is twice the number of frequencies. |
| `frequency` | `bosonic` | The same for $-\chi(i\Omega_n)$, $\Omega_n = 2n\pi/\beta$, except that with `PARTICLE_HOLE_SYMMETRY = true` the data are the real parts; note the sign. The frequency grid must not contain $\omega = 0$: use an even `NFREQ` with the linear grid. |
| `frequency` | `anomalous` | The same for an anomalous (off-diagonal Nambu) Green's function, except that with `PARTICLE_HOLE_SYMMETRY = true` the data are the real parts. |
| `legendre` | `fermionic` | Legendre coefficient $G_l = \sqrt{2l+1} \int_0^\beta d\tau\, P_l(2\tau/\beta - 1)\, G(\tau)$, $l = i$. |

In imaginary time the points are uniform, $\tau_i = i\beta/(N_\text{dat} - 1)$, unless they are given as parameters `TAU_0`, `TAU_1`, .... For the bosonic and anomalous kernels `maxent` also writes $\pi\omega A(\omega)$, which for a bosonic function is $\mathrm{Im}\,\chi(\omega)$.

The data are divided by `NORM`, and the spectrum integrates to `NORM`. For a Green's function the norm is 1; for a self-energy, subtract its constant part $\Sigma_\infty$, set `SELF = true` and set `NORM` to the high-frequency coefficient, $\Sigma(i\omega_n) - \Sigma_\infty \approx \Sigma_1 / i\omega_n$; `maxent` then also writes $\mathrm{Im}\,\Sigma(\omega)$.

## Parameters

### Data

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| BETA | | Inverse temperature. `T` may be given instead. |
| NDAT | | Number of data points (at least 4). |
| DATA | | Data file. Without it, the data are read from `X_i` and `SIGMA_i`. |
| DATA_IN_HDF5 | false | The data file is HDF5. |
| COVARIANCE_MATRIX | | Covariance matrix file, or, for HDF5 data, any value to read `/Covariance`. |
| CM_EIGENVALUE_CUTOFF | 1e-10 | Directions of the covariance matrix with smaller eigenvalues are dropped. |
| DATASPACE | time | `time`, `frequency` or `legendre`. |
| KERNEL | fermionic | `fermionic`, `bosonic`, `anomalous` (frequency only) or `tzero` (time only). |
| PARTICLE_HOLE_SYMMETRY | false | Frequency data are one part only: the imaginary parts for `fermionic`, the real parts for `bosonic` and `anomalous`. |
| NORM | 1 | Normalization of the spectrum. |
| SELF | false | The data are a self-energy. |
| ENFORCE_NORMALIZATION, SIGMA_NORMALIZATION | false | Replace the last data point by the normalization, with the given error. |

### Real-frequency grid and default model

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| OMEGA_MAX | 10 | Upper end of the frequency range. |
| OMEGA_MIN | -OMEGA_MAX | Lower end of the frequency range. |
| NFREQ | 1000 | Number of real frequencies. |
| FREQUENCY_GRID | linear | `linear`, `lorentzian` or `half lorentzian` (dense near 0, with `CUT`, default 0.01), `quadratic` (with `SPREAD`, default 4) or `log` (with `LOG_MIN`, default $10^{-4}$). |
| DEFAULT_MODEL | flat | See the table below. |

| `DEFAULT_MODEL` | $D(\omega)$ | Parameters |
| :-- | :-- | :-- |
| `flat` | constant | |
| `gaussian` | Gaussian centered at 0 | `SIGMA` |
| `shifted gaussian` | Gaussian centered at `SHIFT` | `SIGMA`, `SHIFT` |
| `double gaussian` | Gaussians at $\pm$`SHIFT` | `SIGMA`, `SHIFT` |
| `two gaussians` | Gaussians of weights `NORM1` and 1 − `NORM1` | `SIGMA1`, `SIGMA2`, `SHIFT1`, `SHIFT2`, `NORM1` |
| `lorentzian`, `shifted lorentzian`, `double lorentzian` | As for the Gaussians | `GAMMA`, `SHIFT` |
| `two lorentzians` | Two Lorentzians of equal weight | `GAMMA1`, `GAMMA2`, `SHIFT1`, `SHIFT2` |
| `linear rise exp decay`, `quadratic rise exp decay` | $\omega e^{-\lambda\omega}$, $\omega^2 e^{-\lambda\omega}$, for $\omega \ge 0$ | `LAMBDA` |
| a file name | Tabulated: rows `omega value`, interpolated linearly | |

`maxent` normalizes the default model on the frequency range, so a tabulated model need not be normalized.

### Fit and output

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| ALPHA_MIN, ALPHA_MAX | 0.01, 20 | Range of $\alpha$. |
| N_ALPHA | 60 | Number of $\alpha$ values, on a logarithmic grid. |
| MAX_IT | 1000 | Maximum number of iterations of the minimization for each $\alpha$. |
| BASENAME | | Output name; the results go to `BASENAME.out.h5`. The Python function uses `results` if it is not given. |
| TEXT_OUTPUT | false | Also write text files. |
| BACKCONTINUE | false | Transform the spectra back to the input space, to compare with the data. Not with a covariance matrix. |
| GENERATE_ERR, SEED | false, 42 | Bootstrap estimate of the error of the spectrum, written to `BASENAME.booterr.dat`. |
| VERBOSE | false | Print more about each step. |

## Output

`BASENAME.out.h5` contains

| **Path** | **Content** |
| :------- | :---------- |
| `/spectrum/omega` | The real frequencies. |
| `/spectrum/average`, `/spectrum/maximum`, `/spectrum/chi` | The three spectra $A(\omega)$. |
| `/spectrum/variance` | The variance of $A(\omega)$ over $\alpha$. |
| `/alpha/values`, `/alpha/probability` | The $\alpha$ grid and $P(\alpha \mid G)$. |
| `/spectrum/bosonic/...`, `/spectrum/anomalous/...` | $\pi\omega A(\omega)$ for the bosonic and anomalous kernels. |

With `TEXT_OUTPUT = true`, `BASENAME.avspec.dat`, `.maxspec.dat` and `.chispec.dat` contain $\omega$, $A(\omega)$ and $D(\omega)$; `.prob.dat` and `.chi2.dat` contain $P(\alpha \mid G)$ and $\chi^2$ against $\alpha$; `.spex.dat` the spectrum for every $\alpha$; and `.fits.dat` the fit next to the data, both divided by the error bars. With `SELF = true`, `maxent` writes `.avspec_self.dat`, `.maxspec_self.dat` and `.chispec_self.dat` with $\mathrm{Im}\,\Sigma(\omega) = -\pi A(\omega)$, also without `TEXT_OUTPUT`.

The spectra are densities at the centers of the frequency bins. `maxent` always writes the bin widths to `deltaOmega.dat` in the working directory, with rows `index width weight`, where the weight is the default model times the width, normalized to sum to 1; to integrate a spectrum on a non-linear grid, sum $A$ times these widths.

## Getting reliable spectra

- **Error bars matter.** $\chi^2$ is measured in units of the error bars, so too small error bars produce spurious peaks, and too large ones wash out real features. Monte Carlo data at different $\tau$ are correlated; pass the covariance matrix from binned or jackknife data rather than the diagonal errors alone.
- **Check $P(\alpha \mid G)$.** Its maximum should lie well inside the range from `ALPHA_MIN` to `ALPHA_MAX`. If it is at an edge, widen the range.
- **Vary the default model.** Features that do not change between a flat and a Gaussian default model are supported by the data; features that do are not.
- **Cover the spectrum.** `OMEGA_MAX` must be well beyond the bandwidth; spectral weight outside the range is forced into it.

## References

When you publish results obtained with `maxent`, cite the ALPS release paper on the [Papers](../../pubs/papers/) page and the papers listed for `maxent` on the [Implementation and Algorithm Papers](../../pubs/refs/#maxent) page.

- R. K. Bryan, Maximum entropy analysis of oversampled data problems, Eur. Biophys. J. 18, 165 (1990).
- M. Jarrell and J. E. Gubernatis, Bayesian inference and the analytic continuation of imaginary-time quantum Monte Carlo data, Phys. Rep. 269, 133 (1996).
- R. Levy, J. P. F. LeBlanc and E. Gull, Implementation of the maximum entropy method for analytic continuation, Comput. Phys. Commun. 215, 149 (2017).
