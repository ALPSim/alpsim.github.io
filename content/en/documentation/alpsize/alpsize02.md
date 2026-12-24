
---
title: Integration-02 Fortran Introduction
math: true
toc: true
weight: 3
---

ALPS Fortran lets an existing Fortran simulation code run under the ALPS Parapack scheduler. You need basic Fortran knowledge, but no C++.

ALPS Fortran provides a C++ Worker class, `alps::fortran_wrapper`, that plugs into the scheduler like the hand-written `wolff_worker` from [Integration-00, Step 9](../alpsize00#step-9--full-integration-with-the-alpsparapack-scheduler). Instead of C++ member functions, it calls a fixed set of Fortran subroutines (`alps_init`, `alps_run`, `alps_progress`, and so on) that you implement. Your program gets the [same benefits](../alpsize00#why-integrate-an-existing-program-with-alps) as a C++ worker.

## Requirements

- The ALPS C++ SDK, which you get by [building ALPS from source](../../../start/source/); the pip package does not include it. Fortran support is part of every such build, with no separate download or build option.
- A Fortran compiler (GNU, Intel or Fujitsu). Use the same compiler that built ALPS.

Your own project's `CMakeLists.txt` requests the Fortran support with `find_package(ALPS CONFIG REQUIRED COMPONENTS fortran)` and links against the `ALPS::fortran` target (see [Integration-03](../alpsize03#editing-the-cmakeliststxt)).

## Sample Source Code

The [ALPS repository](https://github.com/ALPSim/ALPS) contains two Fortran samples:

- **`tutorials/alpsize-10-fortran-scheduler`** ("hello") does no calculation. It reads the parameter file and prints its contents, which confirms that parameters reach your Fortran code.
- **`tutorials/alpsize-11-fortran-ising`** ("ising") ports a legacy Fortran Ising model program to ALPS Fortran. It is the subject of [Integration-03](../alpsize03).

This page builds and runs `hello`. The `ising` sample is built and run the same way.

### "hello" Application

The hello application consists of:

- `hello_impl.f90`: the Fortran subroutines (`alps_init`, `alps_run`, …) that ALPS calls
- `hello.C`: a short C++ file that registers `alps::fortran_wrapper` with the scheduler and starts it (see [Entry Point](../alpsize03#entry-point))
- `hello_params`: an ALPS parameter file
- `CMakeLists.txt`: the build configuration

### Compiling

Below, `${ALPS_ROOT}` is your ALPS installation prefix and `${SAMPLES}` is the ALPS `tutorials/` directory.

```bash
mkdir -p ${HOME}/alps_fortran_build/hello
cd ${HOME}/alps_fortran_build/hello
export ALPS_DIR=${ALPS_ROOT}/share/alps
cmake ${SAMPLES}/alpsize-10-fortran-scheduler
make
```

This creates the executable `hello` in the build directory.

### Quick Sanity Check

To confirm that the build works, feed the parameter file to `hello` on standard input, as in [Integration-00, Step 9](../alpsize00#step-9--full-integration-with-the-alpsparapack-scheduler):

```bash
./hello <${SAMPLES}/alpsize-10-fortran-scheduler/hello_params
```

It should print one block of output for each of the five parameter sets in `hello_params` (shown below).

### Thread-level Parallelization

1. **Prepare the parameter file**

   Convert the parameter file to XML with `parameter2xml`. With XML input the scheduler writes result and checkpoint files and can resume a run.

   ```bash
   cp ${SAMPLES}/alpsize-10-fortran-scheduler/hello_params .
   parameter2xml hello_params
   ```

   The parameter file lists five parameter sets, one per `{ ... }` block. The scheduler runs each of them as a separate task:

   ```
   ALGORITHM = "hello"
   { WORLD = "world"; X = 3.2; Y = 0; Z=defined }
   { WORLD = "alps"; X = -3.1; Y = 3*2 }
   { WORLD = "looper"; X = 0.001; Y = -100 }
   { WORLD = "japan"; X = 100.0; Y = 2 }
   { WORLD = "wistaria"; X = 3; Y = 0 }
   ```

2. **Run**

   ```bash
   ./hello --total-threads 4 hello_params.in.xml
   ```

   The scheduler uses one thread unless you pass `--total-threads` (a number or `auto`). It distributes the tasks over that many "thread groups". For each task, `alps_init` prints the `X`, `Y` and `WORLD` parameters it read and whether `Z` is defined (only in the first set). The output for the first task looks like this (timestamps omitted; the thread counts depend on your machine):

   ```
   [...]: dispatching a new clone[1,1] on threadgroup[1]
    ----- OMP INFO -----
    MAX THREADS =            4
    NUM THREADS =            1
    THREAD ID =            0
    --------------------
     ##### alps_init() #####
      parameter X     =    3.2000000000000002
      parameter Y     =            0
      parameter WORLD = world
      defined parameter Z =            1
   [...]: clone[1,1] finished on threadgroup[1]
   ```

   In the second task, `Y = 3*2` is printed as `6`: the ALPS parameter parser evaluates expressions.

   A second run in the same directory finds the tasks already completed: it skips the simulation and only reruns the evaluation. To start over, delete the `hello_params.*` files and repeat step 1.

### MPI Parallelization

If ALPS was built with MPI, add the `--mpi` flag and start the program with `mpirun` (Open MPI syntax shown). The scheduler then distributes the tasks over the MPI processes:

```bash
mpirun -np 4 -x OMP_NUM_THREADS=1 ./hello --mpi hello_params.in.xml
```

## What's Next?

[Integration-03: Fortran Application Development](../alpsize03) documents the `alps_*` subroutines and ports an existing Fortran Ising model program to ALPS Fortran step by step.
