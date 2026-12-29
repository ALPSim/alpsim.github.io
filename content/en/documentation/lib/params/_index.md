---
title: ALPS/Params Library
description: "ALPS::params, the parameter class from the ALPS Core Libraries: typed, documented program parameters read from parameter files, INI files, the command line, XML, HDF5 and Python."
weight: 9
---

`ALPS::params` holds the parameter class of the [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore), `alps::params` in `<alps/params.hpp>`. It was copied into ALPS from ALPSCore and is part of release 3.1.0. The programs built on mcbase read their parameters through it: the impurity solvers `hybridization`, `interaction`, `ct-hyb-segment` and `ctaux`, as well as `dca`, `maxent` and the simulations written in Python with `pyalps`.

The older programs, such as `spinmc`, `loop`, `dirloop_sse`, `fulldiag` and `dmrg`, use `alps::Parameters` from `src/alps/legacy_parameters` instead (see [General](../general/intro)). The lattice and model libraries read `alps::Parameters` too. `dmft` reads `alps::Parameters` and converts them to `alps::params` only to report the parameters it does not use.

## Defining and reading parameters

A program defines each parameter it reads, with its type, a description and, where one applies, a default. It then checks that every parameter without a default was given:

```cpp
#include <alps/params.hpp>
#include <alps/ngs/make_parameters_from_file.hpp>
#include <cstdlib>
#include <iostream>

int main() {
    // read an ALPS parameter file
    alps::params parameters = alps::make_parameters_from_file("param.txt");
    // define every parameter the program reads: type, default (optional), description
    parameters.define<int>("L", "number of sites")
              .define<double>("J", 1.0, "coupling")
              .define<double>("T", "temperature");
    if (parameters.has_missing(std::cerr))
        return EXIT_FAILURE;
    parameters.has_unused(std::cerr);   // warn about parameters nobody defined
    std::cout << "L = " << parameters["L"].as<int>()
              << ", J = " << parameters["J"].as<double>()
              << ", T = " << parameters["T"].as<double>() << "\n";
}
```

With this parameter file, `param.txt`:

```text
LATTICE="chain lattice"
L=16
J=2
T=J/4
```

the program prints:

```text
The following arguments are supplied, but never referenced:
LATTICE = chain lattice
L = 16, J = 2, T = 0.5
```

The parameter file is read as the older programs read it, so `T=J/4` is evaluated to 0.5. `LATTICE` is supplied but never defined, so `has_unused` lists it; the solvers print the same warning. Reading a parameter that was never defined throws an exception.

A Monte Carlo simulation on mcbase puts its definitions in a static `define_parameters()` that calls its base class's. `alps::mcbase::define_parameters()` defines `SEED` (default 42), and the MPI adapter adds `Tmin` and `Tmax`, the bounds in seconds between checks of the completed fraction.

## Where values come from

| Source | Read with |
| :--- | :--- |
| INI file, command line | `alps::params(filename)`, `alps::params(argc, argv)` |
| ALPS parameter file (`L=10; T=2.25;`) | `alps::make_parameters_from_file(path)`, in `<alps/ngs/make_parameters_from_file.hpp>`; at most one `{ }` block |
| XML job file (`<PARAMETERS>`) | `alps::make_parameters_from_xml(path)`, in `<alps/ngs/make_parameters_from_xml.hpp>` |
| `alps::Parameters` | `alps::make_parameters_from_deprecated(parameters)`, in `<alps/ngs/make_parameters_from_deprecated.hpp>` |
| HDF5 group | `archive["/parameters"] >> parameters` |
| Python dict | `pyalps.ngs.params(dict)` and the solver bindings |

`alps::make_deprecated_parameters(parameters)` converts the other way, to the `alps::Parameters` the lattice and model libraries read. The four converters are ALPS's own additions in `src/alps/params/adapters` and are compiled into `ALPS::alps`.

## Building and linking

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS params)
target_link_libraries(app PRIVATE ALPS::params)
```

A program that uses the converters above links `ALPS::alps` instead, which includes `ALPS::params`. The example on this page was built this way against the ALPS development version.

## Source

[`src/alps/params`](https://github.com/ALPSim/ALPS/tree/master/src/alps/params) in the ALPS repository. Its README describes how values are converted between the sources, the Python interface, and the changes made to the ALPSCore code.
