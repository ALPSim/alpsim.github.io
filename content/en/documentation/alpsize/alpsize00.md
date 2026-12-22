
---
title: Integration-00 Usercode Integration
math: true
toc: true
weight: 1
---

## Why Integrate an Existing Program with ALPS?

If you already have a working simulation code, even a single C or C++ file, you do not need to rewrite it to benefit from ALPS. Build it with CMake, link it against the ALPS library, and adopt the pieces you want one at a time: the **Parameters** file format, the **Alea** measurement and error-analysis library, the **Lattice** library, and the **Parapack** scheduler.

The scheduler gives you:

- Parameter parallelization with no extra code: one parameter file lists many parameter sets (e.g. several temperatures), and the scheduler runs and manages all of them.
- The same binary on a laptop, a cluster, or a supercomputer.
- Checkpointing and restart.
- Result aggregation with automatic statistical error estimation.
- Multi-level parallelization of code that is already parallel.
- Ready-made adapters for advanced methods such as replica exchange.

This tutorial starts from a plain C program and adds one ALPS feature per step, so you can see what changes each time and why.

## The Example: The Wolff Algorithm for the 2D Ising Model

The running example is the 2D Ising model on an $L \times L$ square lattice with periodic boundary conditions, simulated with the Wolff single-cluster Monte Carlo algorithm.

Instead of flipping one spin at a time (as in the Metropolis algorithm), the Wolff algorithm grows a *cluster* of aligned spins from a random seed site, adding each aligned neighbor with probability

$$
p = 1 - e^{-2/T}
$$

(in units where $J = k_B = 1$), and then flips the whole cluster at once. This greatly reduces *critical slowing down* near the phase transition; see the [Classical Monte Carlo tutorial](../../../start/mc). The program measures the magnetization and its second and fourth moments, and from them the Binder ratio $\langle m^2\rangle^2/\langle m^4\rangle$, a standard tool for locating phase transitions.

The physics never changes during the tutorial, so every difference between one step and the next comes from the ALPS integration.

## Before You Start

{{< callout type="info" >}}
This tutorial needs the ALPS C++ SDK, which you get by [building ALPS from source](../../../start/source/); the pip package does not include it. You should be comfortable compiling C/C++ code from the command line.
{{< /callout >}}

