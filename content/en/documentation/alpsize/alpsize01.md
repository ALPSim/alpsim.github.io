
---
title: Integration-01 CMake
math: true
toc: true
weight: 2
aliases:
  - /documentation/codedev/usealps/
---

## What Is CMake, and Why Does ALPS Use It?

CMake is a cross-platform build-configuration tool. Rather than writing a Makefile by hand — which quickly becomes a tangle of platform-specific compiler and linker flags — you describe *what* to build in a short, portable file called **CMakeLists.txt**, and CMake generates the actual build files for your platform (a Makefile on Linux/macOS, a Visual Studio project on Windows, and so on). You then compile with `cmake` followed by `make`.

ALPS itself is built with CMake, and it ships a set of CMake configuration files that describe how to find and link against it. Using CMake for your own program lets you reuse that infrastructure directly, instead of working out the correct compiler and linker flags yourself.

This page walks through the `CMakeLists.txt` used in [Integration-00](../alpsize00) line by line. If you just want to copy a working example and move on, see the code block below; if you want to understand what each line does, read on.

## Anatomy of a CMakeLists.txt

`CMakeLists.txt` consists of three parts: a header, importing ALPS, and a description of the targets to build. Here is the complete file used in Step 1 of [Integration-00](../alpsize00); a full set of source files is available in the [ALPS repository](https://github.com/ALPSim/ALPS):

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX)

find_package(ALPS CONFIG REQUIRED)

# rule for generating 'hello world' program
add_executable(hello hello.C)
target_link_libraries(hello PRIVATE ALPS::alps)
```

- **`cmake_minimum_required` / `project(alpsize LANGUAGES C CXX)`** — declares the CMake versions the file is written for and names the project. `LANGUAGES C CXX` enables the C and C++ compilers: `hello.C` only needs C++, but later steps in the same tutorial series add a C file (`wolff.c`), so the same template enables both.

- **`find_package(ALPS CONFIG REQUIRED)`** — locates your ALPS installation through the `ALPSConfig.cmake` file that ALPS installs in `share/alps` (see [Running CMake](#running-cmake) below). `REQUIRED` makes configuration fail immediately with a clear error if ALPS cannot be found, rather than failing later at compile or link time.

- **`add_executable(hello hello.C)` / `target_link_libraries(hello PRIVATE ALPS::alps)`** — build an executable named `hello` from `hello.C` and link it against the `ALPS::alps` target. The target carries the include paths, compiler settings and dependent libraries that ALPS needs, so you never need to hunt down the right `-I` and `-L` flags by hand.

## Running CMake

Tell CMake where ALPS is installed by setting `ALPS_DIR` to the `share/alps` directory of your installation:

```bash
$ export ALPS_DIR=/path/to/alps/share/alps
$ cmake /path/to/your/source
[snip]
-- Configuring done
-- Generating done
-- Build files have been written to: /home/alps/tutorial
```

Alternatively, pass the installation prefix on the command line with `-DCMAKE_PREFIX_PATH=/path/to/alps`.

{{< callout type="info" >}}
The examples on this page run `cmake` directly in the source directory (an *in-source* build, e.g. `cmake .`), which keeps the tutorial simple. For any project you plan to keep working on, prefer an *out-of-source* build instead — create a separate build directory and run `cmake /path/to/source` from inside it — so generated files never mix with your source files.
{{< /callout >}}

## Building

CMake generates a Makefile; run `make` to build the program:

```bash
$ make
[100%] Building CXX object CMakeFiles/hello.dir/hello.C.o
Linking CXX executable hello
[100%] Built target hello
$ ./hello
hello, world
```

The tutorial directory ships a `hello.op` file with the expected output, `hello, world`. Later steps ship `.op` files too, so you can compare your output with them.

## What's Next?

With the mechanics of `CMakeLists.txt` explained, return to [Integration-00: Introduction and Overview](../alpsize00) to see the same `cmake` / `make` workflow applied at every step of building the Wolff cluster Monte Carlo tutorial from plain C up to a fully ALPS-integrated program.
