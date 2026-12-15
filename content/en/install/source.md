---
title: Build from source
description: "ALPS Installation"
weight: 2
toc: true
aliases:
  - source-master
tabs:
  sync: true
cascade:
    type: docs
---

This page builds the **ALPS 3.1.0 release** from source. Most users are better served by
[installing with pip](../binary) (`pip install pyalps`). Build from source for parallel (MPI) runs,
for your own compilers or numerical libraries, or to use the ALPS C++ libraries.

> **Coming from 3.0.0?** Start from a new clone. `alpsvars.sh` is gone.

{{% steps %}}

### Install the dependencies

{{< tabs >}}

{{< tab name="System + venv" >}}

You need a C++17 compiler (GCC or Clang), Python ≥ 3.10, Boost ≥ 1.76 (headers only),
HDF5 ≥ 1.10.5, BLAS/LAPACK, Eigen and MPI. On a fresh system, install them first:

{{< tabs >}}

{{< tab name="Ubuntu / Debian" >}}

```ShellSession
sudo apt update
sudo apt install build-essential git libboost-dev libhdf5-dev \
                 libopenblas-dev libeigen3-dev libgsl-dev libsqlite3-dev \
                 libgtest-dev libopenmpi-dev openmpi-bin \
                 python3-dev python3-venv xsltproc
```
{{< /tab >}}

{{< tab name="Rocky / RHEL 9" >}}

```ShellSession
sudo dnf install -y epel-release 'dnf-command(config-manager)'
sudo dnf config-manager --set-enabled crb
sudo dnf install -y gcc gcc-c++ git hdf5-devel openblas-devel eigen3-devel \
    gsl-devel sqlite-devel openmpi-devel environment-modules \
    python3.11 python3.11-devel libxslt
```

Run these lines now, and in every new shell in which you build or run ALPS:

```ShellSession
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
```

Create the Python environment below with `python3.11 -m venv`.
{{< /tab >}}

{{< tab name="Homebrew" >}}

```ShellSession
brew install boost hdf5 openblas eigen gsl googletest open-mpi python
```

Run this in every shell you build in, so that CMake finds the libraries:

```ShellSession
export CMAKE_PREFIX_PATH="$(brew --prefix boost):$(brew --prefix hdf5):$(brew --prefix openblas):$(brew --prefix eigen)"
```
{{< /tab >}}

{{< tab name="MacPorts" >}}

```ShellSession
sudo port install boost hdf5 OpenBLAS eigen3 gsl python313 openmpi-clang20
sudo port select --set mpi openmpi-clang20-fortran
```

Run this in every shell you build in, with your Boost version:

```ShellSession
ls /opt/local/libexec/boost/                 # for example: 1.87
export Boost_ROOT=/opt/local/libexec/boost/1.87
```

Create the Python environment below with `python3.13 -m venv`.
{{< /tab >}}

{{< tab name="HPC cluster" >}}

```ShellSession
module load gcc python boost hdf5 openmpi openblas eigen gsl   # names vary by site
```

Use the site's MPI, not one from conda or `pip`: only the site's MPI uses the cluster's fast
network.
{{< /tab >}}

{{< /tabs >}}

Then use a [venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/) of your own or create one, and install CMake and Ninja into it:

```ShellSession
python3 -m venv alps-env
source alps-env/bin/activate
pip install "cmake>=3.27" ninja
```

<details id="boost-too-old" class="install-aside">
<summary>Boost older than 1.76 (Ubuntu 22.04, Debian 12, Rocky 9)</summary>

Install a current Boost into the environment. Only the headers are installed, which takes
about a minute.

```ShellSession
curl -LO https://github.com/boostorg/boost/releases/download/boost-1.87.0/boost-1.87.0-b2-nodocs.tar.gz
tar -xzf boost-1.87.0-b2-nodocs.tar.gz
cd boost-1.87.0
./bootstrap.sh --prefix="$VIRTUAL_ENV"
./b2 install --with-headers
cd ..
```
</details>
{{< /tab >}}

