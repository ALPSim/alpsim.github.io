---
title: DMFT-10 对偶费米子
math: true
toc: true
---

## 用 OpenDF 计算 DMFT 之外的空间关联

正方格子上半满的 Hubbard 模型在低温下有很强的反铁磁涨落，波矢为 $\mathbf Q = (\pi,\pi)$。这些涨落散射电子，散射强度依赖于动量：在费米面上，反节点 $(\pi,0)$ 处的自能变得比节点 $(\pi/2,\pi/2)$ 处更大。单格点 DMFT 无法给出这一点，因为它的自能对所有动量都相同。

本教程从 DMFT 解出发，用程序 `opendf` 加入这些涨落。该程序使用梯形对偶费米子近似（[Rubtsov *et al.* (2008)](https://doi.org/10.1103/PhysRevB.77.033101)，[Hafermann *et al.* (2009)](https://doi.org/10.1103/PhysRevLett.102.206401)）。得到的结果是沿布里渊区中一条路径的自能 $\Sigma(\mathbf k, i\omega_0)$，以及静态自旋极化率 $\chi(\mathbf q)$。所选参数 $U/t=2$、$T/t=1/3$ 比较温和，全部计算在一个核上只需五到十分钟。

{{< callout type="info" >}}
本教程需要程序 `dca`、`ctaux` 和 `opendf`。目前 `ctaux` 和 `opendf` 只在 ALPS 的开发版中提供：请[从源码构建](../../../start/source)，并加上 CMake 选项 `-DALPS_ENABLE_NFFT=ON`，同时需要 FFTW 和 NFFT 库（在 Ubuntu 上为 `libfftw3-dev` 和 `libnfft3-dev`）。绘图需要 Python 以及 `numpy`、`h5py` 和 `matplotlib`。教程文件需单独安装：`cmake --install <build directory> --component tutorials`。`opendf` 的全部选项和输出见其[参考页面](../../../documentation/methods/dmft/opendf)。
{{< /callout >}}

### 最快途径

大约五分钟即可得到第一个结果。把第一行改为 ALPS 的安装目录，其余部分直接复制：

```bash
P=/path-to-alps-installation
export PATH=$P/bin:$PATH
library=--dca.LATTICE_LIBRARY=$P/share/alps/dca/cluster.xml
mkdir dmft10 && cd dmft10 && mkdir dmft vertex
cp $P/share/alps/tutorials/dmft-10-opendf/parm_* .

(cd dmft && dca ../parm_dmft $library > dca.log) &&
  cp dmft/G0_out.h5 bath.h5 &&
  (cd vertex && dca ../parm_four_point $library > dca.log) &&
  opendf --lattice=square --kpts=32 --nbosonic=5 --input=vertex/sim.h5 --output=df.h5
```

最后四条命令就是计算的四个步骤：

1. **收敛 DMFT。** `dca` 用求解器 `ctaux` 运行六次迭代。
2. 把收敛解的**库保存**为单独的文件。
3. 从这个库出发再做一次迭代，**测量两粒子格林函数 $G_4$**。
4. 对这次迭代的结果**运行 `opendf`**。它最后打印一份摘要：

```
Dual fermion iterations: converged after 4, residual 2.89237e-08
Ladder: converges, largest leading eigenvalue 0.365298
Bosonic frequencies in the self-energy: 5 of the 5 non-negative ones of the vertex
Self-energy at the lowest Matsubara frequency, mu = 0:
  k = (0.500 pi, 0.500 pi): Re 0, Im -0.108491
  k = (1.000 pi, 0.000 pi): Re 0, Im -0.1225
Largest static susceptibility, with the lattice bubble:
  spin_susc_full 0.433021 at q = (1.000 pi, 1.000 pi)
  charge_susc_full 0.196775 at q = (1.000 pi, 1.000 pi)
  (the susceptibility of n_up - n_dn is 4 times that of spin)
Saved in df.h5: /df/sigma_lat and /df/glat (frequency, k), /df/spin_susc_full_W..._k and /df/charge_susc_full_W..._k (q), and what is valid in /df/status
Time in s: input 0.01023, dual fermion iterations and ladder check 0.712143, susceptibilities 0.0580074, output 0.0514889
```

请依次检查三点：

1. **迭代已收敛，且梯形级数收敛。** 最大本征值必须小于 1。
2. **没有警告。** 例如，当输入看起来不像收敛的 DMFT 解时，`opendf` 会给出警告。
3. **数值。** 长时间计算给出 $(\pi,0)$ 处 $\mathrm{Im}\,\Sigma = -0.1216(1)$，$(\pi/2,\pi/2)$ 处约为 $-0.1077$。这个短计算与它们的差别应在约 0.005 以内。

`spin_susc_full` 是 $S_z$ 的极化率；$n_\uparrow-n_\downarrow$ 的极化率是它的四倍。

本页其余部分解释模型和参数，介绍获得输入的第二种方法，绘制图形，并说明如何在集群上运行各个步骤。

### 模型

我们研究正方格子上的 Hubbard 模型（[Hubbard (1963)](https://doi.org/10.1098/rspa.1963.0204)），

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

其色散关系为 $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y)$。相互作用写成这种形式时，$\mu=0$ 即为半满。[Schäfer *et al.* (2021)](https://doi.org/10.1103/PhysRevX.11.011058) 曾用 $U/t=2$ 的同一模型比较许多方法，其中包括对偶费米子。

**对偶费米子的原理。** DMFT 用处于库中的一个相互作用格点代替整个格子，库由杂化函数 $\Delta(i\omega_n)$ 描述。对偶费米子方法以这个解为出发点。DMFT 忽略的是真实跃迁与库之间的差 $\varepsilon_{\mathbf k} - \Delta(i\omega_n)$，这一差别作为微扰处理。在这个展开中，“裸相互作用”是 DMFT 杂质的完整两粒子顶角 $F$，它包含所有局域关联。`opendf` 对由 $F$ 构成的梯形图求和，这些图描述动量为 $\mathbf q$ 的自旋和电荷涨落；程序重复这一步骤，直到对偶格林函数不再变化。因此所需的输入是

- 杂质的格林函数 $G$、库 $\mathcal G_0$ 和自能 $\Sigma$：这些是单粒子量，任何 DMFT 计算都会给出；
- 杂质的 $G_4$，`opendf` 由它计算 $F$。

### 输入来自一次还是两次计算

`opendf` 需要杂质的 $G$、$\mathcal G_0$、$\Sigma$ 和 $G_4$。测量 $G_4$ 会使 `ctaux` 每个样本的耗时增加到数倍，因此收敛 DMFT 时不测量它。此后有两种选择：

| | 全部来自一次计算 | $G$ 和 $\Sigma$ 来自第二次计算 |
| :-- | :---------------------- | :------------------------------ |
| 从收敛的库出发的计算 | 一次，测量 $G_4$ | 一次测量 $G_4$，一次不测量 |
| 供 `opendf` 使用的文件 | `vertex/sim.h5` 和 `vertex/Greens_0.h5` | 另加 `one_particle/Greens_0.h5` |
| 适用于 | **极化率**，并作为首选 | 杂质的 $G$ 和 $\Sigma$，以及最低频率以上的对偶费米子 $\Sigma$：同样好或更好 |

**请先用一次计算。** 这样 $G$ 和 $G_4$ 的误差来自相同的样本，在极化率中大部分相互抵消。在计算时间相同的情况下，两次计算给出的 $(\pi,\pi)$ 处自旋极化率顶角部分的误差，在 $U/t=2$ 时为一次计算的 2.4 倍，在 $U/t=6$ 时为 5 到 6 倍。两种做法收敛到相同的值。

**所有计算都必须从同一个库出发。** 因此 `run.sh` 把收敛循环的库复制为 `bath.h5`。

### 参数

物理参数和各种尺寸在所有计算中都相同：

| 参数 | 含义 | 取值 |
| :-------- | :------ | :---- |
| `t`、`U` | 跃迁和在位相互作用 | $1$、$2$ |
| `BETA` | 逆温度 | $3$ |
| `MU` | 化学势（$0$ 为半满） | $0$ |
| `N`、`NMATSUBARA` | $G$ 的虚时间点数和松原频率数 | $256$、$128$ |
| `dca.LATTICE`、`dca.SITES` | 一个格点：此时 DCA 就是单格点 DMFT | `Betts2D-1A`、$1$ |
| `dca.LATTICE_LIBRARY` | 随 ALPS 安装的团簇定义文件 | `share/alps/dca/cluster.xml` |
| `dca.L` | DMFT 中每个方向的格点动量数 | $32$ |
| `dca.G0_OMEGA_INPUT` | 起始的库；若文件不存在，则使用无相互作用的库，并写入该文件 | `G0_start.h5`、`../bath.h5` |
| `dca.G0_OMEGA_OUTPUT` | 供下一次迭代使用的库 | `G0_out.h5` |
| `solver.SOLVER` | 启动求解器的命令 | `ctaux` |
| `solver.INFILE_H5GF`、`solver.OUTFILE_H5GF` | 在 `dca` 和 `ctaux` 之间传递 $\mathcal G_0$ 和 $G$ 的文件 | `alps_solver_in.h5gf`、`alps_solver_out.h5gf` |
| `ctaux.THERMALIZATION` | 热化扫描次数 | $1000$ |
| `ctaux.N_MEAS` | 两次测量之间的扫描次数 | $4$ |
| `MAX_TIME` | 每次迭代的时间上限（秒） | $600$ |

`parm_four_point` 中的以下几行打开 $G_4$ 的测量：

| 参数 | 含义 | 取值 |
| :-------- | :------ | :---- |
| `ctaux.FOURPOINT_MEAS_TYPE` | 测量 $G_4$ | `MEAS_SPIN_CHANNEL_VERTEX` |
| `ctaux.FOURPOINT_CHANNELS` | 只测量粒子-空穴道，`opendf` 只需要它 | `PH` |
| `ctaux.NOMEGA4` | 费米子频率 $n=-10\ldots9$ | $10$ |
| `ctaux.NOMEGA4_BOSE` | 玻色子频率 $m=-4\ldots4$ | $4$ |

各次计算的长度：

| 计算 | 迭代次数 | `ctaux.SWEEPS` | `SEED` |
| :-- | :--------- | :------------- | :----- |
| `dmft` | $6$ | $200\,000$ | $21$ |
| `vertex` | $1$ | $1\,200\,000$ | $31$ |
| `one_particle`（第二种选择） | $1$ | $1\,200\,000$ | $22$ |

`opendf` 的参数在命令行中给出：

| 选项 | 含义 | 取值 |
| :----- | :------ | :---- |
| `lattice` | DMFT 计算所用的格子 | `square` |
| `kpts` | 每个方向的动量数，与 `dca.L` 相同 | $32$ |
| `nbosonic` | 自能中的玻色子频率，$\lvert m\rvert<5$：使用全部测量过的频率，即 `NOMEGA4_BOSE`$+1$ | $5$ |
| `input` | 含有 $G_4$ 的 `sim.h5`。`opendf` 从同一目录中最后一个 `Greens_<n>.h5` 读取库 | `vertex/sim.h5` |
| `ctaux_one_particle` | 仅用于第二种选择：含有 $G$、$\mathcal G_0$ 和 $\Sigma$ 的文件 | `one_particle/Greens_0.h5` |
| `output` | 结果 | `df.h5` |

### 参数文件

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_dmft" data-filename="parm_dmft" target="_blank" rel="noopener">`parm_dmft`</a>，用于 DMFT 迭代和第二种选择：

```
BETA = 3
MU = 0
U = 2
t = 1
N = 256
NMATSUBARA = 128
dca.LATTICE = Betts2D-1A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 1
dca.L = 32
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_out.h5
sc.MAX_IT = 6
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 200000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 4
MAX_TIME = 600
SEED = 21
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_four_point" data-filename="parm_four_point" target="_blank" rel="noopener">`parm_four_point`</a>，用于测量 $G_4$ 的迭代：

```
BETA = 3
MU = 0
U = 2
t = 1
N = 256
NMATSUBARA = 128
dca.LATTICE = Betts2D-1A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 1
dca.L = 32
dca.G0_OMEGA_INPUT = ../bath.h5
dca.G0_OMEGA_OUTPUT = G0_out.h5
sc.MAX_IT = 1
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 1200000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 4
ctaux.FOURPOINT_MEAS_TYPE = MEAS_SPIN_CHANNEL_VERTEX
ctaux.FOURPOINT_CHANNELS = PH
ctaux.NOMEGA4 = 10
ctaux.NOMEGA4_BOSE = 4
MAX_TIME = 600
SEED = 31
```

`run.sh` 在命令行中把团簇库的路径传给 `dca`。

### 格子

格子是无限大的正方格子，每条键上的跃迁为 $t$，每个格点上的相互作用为 $U$。DMFT 精确处理用 `@` 标出的一个格点，并用库代替其余部分：

```
        o---t---o---t---o        o   : lattice site, on-site interaction U
        |       |       |        @   : the impurity of DMFT, interaction U
        t       t       t        - | : nearest-neighbor bond, hopping t
        |       |       |
        o---t---@---t---o
        |       |       |
        t       t       t
        |       |       |
        o---t---o---t---o
```

选择这种格子，是因为它在半满时的费米面是一个正方形，矢量 $\mathbf Q=(\pi,\pi)$ 把相对的两边连接起来，这使反铁磁涨落很强。

对 `dca` 来说，格子是团簇库 `share/alps/dca/cluster.xml` 中的单格点团簇 `Betts2D-1A`，该文件采用 [ALPS 格子库](../../../documentation/intro/latticehowtos)的格式。`opendf` 内置了这种格子。

### 方法选择

两粒子格林函数有三个频率，这里共有 $9\times20\times20$ 个值，是计算量最大的部分。因此在收敛 DMFT 时不测量它。其计算量随 `NOMEGA4` 迅速增长。频率较多时，`ctaux.FOURPOINT_BINNING = false` 可以加快测量：在 `NOMEGA4 = 64` 的测试中，相同时间内的样本数增加到 2.2 倍，而这里只增加约 10%。$G_4$ 的值保持不变，`opendf` 也只使用这些值。此时，只有当相邻样本相互独立时，`sim.h5` 中 $G_4$ 的误差棒才可靠。

在这样弱的相互作用下 `ctaux` 很快：平均展开阶数只有 2.8，单格点也没有符号问题。`opendf` 本身只需约一秒。

要以同样的精细程度分辨动量依赖，DCA 计算需要约 50 个格点的团簇。不过，对偶费米子是一种近似。在这组参数下，$(\pi,\pi)$ 处的 $\Sigma$ 与 50 个格点的 DCA 相差约 3% 以内。在其他参数下尚未做过这种比较。

### 运行模拟

这些文件位于 ALPS 安装目录的 `tutorials/dmft-10-opendf` 中（`share/alps/tutorials/dmft-10-opendf`），也可以下载：<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_dmft" data-filename="parm_dmft" target="_blank" rel="noopener">`parm_dmft`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_four_point" data-filename="parm_four_point" target="_blank" rel="noopener">`parm_four_point`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/convergence.py" data-filename="convergence.py" target="_blank" rel="noopener">`convergence.py`</a> 和 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>。要运行上述步骤、第二种选择和分析，请从一个空的工作目录开始：

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dmft10_run && cd dmft10_run
sh /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/run.sh
```

如果 ALPS 构建时启用了 MPI，`NP=4 sh .../run.sh` 会在四个进程上运行求解器，耗时约为四分之一。`SECOND_OPTION=no` 会跳过第二种选择。脚本如下：

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
#
# DMFT-10: dual fermions with opendf, for the half-filled Hubbard model on the
# square lattice at U/t = 2, T/t = 1/3.
#
# Usage: sh /path/to/dmft-10-opendf/run.sh, from an empty working directory.
#
# Runs the whole tutorial in the current directory, five to ten minutes on one
# core, and then analyze.py. dca, ctaux and opendf must be on the PATH.
# Environment variables:
#   NP             MPI ranks of ctaux (default 1). More ranks make it faster, not
#                  more precise: the total number of sweeps stays the same.
#   SECOND_OPTION  no leaves out the last step, with G and Sigma from a run of
#                  their own (default yes)
# The cluster library is taken from <prefix>/share/alps/dca/cluster.xml next to
# the dca on the PATH; set DCA_CLUSTER_LIBRARY to use another file.
set -e

here=$(cd "$(dirname "$0")" && pwd)
NP=${NP:-1}

stop() { echo "run.sh: $*" >&2; exit 1; }
for program in dca ctaux opendf; do
  command -v "$program" >/dev/null 2>&1 || stop "$program is not on the PATH"
done
library=${DCA_CLUSTER_LIBRARY:-$(dirname "$(command -v dca)")/../share/alps/dca/cluster.xml}
[ -f "$library" ] || stop "no cluster library at $library; set DCA_CLUSTER_LIBRARY"

# One thread per process: multithreaded BLAS would oversubscribe the cores.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1

# run_dca DIR PARAMETER_FILE SWEEPS [--NAME=value ...]: dca in DIR, which must be new
run_dca() {
  dir=$1; file=$2; sweeps=$3; shift 3
  mkdir "$dir" || stop "start from an empty directory"
  solver=ctaux; [ "$NP" -eq 1 ] || solver="mpirun -np $NP ctaux"
  start=$(date +%s)
  (cd "$dir" && dca "$here/$file" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --ctaux.SWEEPS=$((sweeps / NP)) "$@" > dca.log 2>&1) || stop "dca failed, see $dir/dca.log"
  echo "$dir: $(( $(date +%s) - start )) s"
}

# run_opendf OUTPUT [--NAME=value ...]
run_opendf() {
  out=$1; shift
  opendf --lattice=square --kpts=32 --nbosonic=5 --input=vertex/sim.h5 --output="$out" "$@" \
      > "${out%.h5}.log" 2>&1 || stop "opendf failed, see ${out%.h5}.log"
  echo "$out: finished"
}

# 1. Converge DMFT without the four-point measurement, and keep the bath.
run_dca dmft parm_dmft 200000
cp dmft/G0_out.h5 bath.h5

# 2. One iteration from this bath with the four-point measurement: all of the input of opendf.
run_dca vertex parm_four_point 1200000

# 3. Dual fermions.
run_opendf df.h5

# Second option: G and Sigma from one more iteration from the same bath, without G4.
if [ "${SECOND_OPTION:-yes}" != no ]; then
  run_dca one_particle parm_dmft 1200000 --dca.G0_OMEGA_INPUT=../bath.h5 --sc.MAX_IT=1 --SEED=22
  run_opendf df_two_runs.h5 --ctaux_one_particle=one_particle/Greens_0.h5
fi

python3 "$here/analyze.py"
```

它会打印每一步所用的时间：

```
dmft: 107 s
vertex: 126 s
df.h5: finished
one_particle: 90 s
df_two_runs.h5: finished
```

**DMFT 收敛了吗？** `opendf` 无法确切判断，所以请自己查看各次迭代。<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/convergence.py" data-filename="convergence.py" target="_blank" rel="noopener">`convergence.py`</a> 打印每次迭代的杂质自能和库的变化：

```bash
python3 /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/convergence.py dmft/Greens_*.h5
```

```
file                          Re Sigma   Im Sigma   change of 1/G0
dmft/Greens_0.h5               0.00000   -0.09961
dmft/Greens_1.h5               0.00000   -0.10706   0.01907
dmft/Greens_2.h5               0.00000   -0.10571   0.00118
dmft/Greens_3.h5               0.00000   -0.10536   0.00103
dmft/Greens_4.h5               0.00000   -0.10395   0.00014
dmft/Greens_5.h5               0.00000   -0.10428   0.00047
```

库的变化必须减小到统计噪声的水平并保持不变，$\Sigma$ 只应有涨落而没有趋势。这里经过两到三次迭代就能达到。在更低的温度或更大的 $U$ 下需要更多次迭代。

### 输出数据与绘图

`opendf` 把所有内容写入 `df.h5` 的 `/df` 组。本教程使用：

| 路径 | 内容 |
| :--- | :------ |
| `df/status` | 结果是否可用 |
| `df/sigma_lat` | $\Sigma(\mathbf k, i\omega_n)$ |
| `df/spin_susc_full_W0.000000_k` | 静态自旋极化率 |

**自旋极化率需要乘以 4。** `opendf` 保存的是 $S_z = (n_\uparrow-n_\downarrow)/2$ 的响应，而通常给出的是 $n_\uparrow - n_\downarrow$ 的响应。

`run.sh` 在最后运行 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>，它检查状态、打印结果并绘图：

```python
# SPDX-License-Identifier: MIT
"""DMFT-10: analysis of the opendf results at U/t = 2, T/t = 1/3, half filling.

Reads the results of run.sh in the current directory, df.h5 and, if it is there,
df_two_runs.h5. Checks the status of opendf, prints the self-energy and the spin
susceptibility at a few momenta, and plots both along (0,0) - (pi,0) - (pi,pi) -
(0,0) to opendf.png.
"""
import os
import sys
import numpy as np
import h5py

RESULTS = [('one run', 'df.h5'), ('G from a second run', 'df_two_runs.h5')]


def read(f, name):
    """A complex array: the last dimension holds the real and the imaginary part."""
    d = f[name + '/data'][()]
    return d[..., 0] + 1j * d[..., 1]


results = {}
for name, path in RESULTS:
    if not os.path.exists(path):
        continue
    with h5py.File(path, 'r') as f:
        status = {key: value[()] for key, value in f['df/status'].items()}
        print(f'Status of opendf, {name} ({path})')
        print('  ' + '  '.join(f'{key} = {status[key]:.3g}' for key in
              ('converged', 'ladder_valid', 'susc_valid', 'max_eigenvalue', 'dmft_mismatch')))
        if not (status['converged'] and status['ladder_valid'] and status['susc_valid']):
            sys.exit(f'analyze.py: {path} is not a converged result')
        sigma, sigma_dmft = read(f, 'df/sigma_lat'), read(f, 'df/sigma_dmft')
        w0 = len(sigma) // 2  # the first positive frequency
        # opendf saves the response of Sz; n_up - n_dn = 2 Sz gives the factor 4
        chi = 4 * read(f, 'df/spin_susc_full_W0.000000_k').real
    results[name] = sigma[w0], sigma_dmft[w0], chi
if not results:
    sys.exit('analyze.py: no df.h5 found. Start it in the directory of run.sh.')

nk = len(next(iter(results.values()))[0])
h = nk // 2  # index of pi
points = {'(0,0)': (0, 0), '(pi,0)': (h, 0), '(pi,pi)': (h, h), '(pi/2,pi/2)': (h // 2, h // 2)}
print('\nSelf-energy at the lowest Matsubara frequency, and static spin susceptibility')
print('             ' + ''.join(f'{name:>33s}' for name in results))
print('  k or q     ' + '    Re Sigma  Im Sigma   chi_spin' * len(results))
for label, p in points.items():
    print(f'  {label:12s}' + ''.join(f'   {s[p].real:9.4f} {s[p].imag:9.4f}  {c[p]:9.4f}' for s, _, c in results.values()))
print('  DMFT        ' + ''.join(f'   {s0.real:9.4f} {s0.imag:9.4f}           ' for _, s0, _ in results.values()))

# --- Plot along the cut
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
cut = [(i, 0) for i in range(h)] + [(h, i) for i in range(h)] + [(h - i, h - i) for i in range(h + 1)]
steps = [0] + [np.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(cut[1:], cut)]
x = np.cumsum(steps)
at = tuple(np.array(cut).T)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
style = {'one run': dict(color='#257de0', marker='o'),
         'G from a second run': dict(color='#f47230', marker='s', mfc='none')}
for name, (sigma, sigma_dmft, chi) in results.items():
    for a, y, y0 in [(ax[0], sigma.real, sigma_dmft.real), (ax[1], sigma.imag, sigma_dmft.imag), (ax[2], chi, None)]:
        a.plot(x, y[at], lw=1.5, ms=4, markevery=2, label='dual fermions, ' + name, **style[name])
        if y0 is not None:
            a.axhline(y0, color=style[name]['color'], lw=1, ls=':', label='DMFT, ' + name)
ax[0].set_ylabel(r'Re $\Sigma(k, i\omega_0)\,/\,t$')
ax[1].set_ylabel(r'Im $\Sigma(k, i\omega_0)\,/\,t$')
ax[2].set_ylabel(r'$\chi_{\rm spin}(q, \Omega=0)\,t$')
ax[0].legend(frameon=False, fontsize=8)
ax[2].set_ylim(bottom=0)
for a in ax:
    a.set_xticks([x[0], x[h], x[2 * h], x[-1]], ['(0,0)', r'($\pi$,0)', r'($\pi$,$\pi$)', '(0,0)'])
    a.set_xlim(x[0], x[-1])
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.suptitle(r'Square lattice, $U/t = 2$, $T/t = 1/3$, half filling', fontsize=11)
fig.tight_layout()
fig.savefig('opendf.png', dpi=150)
```

对上述计算，它的输出为：

```
Status of opendf, one run (df.h5)
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.365  dmft_mismatch = 1.71e-05
Status of opendf, G from a second run (df_two_runs.h5)
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.366  dmft_mismatch = 5.89e-06

Self-energy at the lowest Matsubara frequency, and static spin susceptibility
                                       one run              G from a second run
  k or q         Re Sigma  Im Sigma   chi_spin    Re Sigma  Im Sigma   chi_spin
  (0,0)            -0.0335   -0.0918     0.5450     -0.0335   -0.0911     0.5453
  (pi,0)            0.0000   -0.1225     0.5089      0.0000   -0.1219     0.5089
  (pi,pi)           0.0335   -0.0918     1.7321      0.0335   -0.0911     1.7342
  (pi/2,pi/2)       0.0000   -0.1085     0.6987      0.0000   -0.1078     0.6990
  DMFT              0.0000   -0.1050                 0.0000   -0.1044
```

![沿 (0,0)、(pi,0)、(pi,pi)、(0,0) 路径的最低松原频率自能和静态自旋极化率：全部来自一次计算，以及 G 来自第二次计算](/figs/dmft10_opendf.png)

虚线为 DMFT，曲线为对偶费米子。

- **自能。** DMFT 对所有动量给出同一个值。在对偶费米子的结果中，反节点 $(\pi,0)$ 处的 $\lvert\mathrm{Im}\,\Sigma\rvert$ 比节点 $(\pi/2,\pi/2)$ 处约大 13%。远离费米面时，它比 DMFT 的值小。实部在费米面上为零，在其他地方与 $\varepsilon_{\mathbf k}$ 同号，因此使能带变宽。
- **自旋极化率。** 它在 $\mathbf Q=(\pi,\pi)$ 处有尖锐的极大值，这就是反铁磁涨落。
- **两种选择一致**：$\Sigma$ 相差在 1% 以内，$\chi$ 在 0.2% 以内。两者之差可以大致反映统计误差，`opendf` 并不计算该误差。要测量它，请用其他随机数种子重复计算。

**这些数值有多准确？** 在 $(\pi,0)$ 处，128 CPU 分钟的计算给出 $\mathrm{Im}\,\Sigma = -0.1216(1)$。极化率有更大的系统误差，因为顶角只有 10 个正频率：

| $\chi(\pi,\pi)$ | |
| :-- | :-- |
| 本次计算，10 个频率 | 1.73 |
| 对偶费米子，外推到所有频率 | 1.83 到 1.84 |
| 精确值，来自行列式量子蒙特卡罗 | 1.846(3) |

同一次 `dca` 调用中的所有迭代使用相同的 `SEED`，因此它们的噪声几乎相同。最后几次迭代中的微小变化并不反映统计误差，后者约大十倍。

### 在集群上运行

对于更长的计算，请为每一步单独提交作业，并分配各自的资源。教程的 [`cluster`](https://github.com/ALPSim/ALPS/tree/master/tutorials/dmft-10-opendf/cluster) 目录中有用于批处理系统 Slurm 的脚本：

| 作业 | 作用 | 资源 | 需要 | 产生 |
| :-- | :----------- | :-------- | :---- | :---- |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_loop.sh" data-filename="job_loop.sh" target="_blank" rel="noopener">`job_loop.sh`</a> | 收敛库，不测量 $G_4$ | 16 核 | – | `bath.h5` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_four_point.sh" data-filename="job_four_point.sh" target="_blank" rel="noopener">`job_four_point.sh`</a> | 四次独立的迭代，测量 $G_4$ | 4 × 16 核 | `bath.h5` | `four_point_<i>/` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_opendf.sh" data-filename="job_opendf.sh" target="_blank" rel="noopener">`job_opendf.sh`</a> | 对各次 $G_4$ 计算取平均并运行 `opendf` | 1 核 | `four_point_<i>/` | `df.h5` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_one_particle.sh" data-filename="job_one_particle.sh" target="_blank" rel="noopener">`job_one_particle.sh`</a> | 第二种选择：从不测量 $G_4$ 的计算得到 $G$ 和 $\Sigma$ | 16 核 | `bath.h5` | `one_particle/Greens_0.h5` |

把它们和参数文件一起复制到所有节点都能访问的目录中。在 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/settings.sh" data-filename="settings.sh" target="_blank" rel="noopener">`settings.sh`</a> 中填写 ALPS 的路径和集群的模块，调整每个作业开头的时间和核数，然后一次提交全部作业：

```bash
mkdir my_run && cd my_run
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/parm_* .
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/cluster/*.sh .
# edit settings.sh, then
sh submit.sh
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/submit.sh" data-filename="submit.sh" target="_blank" rel="noopener">`submit.sh`</a> 让每个作业等待它所依赖的作业：

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
# Submits all stages; each waits for the ones it needs. After a stopped job, run
# it again in the same directory: complete stages end at once.
set -e
loop=$(sbatch --parsable job_loop.sh)
g4=$(sbatch --parsable --dependency=afterok:$loop job_four_point.sh)
df=$(sbatch --parsable --dependency=afterok:$g4 job_opendf.sh)
echo "loop $loop, four-point runs $g4, opendf $df"
```

各项设置，以及从收敛的库出发运行一次迭代的函数：

```sh
# SPDX-License-Identifier: MIT
# Read by all jobs. Edit this file for your cluster.

# The modules ALPS was built with, for example:
# module load gcc openmpi hdf5 openblas
prefix=/path-to-alps-installation
export PATH=$prefix/bin:$PATH
library=$prefix/share/alps/dca/cluster.xml

# How to start an MPI program on the cores of a job: srun or mpirun, as your cluster wants it.
mpi=srun
solver="$mpi ctaux"

NITER=10                 # DMFT iterations

# One thread per MPI rank.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1

stop() { echo "$0: $*" >&2; exit 1; }
cd "${SLURM_SUBMIT_DIR:-.}" || exit 1
work=$PWD
for program in dca ctaux opendf; do
  command -v $program > /dev/null || stop "$program is not on the PATH, see settings.sh"
done
[ -f "$library" ] || stop "no cluster library at $library, see settings.sh"

# one_iteration DIR PARAMETER_FILE [--NAME=value ...]: one dca iteration from bath.h5.
# DIR appears only when the iteration is complete; a second call then does nothing.
one_iteration() {
  dir=$1; file=$work/$2; shift 2
  [ ! -d "$dir" ] || { echo "$dir is complete"; return 0; }
  # Without this file dca would start from U = 0, with a warning only.
  [ -s "$work/bath.h5" ] || stop "no bath.h5: run job_loop.sh first"
  rm -rf "$dir.partial" && mkdir "$dir.partial" && cd "$dir.partial" || exit 1
  dca "$file" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --dca.G0_OMEGA_INPUT="$work/bath.h5" --sc.MAX_IT=1 "$@" > dca.log 2>&1 || stop "dca failed, see $dir.partial/dca.log"
  ! grep -q "Input file could not be found" dca.log || stop "dca did not find bath.h5"
  cd "$work" && mv "$dir.partial" "$dir"
}
```

第一阶段：

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 1: converge the DMFT bath, without the four-point measurement.
#SBATCH --job-name=df-loop
#SBATCH --ntasks=16
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=00:30:00
#SBATCH --output=%x-%j.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

# Iteration i reads G0_<i>.h5 and writes G0_<i+1>.h5. G0_<i+1>.h5 gets its name
# only when the iteration is complete, so a job that was stopped continues with
# the iteration it was in. G0_0.h5 is the noninteracting bath, made by dca.
mkdir -p loop && cd loop || exit 1
i=0
while [ -s G0_$((i + 1)).h5 ]; do i=$((i + 1)); done
while [ $i -lt "$NITER" ]; do
  dca "$work/parm_dmft" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --dca.G0_OMEGA_INPUT=G0_$i.h5 --dca.G0_OMEGA_OUTPUT=G0_new.h5 --sc.MAX_IT=1 \
      --ctaux.SWEEPS=100000 --MAX_TIME=120 --SEED=$((100 + i)) > dca_$i.log 2>&1 || stop "dca failed, see loop/dca_$i.log"
  mv Greens_0.h5 Greens_it$i.h5 && mv G0_new.h5 G0_$((i + 1)).h5 || exit 1
  i=$((i + 1))
done
cp G0_$i.h5 ../bath.tmp && mv ../bath.tmp ../bath.h5
```

从 `bath.h5` 出发并测量 $G_4$ 的计算：

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 2: iterations from the converged bath with the four-point measurement. The
# tasks of the array are independent runs, which opendf averages.
#SBATCH --job-name=df-g4
#SBATCH --array=1-4
#SBATCH --ntasks=16
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%A_%a.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

n=${SLURM_ARRAY_TASK_ID:-1}
one_iteration four_point_$n parm_four_point --ctaux.SWEEPS=1000000000 --MAX_TIME=3000 --SEED=$((300 + n))
```

最后一个阶段：

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 3: opendf. One core is enough here. For fine k-meshes or many frequencies
# use more, with ALPS built with MPI: each process needs the whole memory.
# Usage: job_opendf.sh [RESULT] [--NAME=value ...]; RESULT is df.h5 by default.
#SBATCH --job-name=df
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=2G
#SBATCH --time=00:30:00
#SBATCH --output=%x-%j.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

out=${1:-df.h5}; shift
# All complete four-point runs, as a list.
sims=
for dir in four_point_*[0-9]; do
  [ -d "$dir" ] || stop "no complete four-point run"
  sims=$sims,$dir/sim.h5
done
echo "four-point runs: ${sims#,}"
$mpi opendf --lattice=square --kpts=32 --nbosonic=5 --input="${sims#,}" --output="$out" "$@"
```

**在多个核上运行 `opendf`。** 这里它只需约一秒，一个核就够了。当动量网格很细或频率很多，使串行运行超过约十秒时，才值得使用 MPI。此时请增大 `job_opendf.sh` 中的 `--ntasks`。[参考页面](../../../documentation/methods/dmft/opendf#并行运行)给出了实测时间。

**第二种选择**不包含在 `submit.sh` 中。当 `bath.h5` 已存在且各次 $G_4$ 计算已完成时，请手动提交：

```sh
g=$(sbatch --parsable job_one_particle.sh)
sbatch --dependency=afterok:$g job_opendf.sh df_two_runs.h5 --ctaux_one_particle=one_particle/Greens_0.h5
```

**如果作业中断**，例如达到时间限制，请在同一目录中再次运行 `sh submit.sh`。在此之前，先取消仍在等待该作业的其他作业（`scancel`）。循环会从中断时的那次迭代继续。其他阶段若未完成则重新运行，若已完成则立即结束。

- `ctaux` 只在结束时写出结果。请让 `MAX_TIME` 明显小于作业的时间限制，否则计算会丢失。
- 要改变参数，请使用新的目录，否则已完成的阶段会保留旧结果。
- 要减小误差，可以之后再增加 $G_4$ 计算：用 `--array=5-8` 提交 `job_four_point.sh`，然后再次提交 `job_opendf.sh`。它会使用所有已完成的计算。

{{< callout type="warning" >}}
这些脚本是在没有批处理系统的情况下测试的：在一台计算机上用 `sbatch` 和 `srun` 的替代程序逐个运行各作业，包括中断和重新提交的作业。它们尚未在 Slurm 下运行过。
{{< /callout >}}

### 如果出现问题

您最可能遇到的消息：

| 消息 | 处理方法 |
| :------ | :--------- |
| `cluster library: /path-to-alps-installation/... could not be opened.` | 用 `--dca.LATTICE_LIBRARY=...` 给出实际路径，如上所示。 |
| `ctaux: not found`，随后 `System error code 32512` | `ctaux` 不在 `PATH` 中，或没有构建（`-DALPS_ENABLE_NFFT=ON`）。 |
| `System error code 256 encountered when executing command` | `ctaux` 停止了。原因在上方几行处，位于 `ctaux: error` 之后。 |
| `no observable G4_... in sim.h5: was ctaux run with ctaux.FOURPOINT_MEAS_TYPE = ...?` | 该计算没有测量 $G_4$。请使用 `parm_four_point`，并检查拼写：`dca` 和 `ctaux` 会忽略它们不认识的参数。 |
| `start from an empty directory` | `run.sh` 发现了之前计算的结果。请使用新的目录。 |

完整列表见[参考页面](../../../documentation/methods/dmft/opendf#故障排除)。

### 小结与展望

从 DMFT 解出发，对偶费米子给出依赖于动量的自能：在 $U/t=2$、$T/t=1/3$ 时，$(\pi,0)$ 处的 $\lvert\mathrm{Im}\,\Sigma\rvert$ 大于 $(\pi/2,\pi/2)$ 处的值，两者都不同于 DMFT 的值。自旋极化率在 $(\pi,\pi)$ 处最大。

1. 用 `--nbosonic=1` 运行 `opendf`，这样只保留静态涨落。$\Sigma$ 的实部和虚部，哪一个变化更大？
2. 把温度降到 $T/t=0.25$（`BETA = 4`）。梯形级数的最大本征值，以及 $(\pi,0)$ 与 $(\pi/2,\pi/2)$ 之间的差别如何变化？
3. 极化率的顶角部分缺少 `NOMEGA4` 范围之外的频率。分别用 `NOMEGA4` 等于 6、8 和 10 进行测量，画出 $\chi(\pi,\pi)$ 对 $1/$`NOMEGA4` 的关系并外推。长时间计算给出 1.83 到 1.84，精确值为 1.846(3)。
4. 用另外三个随机数种子重复 `vertex` 计算，并对每一个运行 `opendf`。$\Sigma(\pi,0)$ 和 $\chi(\pi,\pi)$ 的统计误差有多大？改用第二种选择时，两者如何变化？
5. 用 `tprime = -0.25` 加入次近邻跃迁，并使用 `--lattice=square_nnn`。现在 $\lvert\mathrm{Im}\,\Sigma\rvert$ 在哪里最大？此时 `MU = 0` 不再是半满。
