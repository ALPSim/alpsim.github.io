
---
title: Integration-01 CMake
math: true
toc: true
weight: 2
aliases:
  - /documentation/codedev/usealps/
---

## What Is CMake, and Why Does ALPS Use It?

CMake is a cross-platform build-configuration tool. You describe *what* to build in a short, portable file called **CMakeLists.txt**, and CMake generates the build files for your platform (a Makefile on Linux/macOS, for example).

ALPS is built with CMake and installs CMake configuration files that describe how to link against it. A CMake project can use them directly, so you do not have to work out compiler and linker flags yourself.

## Anatomy of a CMakeLists.txt

A `CMakeLists.txt` for an ALPS project has three parts: a header, the ALPS import, and the targets to build. This is the complete file from Step 1 of [Integration-00](../alpsize00) (`tutorials/alpsize-01-cmake` in the [ALPS repository](https://github.com/ALPSim/ALPS)):

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX)

find_package(ALPS CONFIG REQUIRED)

# rule for generating 'hello world' program
add_executable(hello hello.C)
target_link_libraries(hello PRIVATE ALPS::alps)
```

- **`cmake_minimum_required` / `project(alpsize LANGUAGES C CXX)`**: declare the CMake versions the file is written for, name the project, and enable the C and C++ compilers.

- **`find_package(ALPS CONFIG REQUIRED)`**: locates your ALPS installation through the `ALPSConfig.cmake` file that ALPS installs in `share/alps` (see [Running CMake](#running-cmake)). With `REQUIRED`, configuration stops with a clear error if ALPS cannot be found.

- **`add_executable(hello hello.C)` / `target_link_libraries(hello PRIVATE ALPS::alps)`**: build an executable `hello` from `hello.C` and link it against the `ALPS::alps` target, which carries the include paths, compiler settings and dependent libraries that ALPS needs.

## Running CMake

Tell CMake where ALPS is installed by setting `ALPS_DIR` to the `share/alps` directory of your installation:

```bash
export ALPS_DIR=/path/to/alps/share/alps
cmake /path/to/your/source
```

```text
...
-- Configuring done (0.9s)
-- Generating done (0.0s)
-- Build files have been written to: /home/alps/tutorial
```

Alternatively, pass the installation prefix on the command line with `-DCMAKE_PREFIX_PATH=/path/to/alps`.

{{< callout type="info" >}}
[Integration-00](../alpsize00) runs `cmake .` in the source directory (an *in-source* build) to keep things simple. For your own projects, prefer an *out-of-source* build: create a separate build directory and run `cmake /path/to/source` inside it, so that generated files do not mix with your sources.
{{< /callout >}}

## Building

CMake generates a Makefile; run `make` to build the program:

```bash
make
```

```text
[ 50%] Building CXX object CMakeFiles/hello.dir/hello.C.o
[100%] Linking CXX executable hello
[100%] Built target hello
```

```bash
./hello
```

```text
hello, world
```

## What's Next?

Return to [Integration-00](../alpsize00), which uses this `cmake` / `make` workflow in every step.
