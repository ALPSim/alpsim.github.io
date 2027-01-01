---
title: Overview
description: "The ALPS code map: how the source tree is organised, from the Python package and the simulation programs to the frameworks, the core libraries and the external packages."
weight: 1
toc: true
---

The ALPS source tree ([ALPSim/ALPS](https://github.com/ALPSim/ALPS)) is built in five layers. Each layer uses the one below it:

1. **How you call ALPS**: the Python package `pyalps`, the command-line tools and the tutorials.
2. **Simulation programs**: one executable per method, such as `loop`, `dirloop_sse`, `fulldiag`, `dmrg` or `dmft`.
3. **Frameworks**: the machinery a program is built on. It reads the parameters, runs the tasks, saves checkpoints and collects the measurements.
4. **Core libraries**: lattices, models, statistics, parameters, HDF5 and XML input and output, and numerics, shared by all programs.
5. **External packages**: Boost, HDF5, BLAS and LAPACK, Eigen, and optional ones such as MPI.

The map shows the current development version (the `master` branch). Release 3.1.0 has the same structure; the differences are noted where they matter.

{{< code-map >}}

## Reading the map

- The colour of a program shows which framework drives it. Most of the older programs use the **scheduler**; `loop` and `simplemc` use **parapack**; the continuous-time impurity solvers use ALPSCore's **mcbase**. `dmft`, `dca`, `maxent` and `checksign` have their own main loop.
- Programs with a dashed border are still in the source tree but are not built: `src/apps/qmc/sse` and `sse2` (the old SSE codes; `dirloop_sse` is built from `sse4`) and `diag/fulldiagfqhe`.
- `dmft` runs the self-consistency loop and starts an impurity solver (`hirschfye`, `hybridization`, `interaction` or `ct-hyb-segment`) as a separate program at each iteration. The CT-INT solver built into `dmft` is the older scheduler version (`qmc/interaction_expansion`); the standalone `interaction` program uses `interaction_expansion2` on mcbase. `dca` does the same for clusters, usually with `ctaux`.
- `ctaux` was added after release 3.1.0.
- The lattices and models are data, not code: the lattice and model libraries read `lattices.xml` and `models.xml` (in `src/alps/resources`), or your own files given with `LATTICE_LIBRARY` and `MODEL_LIBRARY`. This is why one parameter set works for every program that supports the model.

## Libraries {#libraries}

The core libraries live in `src/alps/`. Each directory builds its own CMake target or contributes to the aggregate `ALPS::alps`; `src/alps/README.md` in the repository lists them in full.

| Directory | Contents | CMake target | On this site |
| :--- | :--- | :--- | :--- |
| `utilities/`, `containers/` | general helpers, type traits, signal handling, fixed-size containers | `ALPS::utilities`, `ALPS::containers` | [General](../general) |
| `random/` | random number generators and their factories | `ALPS::alps` | [Random](../random) |
| `xml/` | XML parsing and output | `ALPS::xml` | [Parser](../parser) |
| `alea/` | Monte Carlo measurements, binning and error analysis, for the scheduler and parapack programs | `ALPS::alps` | [Alea](../alea) |
| `accumulators/`, `aleav2/` | the same from ALPSCore, for mcbase and its programs; ALEA v2 is not used in ALPS yet | `ALPS::accumulators`, `ALPS::aleav2` | [Accumulators and ALEA v2](../accumulators) |
| `graph/`, `lattice/` | graphs and lattices | `ALPS::headers`, `ALPS::alps` | [`alps/graph` headers](https://github.com/ALPSim/ALPS/tree/master/src/alps/graph/include/alps/graph) |
| `model/`, `expression/` | quantum lattice models and the expressions they are written in | `ALPS::headers`, `ALPS::alps` | [Model](../model) |
| `hdf5/` | HDF5 archives for C++ types | `ALPS::hdf5` | [HDF5](../hdf5) |
| `params/`, `legacy_parameters/` | parameters from text, XML, HDF5 and Python | `ALPS::params`, `ALPS::alps` | [Params](../params), [General](../general/intro) |
| `osiris/` | serialization of checkpoints | `ALPS::osiris` | |
| `numerics/`, `numeric_io/`, `ietl/` | matrices and vectors, their HDF5 input and output, iterative eigensolvers | `ALPS::numerics`, `ALPS::numeric_io`, `ALPS::headers` | |
| `gf/` | Green's functions on frequency, time and index meshes | `ALPS::gf` | [GF](../gf) |
| `scheduler/`, `parapack/`, `mc/` | the frameworks | `ALPS::alps`, `ALPS::mc` | |
| `input/`, `solvers/` | parameter parsers of individual programs, shared solver declarations | `ALPS::alps`, `ALPS::solver_headers` | |
| `cli/`, `fortran/`, `plotting/` | command-line parsing, the bridge to Fortran code, plot output | `ALPS::cli`, `ALPS::fortran`, `ALPS::headers` | |
| `resources/` | `lattices.xml`, `models.xml` and the XML stylesheets | installed data | [Lattices](../../intro/latticehowtos), [Models](../../intro/modeldef) |

`ALPS::alps` links the separate runtime libraries (utilities, HDF5, params, XML, command line, accumulators, mcbase, Osiris), so a program that links `ALPS::alps` gets all of them. `maxent` is the exception: it links only the foundation libraries it needs.

## Programs

The programs live in `src/apps/`. Each is described on its page under [Methods](../../methods).

| Directory | Programs | Framework |
| :--- | :--- | :--- |
| `mc/spins`, `mc/simple` | [`spinmc`](../../methods/spinmc), `simplemc` | scheduler, parapack |
| `qmc/looper` | `loop` | parapack |
| `qmc/sse4` | [`dirloop_sse`](../../methods/qmc/sse) | scheduler |
| `qmc/worms` | [`worm`](../../methods/qmc/worm) | scheduler |
| `qmc/qwl` | [`qwl`](../../methods/qmc/qwl) | scheduler |
| `diag/fulldiag`, `diag/sparsediag` | [`fulldiag`](../../methods/ed/fulldiag), [`sparsediag`](../../methods/ed/sparsediag) | scheduler |
| `dmrg` | [`dmrg`](../../methods/dmrg/dmrg) | scheduler |
| `dmft/qmc` | [`dmft`](../../methods/dmft/dmft), `hirschfye`, `hybridization`, `interaction`, `ct-hyb-segment` | own loop; scheduler; mcbase |
| `dmft/ctaux`, `dmft/dca` | `ctaux`, [`dca`](../../methods/dmft/dca) | mcbase; own loop |
| `dmft/opendf` | [`opendf_run`, `opendf`](../../methods/dmft/opendf), `opendf_atomic` | none |
| `maxent` | `maxent` | own loop |

Several programs have a matching `*_evaluate` program that recomputes results from the output files: `spinmc_evaluate`, `worm_evaluate`, `qwl_evaluate` and `fulldiag_evaluate`.

## Tools

The command-line tools live in `src/tools/`:

| Directory | Tools |
| :--- | :--- |
| `parameters/` | `parameter2xml`, `parameter2hdf5`, `p2h5`: convert parameter files to XML jobs or HDF5 |
| `xml/` | `alps-xml`: plotting, conversion and extraction of XML output |
| `archive/` | `archive`, `txt2archive`, `xml2archive`: collect results in an archive |
| `lattice/` | `lattice2xml`, `printgraph`: write out a lattice or the graph a parameter set produces |
| `scheduler/`, `parapack/` | `convert2xml`, `compactrun`, `snap2vtk`, `pevaluate`, `poutput`: work with the output of the two frameworks |
| `fcidump/` | `alps2fcidump`: export a model in FCIDUMP format |
| `diagnostics/` | `pconfig`: print the ALPS and Boost versions and where and when ALPS was built |

## What `pip install pyalps` contains

The Python package is a complete build of layers 1 to 4:

| Folder in the package | Layer | Contents |
| :--- | :--- | :--- |
| `bin/` | 2, and some of 1 | the simulation programs and `*_evaluate` programs, and some tools (`parameter2xml`, `printgraph`, `convert2xml`, `snap2vtk`, `alps2fcidump`) |
| `lib/` | 3 and 4 | the C++ libraries (`libalps`, `libalps_hdf5`, `libalps_params`, …) |
| `xml/` | 4 | `lattices.xml`, `models.xml` and the stylesheets |
| `_ext/` | 1 | the compiled Python extensions (HDF5, ALEA, mcbase, the CT-QMC solvers, MaxEnt) |

`import pyalps` sets the environment variable `ALPS_XML_PATH` to the `xml/` folder, so the programs it starts find the lattice and model files. To run the programs from a terminal instead, set `ALPS_XML_PATH` yourself, and add `bin/` to `PATH`; `dmft` also needs `ALPS_BIN_PATH` set to `bin/` to find its impurity solver.
