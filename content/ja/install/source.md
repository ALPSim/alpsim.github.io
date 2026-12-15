---
title: ソースからビルド
description: "ALPSインストールガイド"
weight: 2
toc: true
aliases:
  - source-master
cascade:
    type: docs
---

このページでは、**ALPS 3.1.0リリース**をソースからビルドします。ほとんどのユーザーには
[pipでのインストール](../binary)（`pip install pyalps`）の方が適しています。並列（MPI）実行をしたい場合、
独自のコンパイラや数値ライブラリを使いたい場合、ALPSのC++ライブラリを使いたい場合に、ソースからビルドしてください。

> **3.0.0から移行する場合：** 新しくクローンして始めてください。`alpsvars.sh`は廃止されました。

{{% steps %}}

### 依存関係のインストール

必要なもの：C++17コンパイラ（GCC または Clang）、Python ≥ 3.10、Boost ≥ 1.76（ヘッダーのみ）、
HDF5 ≥ 1.10.5、BLAS/LAPACK、Eigen、MPI。新しいシステムでは、まずこれらをインストールしてください：

{{< tabs >}}

{{< tab name="Ubuntu / Debian" >}}

```ShellSession
sudo apt update
sudo apt install build-essential git libboost-dev libhdf5-dev \
                 libopenblas-dev libeigen3-dev libgtest-dev \
                 libopenmpi-dev openmpi-bin python3-dev python3-venv xsltproc
```

Ubuntu 22.04とDebian 12では、Boostが古すぎます。下の[Boostが1.76より古い場合](#boost-too-old)の方法で
インストールしてください。
{{< /tab >}}

{{< tab name="Rocky / RHEL 9" >}}

```ShellSession
sudo dnf install -y epel-release 'dnf-command(config-manager)'
sudo dnf config-manager --set-enabled crb
sudo dnf install -y gcc gcc-c++ git hdf5-devel openblas-devel eigen3-devel \
    openmpi-devel environment-modules python3.11 python3.11-devel libxslt
```

システムのBoostは古すぎます。下の[Boostが1.76より古い場合](#boost-too-old)の方法でインストールしてください。
その後、次の行を今実行し、ALPSをビルドまたは実行する新しいシェルでも毎回実行してください：

```ShellSession
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
```

下のPython環境は`python3.11 -m venv`で作成してください。
{{< /tab >}}

{{< tab name="Homebrew" >}}

```ShellSession
brew install boost hdf5 openblas eigen googletest open-mpi python
```

CMakeがライブラリを見つけられるよう、ビルドを行うすべてのシェルで次を実行してください：

```ShellSession
export CMAKE_PREFIX_PATH="$(brew --prefix boost):$(brew --prefix hdf5):$(brew --prefix openblas):$(brew --prefix eigen)"
```
{{< /tab >}}

{{< tab name="MacPorts" >}}

```ShellSession
sudo port install boost hdf5 OpenBLAS eigen3 python313 openmpi-clang20
sudo port select --set mpi openmpi-clang20-fortran
```

ビルドを行うすべてのシェルで、お使いのBoostのバージョンに合わせて次を実行してください：

```ShellSession
ls /opt/local/libexec/boost/                 # for example: 1.87
export Boost_ROOT=/opt/local/libexec/boost/1.87
```

下のPython環境は`python3.13 -m venv`で作成してください。
{{< /tab >}}

{{< tab name="HPCクラスタ" >}}

```ShellSession
module load gcc python boost hdf5 openmpi openblas eigen   # names vary by site
```

condaや`pip`のMPIではなく、サイトのMPIを使ってください。クラスタの高速ネットワークを使えるのは
サイトのMPIだけです。
{{< /tab >}}

{{< /tabs >}}

<details id="boost-too-old" class="install-section">
<summary><strong>Boostが1.76より古い場合（Ubuntu 22.04、Debian 12、Rocky 9）</strong></summary>

新しいBoostをホームディレクトリにインストールします。インストールされるのはヘッダーだけで、
1分ほどで終わります。

```ShellSession
curl -LO https://github.com/boostorg/boost/releases/download/boost-1.87.0/boost-1.87.0-b2-nodocs.tar.gz
tar -xzf boost-1.87.0-b2-nodocs.tar.gz
cd boost-1.87.0
./bootstrap.sh --prefix=$HOME/boost
./b2 install --with-headers
cd ..
export Boost_ROOT=$HOME/boost          # in every shell you build in
```
</details>

次に、お使いのPython環境（[venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)または
[conda](https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html)）を使うか新しく作成し、その環境にCMakeとNinjaを
インストールします：

```ShellSession
python3 -m venv alps-env
source alps-env/bin/activate
pip install "cmake>=3.27" ninja
```

### ダウンロードとビルド

```ShellSession
git clone --branch v3.1.0 --depth 1 https://github.com/ALPSim/ALPS alps-src
cd alps-src
cmake --preset mpi --install-prefix "$VIRTUAL_ENV"
cmake --build --preset mpi
```

condaでは、`$VIRTUAL_ENV`の代わりに`$CONDA_PREFIX`と書いてください。MPIを使わない場合は、
ここと以降で`mpi`の代わりに`default`と書いてください。ビルドには4コアで約20分かかります。メモリの少ない
マシンでは、ビルドコマンドに`--parallel 2`を追加してください。

ALPSへの貢献などのために未リリースの`master`ブランチをビルドする場合は、`--branch v3.1.0`を省き、
[CONTRIBUTING.md](https://github.com/ALPSim/ALPS/blob/master/CONTRIBUTING.md#getting-started-with-the-code)
を参照してください。

### テストとインストール

```ShellSession
ctest --preset mpi --parallel 4
cmake --install _build/mpi
spinmc --help
```

これでALPSが環境にインストールされました。新しいシェルとバッチジョブスクリプトでは毎回、環境を有効にし、
最初の手順の`export`と`module load`の行を繰り返してください。並列実行には
`mpirun -np 4 spinmc --mpi parm.in.xml`を使います
（[詳細](../../documentation/intro/runalps/commandline)）。

### pyalpsのインストール

ほとんどの[チュートリアル](../../tutorials)はPythonパッケージ`pyalps`を使います。インストールしたALPSに対して
ビルドしてください。`OFF`を指定すると、プログラムの複製を同梱せず、今インストールしたものを使います：

```ShellSession
PYALPS_BUNDLE_APPLICATIONS=OFF pip install ./python/pyalps
```

{{% /steps %}}

## コンパイラやライブラリを指定する

最初の`cmake`コマンドの前に次を設定してください。すでに実行した場合は、そのコマンドに`--fresh`を追加してください。

- **コンパイラ：** `export CC=gcc CXX=g++`
- **別の場所にあるライブラリ：** `export CMAKE_PREFIX_PATH=/path/to/hdf5:/path/to/openblas`
- **BLAS：** 最初の`cmake`コマンドに`-DBLA_VENDOR=Intel10_64lp`（MKL）または`-DBLA_VENDOR=OpenBLAS`を
  追加します。

## コーディングエージェントを使う

コーディングエージェントに、これらの手順を任せることができます。例：

```text
Install ALPS 3.1.0 from source following https://alps.comp-phys.org/ja/install/source/.
Ask me before using sudo or editing my shell startup files.
Finish by running a short simulation.
```

解決しない場合は、[issueを作成](https://github.com/ALPSim/ALPS/issues)するか、
[Discord](https://discord.com/invite/JRNWnnva9g)で質問してください。
