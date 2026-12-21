---
title: ALPS/GF Library
description: "ALPS::gf, the Green's function library from the ALPS Core Libraries: Green's functions on Matsubara, imaginary-time, Legendre and index meshes, with tails, Fourier transforms and HDF5 storage."
weight: 13
---

`ALPS::gf` is the Green's function library of the [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore), copied into ALPS and part of release 3.1.0. A Green's function is a multidimensional array whose every index runs over a *mesh*:

| Mesh | Index |
| :--- | :--- |
| `matsubara_mesh`, `matsubara_positive_mesh` | Matsubara frequencies (2n+1)π/β, or 2nπ/β for bosons |
| `itime_mesh` | imaginary time τ from 0 to β |
| `legendre_mesh`, `chebyshev_mesh` | Legendre or Chebyshev coefficients |
| `real_frequency_mesh`, `numerical_mesh` | real frequencies and other user-given grids |
| `index_mesh`, `momentum_index_mesh`, `real_space_index_mesh` | spin and orbital indices, momenta, sites |

Types such as `itime_gf`, `omega_gf` or `omega_k_sigma_gf` name the common combinations. The library also has high-frequency tails, Fourier transforms between the meshes, piecewise polynomials, HDF5 storage that includes the meshes, and MPI broadcast.

In ALPS, `ct-hyb-segment`, `ctaux` and `dca` store their Green's functions in it; they are not built without it. (`ctaux` was added after release 3.1.0.)

## Example

The Green's function of a single fermionic level at energy ε is G(τ) = −e<sup>−ετ</sup>/(1 + e<sup>−βε</sup>), so G(0) + G(β) = −1. This program fills an `itime_gf` with it, writes it to HDF5 and reads it back:

```cpp
#include <alps/gf/gf.hpp>
#include <alps/hdf5.hpp>
#include <cmath>
#include <iostream>

int main() {
    namespace g = alps::gf;
    const double beta = 10., eps = 0.5;   // inverse temperature, energy of the level
    const int ntau = 101;

    // G(tau) = -exp(-eps tau) / (1 + exp(-beta eps)) of a single fermionic level
    g::itime_gf gtau(g::itime_mesh(beta, ntau));
    for (g::itime_index i(0); i < ntau; ++i) {
        const double tau = gtau.mesh1().points()[i()];
        gtau(i) = -std::exp(-eps * tau) / (1 + std::exp(-beta * eps));
    }

    // write to HDF5 with its mesh, and read back
    {
        alps::hdf5::archive ar("gf_example.h5", "w");
        gtau.save(ar, "/G_tau");
    }
    g::itime_gf loaded;
    {
        alps::hdf5::archive ar("gf_example.h5", "r");
        loaded.load(ar, "/G_tau");
    }
    std::cout << "G(0) = " << loaded(g::itime_index(0))
              << ", G(beta) = " << loaded(g::itime_index(ntau - 1))
              << ", G(0) + G(beta) = " << loaded(g::itime_index(0)) + loaded(g::itime_index(ntau - 1)) << "\n";
}
```

```text
G(0) = -0.993307, G(beta) = -0.00669285, G(0) + G(beta) = -1
```

## Building and linking

GF needs [Eigen](https://eigen.tuxfamily.org) 3.3 or newer. ALPS builds it only when CMake finds Eigen.

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS gf)
target_link_libraries(app PRIVATE ALPS::gf)
target_compile_definitions(app PRIVATE BOOST_DISABLE_ASSERTS)
```

`<alps/gf/mesh.hpp>` prints a warning unless `BOOST_DISABLE_ASSERTS` and `NDEBUG` are defined, or `ALPS_GF_DEBUG` is for debug builds, which turns on extra checks. The example on this page was built this way against the ALPS development version.

## Source

[`src/alps/gf`](https://github.com/ALPSim/ALPS/tree/master/src/alps/gf) in the ALPS repository. Its README lists the changes made to the ALPSCore code.