{{< tab name="Conda" >}}

```ShellSession
conda create -n alps -c conda-forge cxx-compiler "binutils<2.45" cmake ninja git \
      python libboost-devel hdf5 openblas eigen gsl sqlite nfft fftw gtest \
      libxslt openmpi
conda activate alps
export CMAKE_PREFIX_PATH="$CONDA_PREFIX"
```

The `export` line makes CMake take the libraries from this environment. On macOS, run `xcode-select --install` first.

<p class="install-fineprint">The <code>binutils</code> pin avoids a pyalps import error (<code>GLIBC_ABI_GNU2_TLS not found</code>) on Linux. It can go once nanobind no longer triggers it.</p>
{{< /tab >}}

{{< /tabs >}}

### Download and build

{{< tabs >}}

{{< tab name="System + venv" >}}

```ShellSession
git clone --branch v3.1.0 --depth 1 https://github.com/ALPSim/ALPS alps-src
cd alps-src
cmake --preset mpi --install-prefix "$VIRTUAL_ENV"
cmake --build --preset mpi
```
{{< /tab >}}

{{< tab name="Conda" >}}

```ShellSession
git clone --branch v3.1.0 --depth 1 https://github.com/ALPSim/ALPS alps-src
cd alps-src
cmake --preset mpi --install-prefix "$CONDA_PREFIX" -DALPS_ENABLE_NFFT=ON
cmake --build --preset mpi
```
{{< /tab >}}

{{< /tabs >}}

Without MPI, write `default`
instead of `mpi`, here and below. The build takes about 20 minutes on 4 cores; on a machine with little
memory, add `--parallel 2` to the build command.

To build the unreleased `master` branch instead, for example to contribute, leave out
`--branch v3.1.0` and see
[CONTRIBUTING.md](https://github.com/ALPSim/ALPS/blob/master/CONTRIBUTING.md#getting-started-with-the-code).

### Test and install

```ShellSession
ctest --preset mpi --parallel 4
cmake --install _build/mpi
spinmc --help
```

ALPS is now in your environment. In every new shell and batch job script, activate the
environment and repeat the `export` and `module load` lines from the first step. For a parallel
run, use `mpirun -np 4 spinmc --mpi parm.in.xml`
([details](../../documentation/intro/runalps/commandline)).

### Install pyalps

Most [tutorials](../../tutorials) use the Python package `pyalps`. Build it against your
installation. `OFF` makes it use the programs you just installed instead of bundling a second
copy:

```ShellSession
PYALPS_BUNDLE_APPLICATIONS=OFF pip install ./python/pyalps
```

{{% /steps %}}

## Custom compiler or libraries

Set these before the first `cmake` command. If you already ran it, add `--fresh` to it.

- **Compiler:** `export CC=gcc CXX=g++`
- **Libraries in other locations:** `export CMAKE_PREFIX_PATH=/path/to/hdf5:/path/to/openblas`
- **BLAS:** add `-DBLA_VENDOR=Intel10_64lp` (MKL) or `-DBLA_VENDOR=OpenBLAS` to the first
  `cmake` command.
- **Faster CT-HYB frequency measurements:** install NFFT3 3.4 or newer with FFTW3 (on Ubuntu 24.04:
  `sudo apt install libnfft3-dev libfftw3-dev`) and add `-DALPS_ENABLE_NFFT=ON` to the first `cmake` command.

## Use a coding agent

A coding agent can do these steps for you. For example:

```text
Install ALPS 3.1.0 from source following https://alps.comp-phys.org/install/source/.
Ask me before using sudo or editing my shell startup files.
Finish by running a short simulation.
```

Stuck? [Open an issue](https://github.com/ALPSim/ALPS/issues) or ask on
[Discord](https://discord.com/invite/JRNWnnva9g).
