---
title: Accumulators and ALEA v2
description: "ALPS::accumulators and ALPS::aleav2, the measurement libraries from the ALPS Core Libraries: means, binning errors and autocorrelation times of Monte Carlo data."
weight: 7
---

ALPS has three libraries that collect Monte Carlo measurements and compute their errors. All three are in release 3.1.0 and in the development version.

| Library | Header | Used by |
| :--- | :--- | :--- |
| ALEA, `src/alps/alea` | `<alps/alea.h>` | the programs on the scheduler and parapack frameworks, such as `spinmc`, `loop`, `dirloop_sse` and `worm`; see [Alea](../alea) |
| accumulators, `src/alps/accumulators` | `<alps/accumulators.hpp>` | mcbase and the programs built on it: `hybridization`, `interaction`, `ct-hyb-segment`, `ctaux`, and simulations written in Python with `pyalps` |
| ALEA v2, `src/alps/aleav2` | `<alps/alea.hpp>` | nothing in ALPS yet |

The accumulators and ALEA v2 were copied into ALPS from the [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore). They do not replace ALEA, which is unchanged and remains the default. ALEA v2 shares ALEA's include prefix and namespace but no file name, so a program can use both.

## Accumulators

A program creates an `accumulator_set`, adds one named accumulator per observable, and feeds the measurements into it. A `result_set` made from it gives the mean, the error and the autocorrelation time. The accumulator type sets how the error is computed:

| Accumulator | Error |
| :--- | :--- |
| `MeanAccumulator` | none, only the mean |
| `NoBinningAccumulator` | assumes uncorrelated measurements |
| `LogBinningAccumulator` | binning analysis over bins of size 1, 2, 4, …; also gives the autocorrelation time |
| `FullBinningAccumulator` | as `LogBinningAccumulator`, and keeps the bins, so functions of results such as ⟨m⁴⟩/⟨m²⟩² get their errors by jackknife |

This example measures a correlated time series, x<sub>t</sub> = a x<sub>t−1</sub> + √(1−a²) ξ<sub>t</sub> with Gaussian noise ξ, whose exact values are known: ⟨x⟩ = 0, ⟨x²⟩ = 1, an autocorrelation time τ = a/(1−a) = 4 for a = 0.8, and an error of the mean √((1+a)/((1−a)N)) = 3/√N.

```cpp
#include <alps/accumulators.hpp>
#include <cmath>
#include <iostream>
#include <random>

int main() {
    namespace acc = alps::accumulators;
    acc::accumulator_set measurements;
    measurements << acc::FullBinningAccumulator<double>("x")
                 << acc::FullBinningAccumulator<double>("x^2");

    // a correlated time series: x_t = a x_{t-1} + sqrt(1-a^2) noise, with <x> = 0 and <x^2> = 1
    std::mt19937 rng(42);
    std::normal_distribution<double> noise;
    const double a = 0.8;
    double x = 0.;
    for (int t = 0; t < 1 << 20; ++t) {
        x = a * x + std::sqrt(1 - a * a) * noise(rng);
        measurements["x"] << x;
        measurements["x^2"] << x * x;
    }

    acc::result_set results(measurements);
    std::cout << "<x>   = " << results["x"].mean<double>() << " +/- " << results["x"].error<double>()
              << ", autocorrelation time " << results["x"].autocorrelation<double>() << "\n"
              << "<x^2> = " << results["x^2"].mean<double>() << " +/- " << results["x^2"].error<double>() << "\n";
}
```

```text
<x>   = 0.00242103 +/- 0.00296538, autocorrelation time 4.1177
<x^2> = 0.998406 +/- 0.00294074
```

With N = 2²⁰ the exact error of the mean is 3/1024 = 0.00293, and both means agree with the exact values within one error bar.

The accumulators save to and load from HDF5 through `alps::hdf5::archive`, and in an MPI build `collective_merge` combines them across processes. The library's README lists its known limitations; for example, `LogBinningAccumulator` reports an infinite error below 256 measurements, and `FullBinningAccumulator`s cannot be merged.

## ALEA v2

ALEA v2 has accumulators for the mean (`mean_acc`), the variance (`var_acc`), the covariance (`cov_acc`), the autocorrelation time (`autocorr_acc`) and batch statistics (`batch_acc`), with error propagation and statistical tests of results. The same time series as above:

```cpp
#include <alps/alea.hpp>
#include <cmath>
#include <iostream>
#include <random>

int main() {
    // an accumulator for one component that also measures the autocorrelation time
    alps::alea::autocorr_acc<double> acc(1);

    // the same correlated time series as above
    std::mt19937 rng(42);
    std::normal_distribution<double> noise;
    const double a = 0.8;
    double x = 0.;
    for (int t = 0; t < 1 << 20; ++t) {
        x = a * x + std::sqrt(1 - a * a) * noise(rng);
        acc << x;
    }

    alps::alea::autocorr_result<double> result = acc.finalize();
    std::cout << "<x> = " << result.mean()[0] << " +/- " << result.stderror()[0]
              << ", tau = " << result.tau()[0] << "\n";
}
```

```text
<x> = 0.00242103 +/- 0.00291935, tau = 3.97547
```

ALEA v2 needs [Eigen](https://eigen.tuxfamily.org) 3.3 or newer. ALPS builds it only when CMake finds Eigen; the programs also need Eigen, so every full build of ALPS includes it.

## Building and linking

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS accumulators aleav2)
target_link_libraries(app PRIVATE ALPS::accumulators)   # or ALPS::aleav2
```

`ALPS::alps` includes `ALPS::accumulators`; `ALPS::aleav2` is a separate component. The examples on this page were built this way against the ALPS development version.

## Source

[`src/alps/accumulators`](https://github.com/ALPSim/ALPS/tree/master/src/alps/accumulators) and [`src/alps/aleav2`](https://github.com/ALPSim/ALPS/tree/master/src/alps/aleav2) in the ALPS repository. Their READMEs list the changes made to the ALPSCore code and its known limitations.