The source files for every step are in the [ALPS repository](https://github.com/ALPSim/ALPS), in the directories `tutorials/alpsize-00-make` through `tutorials/alpsize-09-scheduler`. Each directory builds independently; `cd` into it before running the step's commands. Most of them ship `.op` files with the expected output, so you can compare.

## Tutorial: Ten Steps from Plain C to a Fully Integrated ALPS Program

Work through the steps in order. Each one starts from the previous step's code and changes only what the next concept needs.

### Step 0 — Compiling with a Plain Makefile

Directory: `tutorials/alpsize-00-make`

This step builds `hello.C` with a hand-written Makefile. It does not use ALPS yet; it only confirms that your compiler works. The Makefile rule is:

```make
hello: hello.C
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $(LDFLAGS) -o $@ $< $(LDLIBS)
```

```bash
make
./hello
```

```text
hello, world
```

### Step 1 — Packaging with CMake

Directory: `tutorials/alpsize-01-cmake`

This step builds the same `hello.C`, now through a `CMakeLists.txt` that finds ALPS and links against it. [Integration-01: Packaging with CMake](../alpsize01) explains that file line by line.

Set `ALPS_DIR` to the `share/alps` directory of your ALPS installation so that CMake finds it, then build:

```bash
export ALPS_DIR=/path/to/alps/share/alps
cmake .
make
./hello
```

```text
hello, world
```

All later steps build the same way (`cmake .`, then `make`), so only the run command is shown from here on.

### Step 2 — A Plain C Implementation of the Wolff Algorithm

Directory: `tutorials/alpsize-02-original-c`

The starting point for the physics code is `wolff.c`, a self-contained C implementation of the Wolff algorithm that uses no ALPS or C++ features. The lattice size (`L = 32`), temperature (`T = 2.2`), and number of Monte Carlo sweeps are hard-coded `#define` constants; the neighbor lists, cluster stack, and spin configuration are plain C arrays. Many research codes start out like this.

```bash
./wolff
```

```text
Magnetization = -0.002925
Magnetization^2 = 0.625430
Magnetization^4 = 0.408379
Binder Ratio of Magnetization = 0.957841
```

The values come from the C library's `rand()` and so depend on the platform. Steps 3 and 4 print the same values. Step 5 changes them slightly because it switches to a different random-number generator.

### Step 3 — Porting to Idiomatic C++

Directory: `tutorials/alpsize-03-basic-cpp`

The C code from Step 2 is converted to C++ with no change in behavior:

- Replace `<math.h>` with `<cmath>` (and other C headers with their C++ equivalents)
- Use the `std` namespace
- Replace `printf`/`fprintf` with `std::cout`/`std::cerr`
- Adopt C++-style comments

```bash
./wolff
```

### Step 4 — Using the C++ Standard Template Library

Directory: `tutorials/alpsize-04-stl`

Raw C arrays and manual bookkeeping are replaced with standard containers, which manage their own memory:

- `std::vector<>` replaces the fixed-size neighbor-list and spin arrays
- `std::stack<>` replaces the hand-written cluster stack

```bash
./wolff
```

### Step 5 — Using the Boost C++ Library

Directory: `tutorials/alpsize-05-boost`

Two Boost components replace hand-written code:

- `<boost/array.hpp>`: a fixed-length array, replacing the 4-element neighbor struct
- `<boost/random.hpp>`: the Mersenne Twister random-number generator, replacing the C library's `rand()`

```bash
./wolff
```

```text
Magnetization = -0.000368834
Magnetization^2 = 0.626016
Magnetization^4 = 0.408456
Binder Ratio of Magnetization = 0.959457
```

Remember these numbers. The physics and the random seed stay the same, so the same central values reappear in Steps 6 and 7.

### Step 6 — Reading Parameters with ALPS/parameters

Directory: `tutorials/alpsize-06-parameters`

The hard-coded constants (`L`, `T`, number of sweeps, thermalization steps, random seed) are now read from an ALPS parameter file through `alps::Parameters`:

```cpp
alps::Parameters params(std::cin);
const int L = params.value_or_default("L", 32);
const double T = params.value_or_default("T", 2.2);
```

`value_or_default` falls back to the old hard-coded value when a parameter is missing. The parameter file `wolff.ip` is plain text:

```
L = 32
T = 2.2
```

```bash
./wolff <wolff.ip
```

```text
Magnetization = -0.000368834
Magnetization^2 = 0.626016
Magnetization^4 = 0.408456
Binder Ratio of Magnetization = 0.959457
```

`wolff.ip` sets the same `L` and `T` as before, so the results match Step 5 exactly.

### Step 7 — Measuring Observables with ALPS/alea

Directory: `tutorials/alpsize-07-alea`

The hand-written sums for the magnetization and its moments are replaced with an `alps::ObservableSet`, which accumulates the measurements and estimates their statistical errors:

```cpp
alps::ObservableSet measurements;
measurements << alps::RealObservable("Magnetization");
measurements << alps::RealObservable("Magnetization^2");
measurements << alps::RealObservable("Magnetization^4");
...
measurements["Magnetization"] << dsz;
```

Derived quantities such as the Binder ratio are computed with ordinary arithmetic on `alps::RealObsevaluator` objects, and Alea propagates the statistical errors:

```cpp
alps::RealObsevaluator m2 = measurements["Magnetization^2"];
alps::RealObsevaluator m4 = measurements["Magnetization^4"];
alps::RealObsevaluator binder("Binder Ratio of Magnetization");
binder = m2 * m2 / m4;
```

```bash
./wolff <wolff.ip
```

```text
Binder Ratio of Magnetization: 0.959454 +/- 0.000919
Magnetization: -0.000368834 +/- 0.00213; tau = -0.381
    bin #1   : 32768    entries: error = 0.004371
    bin #2   : 16384    entries: error = 0.0027974
    ...
```

The central values agree with Step 5, and Alea now also reports an error bar and an autocorrelation-time estimate (`tau`) from its automatic binning analysis.

### Step 8 — Describing the Lattice with ALPS/lattice

Directory: `tutorials/alpsize-08-lattice`

The hand-written nearest-neighbor table is replaced by `alps::graph_helper<>`, which builds the lattice from the `LATTICE` parameter:

```cpp
alps::graph_helper<> graph(params);
const int N = graph.num_sites();
...
for (alps::graph_helper<>::site_descriptor const& sn : boost::make_iterator_range(graph.neighbors(sc))) { ... }
```

The lattice is now a parameter rather than code, so you can switch to a different lattice by editing the parameter file. See the [ALPS lattice library](../../intro/latticehowtos) for the built-in lattices.

This step also ships a small demo program, `lattice.C`, that prints the geometry it reads from `lattice.ip`:

```
LATTICE = "square lattice"
L = 4
```

```bash
./lattice <lattice.ip
```

```text
lattice name = square lattice
number of sites = 16
number of bonds = 32
...
```

```bash
./wolff <wolff.ip
```

```text
Binder Ratio of Magnetization: 0.958369 +/- 0.0011
...
```

As expected, a $4\times4$ periodic square lattice has 16 sites and $16 \times 4 / 2 = 32$ bonds. The Binder ratio differs slightly from Step 7 but agrees within the error bars.

### Step 9 — Full Integration with the ALPS/Parapack Scheduler

Directory: `tutorials/alpsize-09-scheduler`

In the final step the Parapack scheduler takes control. `main` only starts the scheduler:

```cpp
#include <alps/parapack/parapack.h>
int main(int argc, char** argv) { return alps::parapack::start(argc, argv); }
```

The simulation moves into a `Worker` class (`wolff_worker.h`) whose methods the scheduler calls as needed:

- The constructor and `init_observables` set up the simulation and register the observables
- `run` does one unit of Monte Carlo work (here, one cluster update)
- `is_thermalized` and `progress` tell the scheduler when thermalization is over and how far the run has come
- `save` and `load` write and read checkpoint data, which gives the program restart support

```cpp
class wolff_worker : public alps::parapack::lattice_mc_worker<> {
  ...
  void run(alps::ObservableSet& obs) { ... }
  bool is_thermalized() const { return mcs >= MCTHRM; }
  double progress() const { return 1.0 * mcs / (MCTHRM + MCSTEP); }
  void save(alps::ODump& dp) const { dp << mcs << spin << sz; }
  void load(alps::IDump& dp) { dp >> mcs >> spin >> sz; }
};
```

The worker inherits lattice access (`neighbors`, `num_sites`) and random numbers (`random_01`) from `lattice_mc_worker`. An evaluator class computes the Binder ratio after the run. Both are registered with the scheduler under the name that the `ALGORITHM` parameter selects:

```cpp
PARAPACK_REGISTER_WORKER(wolff_worker, "wolff");
PARAPACK_REGISTER_EVALUATOR(wolff_evaluator, "wolff");
```

The parameter file `wolff.ip` now lists three parameter sets, and the scheduler runs all of them:

```
ALGORITHM = "wolff"
SEED = 93812
LATTICE = "square lattice"
L = 32
{ T = 2.2 }
{ T = 2.4 }
{ T = 2.6 }
```

```bash
./wolff <wolff.ip
```

```text
...
T = 2.2;
...
Binder Ratio of Magnetization: 0.95905 +/- 0.001
...
```

The directory also contains `wolff_params`, which drops `SEED` and adds `NUM_CLONES = 16` to run 16 independent replicas ("clones") of each temperature, and a minimal `hello` worker (`./hello <hello.ip`). For production runs, convert the parameter file to XML first, so that the scheduler writes result and checkpoint files and can resume an interrupted run:

```bash
parameter2xml wolff_params
./wolff wolff_params.in.xml
```

## What's Next?

- Code in Fortran: [Integration-02: Fortran Introduction](../alpsize02) and [Integration-03: Fortran Application Development](../alpsize03).
- The CMake setup in detail: [Integration-01: Packaging with CMake](../alpsize01).
