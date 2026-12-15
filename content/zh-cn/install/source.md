---
title: 从源码构建
description: "ALPS 安装指南"
weight: 2
toc: true
aliases:
  - source-master
tabs:
  sync: true
cascade:
    type: docs
---

本页面介绍如何从源码构建 **ALPS 3.1.0 正式版**。对大多数用户来说，
[通过 pip 安装](../binary)（`pip install pyalps`）更合适。如果您需要并行（MPI）运行、
使用自己的编译器或数值库，或者使用 ALPS 的 C++ 库，再从源码构建。

> **从 3.0.0 升级？** 请从新的克隆开始。`alpsvars.sh` 已移除。

{{% steps %}}

### 安装依赖项

{{< tabs >}}

{{< tab name="系统 + venv" >}}

您需要 C++17 编译器（GCC 或 Clang）、Python ≥ 3.10、Boost ≥ 1.76（只需头文件）、
HDF5 ≥ 1.10.5、BLAS/LAPACK、Eigen 和 MPI。在全新的系统上，请先安装它们：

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

现在执行以下几行，并在每个用于构建或运行 ALPS 的新 shell 中重复执行：

```ShellSession
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
```

请用 `python3.11 -m venv` 创建下面的 Python 环境。
{{< /tab >}}

{{< tab name="Homebrew" >}}

```ShellSession
brew install boost hdf5 openblas eigen gsl googletest open-mpi python
```

在每个用于构建的 shell 中执行以下命令，以便 CMake 找到这些库：

```ShellSession
export CMAKE_PREFIX_PATH="$(brew --prefix boost):$(brew --prefix hdf5):$(brew --prefix openblas):$(brew --prefix eigen)"
```
{{< /tab >}}

{{< tab name="MacPorts" >}}

```ShellSession
sudo port install boost hdf5 OpenBLAS eigen3 gsl python313 openmpi-clang20
sudo port select --set mpi openmpi-clang20-fortran
```

在每个用于构建的 shell 中执行以下命令（换成您的 Boost 版本）：

```ShellSession
ls /opt/local/libexec/boost/                 # 例如：1.87
export Boost_ROOT=/opt/local/libexec/boost/1.87
```

请用 `python3.13 -m venv` 创建下面的 Python 环境。
{{< /tab >}}

{{< tab name="HPC 集群" >}}

```ShellSession
module load gcc python boost hdf5 openmpi openblas eigen gsl   # 名称因站点而异
```

请使用站点提供的 MPI，而不是来自 conda 或 `pip` 的 MPI：只有站点的 MPI 才能使用集群的
高速网络。
{{< /tab >}}

{{< /tabs >}}

然后使用您自己的 [venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/) 或新建一个，并在其中安装 CMake 和 Ninja：

```ShellSession
python3 -m venv alps-env
source alps-env/bin/activate
pip install "cmake>=3.27" ninja
```

<details id="boost-too-old" class="install-aside">
<summary>Boost 低于 1.76（Ubuntu 22.04、Debian 12、Rocky 9）</summary>

将新版 Boost 安装到该环境中。只安装头文件，大约需要一分钟。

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

`export` 这一行让 CMake 使用该环境中的库。在 macOS 上，请先运行 `xcode-select --install`。

<p class="install-fineprint">限定 <code>binutils</code> 版本是为了避免 Linux 上 pyalps 的导入错误（<code>GLIBC_ABI_GNU2_TLS not found</code>）。nanobind 不再触发该问题后即可去掉。</p>
{{< /tab >}}

{{< /tabs >}}

### 下载与编译

{{< tabs >}}

{{< tab name="系统 + venv" >}}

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

不使用 MPI 时，请在此处及下文中把
`mpi` 换成 `default`。在 4 核机器上构建大约需要 20 分钟；在内存较小的机器上，请在构建命令中加上
`--parallel 2`。

如需构建尚未发布的 `master` 分支（例如为 ALPS 贡献代码），请去掉 `--branch v3.1.0`，并参阅
[CONTRIBUTING.md](https://github.com/ALPSim/ALPS/blob/master/CONTRIBUTING.md#getting-started-with-the-code)。

### 测试与安装

```ShellSession
ctest --preset mpi --parallel 4
cmake --install _build/mpi
spinmc --help
```

ALPS 现在已安装到您的环境中。在每个新的 shell 和批处理作业脚本中，请激活环境并重复第一步中的
`export` 和 `module load` 行。并行运行请使用 `mpirun -np 4 spinmc --mpi parm.in.xml`
（[详情](../../documentation/intro/runalps/commandline)）。

### 安装 pyalps

大多数[教程](../../tutorials)使用 Python 包 `pyalps`。请基于您的安装构建它。
`OFF` 表示使用您刚安装的程序，而不再打包一份副本：

```ShellSession
PYALPS_BUNDLE_APPLICATIONS=OFF pip install ./python/pyalps
```

{{% /steps %}}

## 自定义编译器或库

请在第一条 `cmake` 命令之前进行以下设置。如果已经运行过，请在该命令中加上 `--fresh`。

- **编译器：** `export CC=gcc CXX=g++`
- **位于其他位置的库：** `export CMAKE_PREFIX_PATH=/path/to/hdf5:/path/to/openblas`
- **BLAS：** 在第一条 `cmake` 命令中添加 `-DBLA_VENDOR=Intel10_64lp`（MKL）或
  `-DBLA_VENDOR=OpenBLAS`。
- **加快 CT-HYB 的频率测量：** 安装 NFFT3（3.4 或更高版本）和 FFTW3（在 Ubuntu 24.04 上：
  `sudo apt install libnfft3-dev libfftw3-dev`），并在第一条 `cmake` 命令中添加 `-DALPS_ENABLE_NFFT=ON`。

## 使用编程智能体

编程智能体可以替您完成这些步骤。例如：

```text
Install ALPS 3.1.0 from source following https://alps.comp-phys.org/zh-cn/install/source/.
Ask me before using sudo or editing my shell startup files.
Finish by running a short simulation.
```

仍未解决？请[提交 issue](https://github.com/ALPSim/ALPS/issues)，或在
[Discord](https://discord.com/invite/JRNWnnva9g) 上提问。
