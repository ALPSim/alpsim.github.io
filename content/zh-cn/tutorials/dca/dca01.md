---
title: DCA-01 CT-AUX
math: true
toc: true
---

## 用于团簇 DMFT 的连续时间辅助场量子蒙特卡洛

单格点 DMFT 忽略了自能的动量依赖。它的团簇扩展，例如动力学团簇近似（DCA），用嵌入自洽浴中的 $N_c$ 个格点的团簇代替单个杂质，从而恢复短程空间关联。它们能够描述单格点 DMFT 无法描述的物理，例如动量选择性赝能隙、$d$ 波超导和短程反铁磁关联。代价是一个多格点杂质问题，求解它是每个团簇计算的瓶颈。杂化展开求解器（CT-HYB，[DMFT-02](../../dmft/dmft02)）的计算量随团簇格点数指数增长，因此对于四个及以上格点的团簇，相互作用展开是首选方法。

[Gull, Werner, Parcollet 和 Troyer, EPL **82**, 57003 (2008)](https://doi.org/10.1209/0295-5075/82/57003) 提出的连续时间辅助场算法（CT-AUX）将 CT-INT（[DMFT-03](../../dmft/dmft03)）的弱耦合展开与相互作用的辅助场解耦结合起来，后者沿用了 [Rombouts, Heyde 和 Jachowicz (1999)](https://doi.org/10.1103/PhysRevLett.82.4155) 的思路。它在连续虚时中工作，没有离散化误差，计算量仅随团簇大小和逆温度多项式增长。本教程使用 ALPS 程序 `dca`（DCA 自洽循环）和 `ctaux`（CT-AUX 团簇求解器）——它们源自该论文所用的代码——在 $2\times2$ 团簇上重现论文中的三个结果：

1. 图 2（上图）中的实空间团簇格林函数，
2. 展开阶数随逆温度的变化（图 3）和随参数 $K$ 的变化（图 1 插图），以及二者之间的精确关系式 (22)，
3. 半满时受挫方格的平均符号随 $U$ 的变化（图 5）。

三个部分在单核上总共不到三分钟即可完成。

{{< callout type="info" >}}
`dca` 已包含在 ALPS 3.1.0 中。`ctaux` 目前只包含在开发版中。当 CMake 找到 Eigen（`dca` 需要）以及在 `ALPS_ENABLE_NFFT` 打开时找到 NFFT3（`ctaux` 需要）时，它们会随 ALPS 应用程序一起编译。`dca --help` 和 `ctaux --help` 列出全部参数。
{{< /callout >}}

### 模型

我们研究正方格子上的 Hubbard 模型，包含最近邻跃迁 $t$ 和次近邻（对角）跃迁 $t'$，

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} - t'\sum_{\langle\langle i,j\rangle\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

色散关系为 $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y) - 4t'\cos k_x\cos k_y$。与论文式 (2) 相同，相互作用写成粒子-空穴对称的形式，因此当 $t'=0$ 时 $\mu=0$ 对应半满。

DCA（[Hettler 等 (1998)](https://doi.org/10.1103/PhysRevB.58.R7475)，[Maier 等 (2005)](https://doi.org/10.1103/RevModPhys.77.1027)）将布里渊区划分为围绕团簇动量 $\mathbf K$ 的 $N_c$ 个区块，并假设自能在每个区块内为常数，$\Sigma(\mathbf k, i\omega_n)\approx\Sigma(\mathbf K, i\omega_n)$。自洽条件要求团簇格林函数等于粗粒化的晶格格林函数

$$
\begin{aligned}
G(\mathbf K, i\omega_n) &= \frac{N_c}{N}\sum_{\mathbf k\in \mathbf K} \frac{1}{i\omega_n + \mu - \varepsilon_{\mathbf k} - \Sigma(\mathbf K, i\omega_n)},\\[1.5ex]
\mathcal G_0^{-1}(\mathbf K, i\omega_n) &= G^{-1}(\mathbf K, i\omega_n) + \Sigma(\mathbf K, i\omega_n),
\end{aligned}
$$

杂质求解器则对给定的浴 $\mathcal G_0$ 计算团簇的 $G(\mathbf K, i\omega_n)$。

**CT-AUX 展开。** CT-AUX 引入常数 $K>0$，将 $Z=\mathrm{Tr}\,e^{-\beta H}$ 按 $K/\beta - V$ 的幂次展开，并用一个 Ising 辅助自旋 $s=\pm1$ 解耦每个相互作用顶点（论文式 (5)），

$$
\begin{aligned}
1 - \frac{\beta V}{K} &= \frac{1}{2}\sum_{s=\pm1} e^{\gamma s (n_\uparrow - n_\downarrow)},\\[1ex]
\cosh\gamma &= 1 + \frac{\beta U N_c}{2K}.
\end{aligned}
$$

蒙特卡洛对分布在随机时刻和格点上的 $n$ 个辅助自旋的构型进行抽样；其权重是两个 $n\times n$ 行列式的乘积，一次扫描的计算量按 $n^3$ 增长。平均展开阶数由 $K$、双占据和密度精确确定（式 (22)），

$$
\langle n\rangle = K - \beta U \sum_{i=1}^{N_c}\left\langle n_{i\uparrow}n_{i\downarrow} - \frac{n_{i\uparrow}+n_{i\downarrow}}{2}\right\rangle .
$$

在 `ctaux` 中，常数 `ctaux.K` 是整个团簇的 $K$，与上面 $\cosh\gamma$ 中的一致。

### 参数

三个部分都使用 $2\times2$ 团簇 `Betts2D-4A` 和以下公共参数：

| 参数 | 含义 | 取值 |
| :-------- | :------ | :---- |
| `dca.LATTICE`, `dca.SITES` | DCA 团簇及团簇格点数 $N_c$ | `Betts2D-4A`, $4$ |
| `dca.LATTICE_LIBRARY` | 随 ALPS 安装的团簇定义文件 | `share/alps/dca/cluster.xml` |
| `dca.L` | 粗粒化时每个区块每个方向的晶格动量数 | $16$ |
| `dca.G0_OMEGA_INPUT` | 初始浴；若文件不存在，则由无相互作用晶格计算（`dca.INITIAL_G0 = FREE`）并写入此文件 | `G0_start.h5` |
| `dca.G0_OMEGA_OUTPUT` | 下一次迭代的浴，用于继续计算 | `G0_converged.h5` |
| `solver.SOLVER` | 运行杂质求解器的命令 | `ctaux` |
| `solver.INFILE_H5GF`, `solver.OUTFILE_H5GF` | 在 `dca` 与 `ctaux` 之间传递 $\mathcal G_0$ 和 $G$ 的文件 | `alps_solver_in.h5gf`, `alps_solver_out.h5gf` |
| `ctaux.THERMALIZATION` | 每次迭代的热化扫描数 | $1000$–$2000$ |
| `ctaux.K` | CT-AUX 展开参数（默认 $1$） | $1$，第 2 部分中改变 |
| `MAX_TIME` | 每次迭代求解器运行时间上限（秒） | $120$ |
| `SEED` | 随机数种子 | $1$ |

三个部分的物理参数和运行长度为：

| 参数 | 含义 | 第 1 部分（图 2） | 第 2 部分（图 3） | 第 3 部分（图 5） |
| :-------- | :------ | :-------------- | :-------------- | :-------------- |
| `t` | 最近邻跃迁 | $1$ | $0.25$ | $1$ |
| `tprime` | 对角跃迁 $t'$ | $0$ | $0$ | $0.9$ |
| `U` | 在位相互作用 | $4$ | $2$（$U/t=8$） | $3,4,5,6,7$ |
| `BETA` | 逆温度 | $2.5$ | $4,8,16,24,32,40$（$\beta t = 1\ldots10$） | $10$ |
| `MU` | 化学势（$t'=0$ 时 $0$ 为半满） | 自动调节 | $-0.3757$ | 自动调节 |
| `sc.ADJUST_MU`, `sc.TARGET_DENSITY` | 调节 `MU` 以达到每格点的目标密度 | `true`, $0.9$ | — | `true`, $1$ |
| `N`, `NMATSUBARA` | 虚时点数和松原频率数 | $100$ | $200$ | $200$ |
| `sc.MAX_IT` | DCA 迭代次数 | $8$ | $3$ | $3$ |
| `ctaux.SWEEPS` | 每次迭代的测量扫描数 | $100000$ | $10000$ | $20000$ |
| `ctaux.N_MEAS` | 两次测量之间的扫描数（默认 $50$） | $50$ | $50$ | $10$ |

### 参数文件

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig2" data-filename="parm_fig2" target="_blank" rel="noopener">`parm_fig2`</a>：$U/t=4$、密度 $0.9$、$\beta t=2.5$ 的 $2\times2$ 团簇（图 2 上图）：

```
U = 4
t = 1
BETA = 2.5
MU = 0
sc.ADJUST_MU = true
sc.TARGET_DENSITY = 0.9
N = 100
NMATSUBARA = 100
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 8
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 100000
ctaux.THERMALIZATION = 2000
MAX_TIME = 120
SEED = 1
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig3" data-filename="parm_fig3" target="_blank" rel="noopener">`parm_fig3`</a>：$U=2$、$t=0.25$、$\mu=-0.3757$ 的 $2\times2$ 团簇的展开阶数（图 3）。`BETA` 在命令行中给出：

```
U = 2
t = 0.25
MU = -0.3757
N = 200
NMATSUBARA = 200
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 3
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 10000
ctaux.THERMALIZATION = 1000
MAX_TIME = 120
SEED = 1
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig5" data-filename="parm_fig5" target="_blank" rel="noopener">`parm_fig5`</a>：$t'/t=0.9$、$\beta t=10$、半满的受挫方格（图 5）。`U` 和 `MU` 的初始值在命令行中给出：

```
t = 1
tprime = 0.9
BETA = 10
sc.ADJUST_MU = true
sc.TARGET_DENSITY = 1
N = 200
NMATSUBARA = 200
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 3
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 20000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 10
MAX_TIME = 120
SEED = 1
```

`run.sh`（见下文）在命令行中把团簇库的路径传给 `dca`。若要手动运行某个参数文件，请将 `/path-to-alps-installation` 替换为 ALPS 的安装路径。

### 格子与团簇

格子是无限大的正方格子，最近邻键上为 $t$，对角键上为 $t'$，每个格点上为 $U$。DCA 将格子划分为由四个格点组成的 $2\times2$ 方格。图中画出了其中一个，即团簇，其格点用 `@` 标出，键用 `=` 和 `#` 标出。格子的其余部分作为它的浴，通过自洽条件引入。每个正方形（包括团簇）的两条 $t'$ 对角键在 `X` 处交叉，交叉点上没有格点：

```
        o---t---o-------o-------o        o     : lattice site, on-site interaction U
        | \   / | \   / | \   / |        @     : site of the 2x2 DCA cluster, interaction U
        t t'X   |   X   |   X   |        - |   : nearest-neighbor bond, hopping t
        | /   \ | /   \ | /   \ |        = #   : nearest-neighbor bond inside the cluster, t
        o-------@=======@-------o        \ / X : diagonal bonds, hopping t'
        | \   / # \   / # \   / |                (Part 3 only, t'/t = 0.9)
        |   X   #   X   #   X   |
        | /   \ # /   \ # /   \ |
        o-------@=======@-------o
        | \   / | \   / | \   / |
        |   X   |   X   |   X   |
        | /   \ | /   \ | /   \ |
        o-------o-------o-------o
```

团簇动量为 $\mathbf K = (0,0), (\pi,\pi), (0,\pi), (\pi,0)$，粗粒化时每个动量各占布里渊区的四分之一。$2\times2$ 方格是包含最近邻和次近邻关联的最小团簇。它就是论文图 2、3、5 中的四格点团簇；加上对角跃迁 $t'$ 后，它成为存在符号问题的受挫方格。它的杂质问题足够小，每次调用求解器只需几秒钟。

该团簇定义在随 ALPS 安装的团簇库 `share/alps/dca/cluster.xml` 中（格式与 [ALPS 格子库](../../../documentation/intro/latticehowtos) 相同）。超晶格矢量 $(2,0)$ 和 $(0,2)$ 定义团簇，其倒格子定义团簇动量：

```xml
  <LATTICE name="Betts2D-4A superlattice" dimension="2">
    <BASIS>
      <VECTOR>2 0 </VECTOR>
      <VECTOR>0 2 </VECTOR>
    </BASIS>
    <RECIPROCALBASIS>
      <VECTOR>4*pi/4 0*pi/4 </VECTOR>
      <VECTOR>0*pi/4 4*pi/4 </VECTOR>
    </RECIPROCALBASIS>
  </LATTICE>

  <LATTICEGRAPH name = "Betts2D-4A">
    <FINITELATTICE>
      <LATTICE ref="Betts2D-4A superlattice"/>
      <PARAMETER name="L" default="30"/>
      <EXTENT dimension="1" size="L"/>
      <EXTENT dimension="2" size="L"/>
      <BOUNDARY type="periodic"/>
    </FINITELATTICE>
    <UNITCELL ref="simple2d"/>
  </LATTICEGRAPH>
```

同一文件中还包含更大的 Betts 团簇（`Betts2D-8A`、`Betts2D-16A` 等），`cluster1d.xml` 和 `cluster3d.xml` 中包含一维和三维团簇。

### 方法选择

对于两种自旋的四格点团簇，杂化展开需要对 $4^4=256$ 维的局域希尔伯特空间求迹，其计算量随团簇大小指数增长。CT-AUX 则直接在连续时间中对相互作用展开进行抽样。其矩阵大小即展开阶数 $\langle n\rangle$，在半满且 $K=1$ 时由式 (22) 给出为 $\beta U N_c(1/2-\langle n_\uparrow n_\downarrow\rangle)$，因此一次扫描的计算量按 $(\beta U N_c)^3$ 增长：随团簇大小和逆温度多项式增长。

本教程中的展开阶数为 $15$（第 1 部分）、最高 $145$（第 2 部分）和最高 $118$（第 3 部分）。在一台较新的笔记本电脑的单核上，第 1 部分约需 30 秒，第 2 部分约 45 秒，第 3 部分约 90 秒。在这样的高温下，DCA 循环只需少数几次迭代。第 2 部分测量的展开阶数对浴的细节依赖很弱，因此从无相互作用初始值出发迭代三次即可：迭代六次后 $\beta t=10$ 处的展开阶数为 $144.2\pm1.0$，与迭代三次的结果相同。第 3 部分同样只需迭代三次，因为 `run.sh` 对每个 $U$ 都让 `MU` 从接近最终值的数值开始。如果从 `MU = 0` 开始，$U/t=3$ 时迭代三次后密度仍只有 $0.955$。

### 运行模拟

参数文件和脚本位于 ALPS 安装目录的 `tutorials/dca-01-ctaux` 目录中（`share/alps/tutorials/dca-01-ctaux`），也可以下载：<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig2" data-filename="parm_fig2" target="_blank" rel="noopener">`parm_fig2`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig3" data-filename="parm_fig3" target="_blank" rel="noopener">`parm_fig3`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig5" data-filename="parm_fig5" target="_blank" rel="noopener">`parm_fig5`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a> 和 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>。`dca` 在每次迭代中启动 `ctaux`，因此两者都必须在 `PATH` 中。在一个空的工作目录中运行本教程：

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dca01 && cd dca01
sh /path-to-alps-installation/share/alps/tutorials/dca-01-ctaux/run.sh
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a> 依次运行三个部分，然后运行 `analyze.py`，在单核上约需三分钟。它从 `PATH` 中 `dca` 所在位置旁的 `share/alps/dca/cluster.xml`（或环境变量 `DCA_CLUSTER_LIBRARY` 指定的文件）获取团簇库，并以 `--dca.LATTICE_LIBRARY` 传入。形如 `--NAME=value` 的参数会覆盖参数文件中的值，对 `dca` 及其启动的 `ctaux` 都有效；`--BETA`、`--U` 和 `--ctaux.K` 设置各部分扫描的取值。每次运行都放在单独的目录中，因为 `dca` 会把初始浴写入 `dca.G0_OMEGA_INPUT`，并在同一目录的后续运行中读回：

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
#
# DCA-01: CT-AUX on the 2x2 DCA cluster, reproducing Figs. 2, 3 and 5 of
# Gull, Werner, Parcollet and Troyer, EPL 82, 57003 (2008).
#
# Usage: sh /path/to/dca-01-ctaux/run.sh, from an empty working directory.
#
# Runs the three parts of the tutorial in the current directory, about three
# minutes on one core, and then analyze.py. dca and ctaux must be on the PATH.
# The cluster library is taken from <prefix>/share/alps/dca/cluster.xml next to
# the dca on the PATH; set DCA_CLUSTER_LIBRARY to use another file. It is
# passed on the command line, which overrides the placeholder path in the
# parameter files, for dca and for the ctaux it starts.
set -e

here=$(cd "$(dirname "$0")" && pwd)

for program in dca ctaux; do
  command -v "$program" >/dev/null 2>&1 || { echo "run.sh: $program is not on the PATH" >&2; exit 1; }
done
library=${DCA_CLUSTER_LIBRARY:-$(dirname "$(command -v dca)")/../share/alps/dca/cluster.xml}
[ -f "$library" ] || { echo "run.sh: no cluster library at $library; set DCA_CLUSTER_LIBRARY" >&2; exit 1; }
lib="--dca.LATTICE_LIBRARY=$library"

# Part 1 (Fig. 2): eight DCA iterations with MU adjusted to density 0.9.
mkdir -p fig2
(cd fig2 && dca "$here/parm_fig2" "$lib" > dca.log)

# Part 2 (Fig. 3): the expansion order at six temperatures, then (inset of
# Fig. 1) one solver call for each K, starting from the bath at BETA = 16.
for b in 4 8 16 24 32 40; do
  mkdir -p fig3/beta$b
  (cd fig3/beta$b && dca "$here/parm_fig3" "$lib" --BETA=$b > dca.log)
done
for K in 1 5 10 20 40; do
  mkdir -p fig3/K$K
  (cd fig3/K$K && dca "$here/parm_fig3" "$lib" --BETA=16 --ctaux.K=$K --sc.MAX_IT=1 \
      --dca.G0_OMEGA_INPUT=../beta16/G0_converged.h5 > dca.log)
done

# Part 3 (Fig. 5): the frustrated plaquette, t'/t = 0.9, at half filling, for
# five values of U. The paper does not state the filling; density 1 reproduces
# its signs, MU = 0 gives higher ones. Three iterations are enough because MU
# starts close to its final value (U:MU).
for run in 3:0.80 4:0.72 5:0.62 6:0.50 7:0.35; do
  U=${run%:*}
  mkdir -p fig5/U$U
  (cd fig5/U$U && dca "$here/parm_fig5" "$lib" --U=$U --MU=${run#*:} > dca.log)
done

python3 "$here/analyze.py"
```

`dca` 将每次迭代中 $G$ 的变化量输出到各次运行的 `dca.log`，`ctaux` 输出平均符号和密度。使用 MPI 时，设置 `solver.SOLVER = mpirun -np 4 ctaux` 即可在四个进程上运行求解器；此时 `ctaux.SWEEPS` 是每个进程的扫描数。

### 输出数据与图

`dca` 在每次迭代中将团簇格林函数写入文本文件（`G_omega_<n>`、`G_tau_<n>`、`G0_omega_<n>`、`selfenergy_<n>`）以及 `Greens_<n>.h5`；`G_tau` 和 `G_omega` 保存最后一次迭代的结果。`G_tau` 的第一列为 $\tau$，随后依次是 $\mathbf K = (0,0),(\pi,\pi),(0,\pi),(\pi,0)$ 的 $G(\mathbf K,\tau)$，每个动量分自旋向上和向下两列。`ctaux` 将最后一次迭代的测量结果保存在 `sim.h5` 的 `/simulation/results` 下：`Sign`、`order`（展开阶数），以及每个团簇格点的 `density` 和 `doubleoc`。密度和双占据在累积时乘了符号，需要除以 $\langle\mathrm{sign}\rangle$。

$2\times2$ 团簇的实空间格林函数由傅里叶变换 $G(\mathbf r,\tau) = \frac{1}{4}\sum_{\mathbf K} e^{i\mathbf K\cdot\mathbf r}G(\mathbf K,\tau)$ 得到。<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>（`run.sh` 在最后运行它）输出全部结果并生成下图：

```python
# SPDX-License-Identifier: MIT
"""DCA-01: analysis of the CT-AUX runs on the 2x2 DCA cluster.

Reads the output of run.sh in the current directory, prints the real-space
cluster Green's functions (Fig. 2, upper panel, of Gull, Werner, Parcollet
and Troyer, EPL 82, 57003 (2008)), the expansion order against beta and K
with eq. (22) (Fig. 3 and the inset of Fig. 1), and the average sign of the
frustrated plaquette at half filling (Fig. 5), and writes the three panels
to ctaux_dca.png.
"""
import numpy as np
import h5py

def result(path, name):
    """Mean and error of a ctaux measurement in sim.h5."""
    with h5py.File(path + '/sim.h5', 'r') as f:
        r = f['simulation/results/' + name + '/mean']
        return r['value'][()], r['error'][()]

def signed(path, name):
    """ctaux accumulates observable * sign; divide by <sign> for the expectation value."""
    return result(path, name)[0] / result(path, 'Sign')[0]

def eq22(path, K, beta, U):
    """Expansion order predicted by eq. (22): K - beta U sum_i <n_up n_dn - (n_up + n_dn)/2>."""
    d = signed(path, 'doubleoc')
    n = signed(path, 'density')
    return K - beta * U * np.sum(d - n / 2)

# --- Part 1: real-space Green's functions of the 2x2 cluster (Fig. 2, upper panel)
d = np.loadtxt('fig2/G_tau')
tau = d[:, 0]
G = d[:, 1:].reshape(len(tau), 4, 2).mean(axis=2)   # K = (0,0), (pi,pi), (0,pi), (pi,0); spin averaged
G_Gamma, G_M, G_Y, G_X = G.T
G_onsite = (G_Gamma + G_M + G_X + G_Y) / 4
G_nn     = (G_Gamma - G_M - G_X + G_Y) / 4   # r = (1,0)
G_nnn    = (G_Gamma + G_M - G_X - G_Y) / 4   # r = (1,1)
print('Part 1: real-space G(tau), U/t = 4, n = 0.9, beta t = 2.5')
print('  tau t   G_onsite     G_nn    G_nnn')
for i in range(0, len(tau), 20):
    print(f'  {tau[i]:5.2f}  {G_onsite[i]:9.4f} {G_nn[i]:8.4f} {G_nnn[i]:8.4f}')
print(f'  density per site: {signed("fig2", "density").mean():.4f}, sign: {result("fig2", "Sign")[0]:.3f}')

# --- Part 2: expansion order versus beta (Fig. 3) and versus K (Fig. 1, inset)
U, t = 2.0, 0.25
print('\nPart 2: expansion order versus beta, U = 2, t = 0.25, MU = -0.3757')
print('  beta*t   <n> CT-AUX     eq. (22)   sign')
for b in [4, 8, 16, 24, 32, 40]:
    p = f'fig3/beta{b}'
    o, e = result(p, 'order')
    print(f'  {b*t:5.1f}   {o:7.2f} +/- {e:4.2f}   {eq22(p, 1, b, U):7.2f}   {result(p, "Sign")[0]:.3f}')
print('\n  expansion order versus K at beta = 16')
print('  K     <n> CT-AUX     eq. (22)')
for K in [1, 5, 10, 20, 40]:
    p = f'fig3/K{K}'
    o, e = result(p, 'order')
    print(f'  {K:3d}   {o:7.2f} +/- {e:4.2f}   {eq22(p, K, 16, U):7.2f}')

# --- Part 3: average sign of the frustrated plaquette (Fig. 5)
print("\nPart 3: average sign at half filling, t'/t = 0.9, beta t = 10")
print('  U/t   sign             <n> CT-AUX   density')
for Uv in [3, 4, 5, 6, 7]:
    p = f'fig5/U{Uv}'
    s, se = result(p, 'Sign')
    o, _ = result(p, 'order')
    print(f'  {Uv}     {s:.3f} +/- {se:.3f}   {o:7.1f}     {signed(p, "density").mean():.3f}')

# --- Plots: the three panels compare to Figs. 2 (upper), 3 and 5 of Gull et al., EPL 82, 57003 (2008)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
blue, orange, aqua = '#257de0', '#f47230', '#00b894'
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))

a = ax[0]
for g, c, m, lab in [(G_onsite, blue, 'o', 'on-site'), (G_nn, orange, 's', 'nearest neighbor'),
                     (G_nnn, aqua, 'D', 'next-nearest neighbor')]:
    a.plot(tau, g, color=c, lw=2, marker=m, ms=5, markevery=10, label=lab)
a.set_xlabel(r'$\tau t$'); a.set_ylabel(r'$G_{rs}(\tau)$')
a.set_title(r'2$\times$2 DCA, $U/t=4$, $n=0.9$, $\beta t=2.5$', fontsize=10)
a.legend(frameon=False, fontsize=9)

a = ax[1]
betas = np.array([4, 8, 16, 24, 32, 40])
orders = [result(f'fig3/beta{b}', 'order') for b in betas]
a.errorbar(betas * t, [o for o, e in orders], [e for o, e in orders], color=blue, lw=2,
           marker='o', ms=6, label='CT-AUX, measured')
a.plot(betas * t, [eq22(f'fig3/beta{b}', 1, b, U) for b in betas], color=aqua, ls='',
       marker='x', ms=8, mew=2, label='eq. (22)')
a.set_xlabel(r'$\beta t$'); a.set_ylabel('expansion order'); a.set_ylim(bottom=0)
a.set_title(r'2$\times$2 DCA, $U=2$, $t=0.25$, $\mu=-0.3757$', fontsize=10)
a.legend(frameon=False, fontsize=9, loc='lower right')
ins = a.inset_axes([0.12, 0.55, 0.3, 0.3])
Ks = [1, 5, 10, 20, 40]
oK = [result(f'fig3/K{K}', 'order')[0] for K in Ks]
ins.plot(Ks, oK, color=blue, marker='o', ms=4, lw=1.5)
ins.plot(Ks, [eq22(f'fig3/K{K}', K, 16, U) for K in Ks], color=aqua, ls='', marker='x', ms=6)
ins.set_xlabel('K', fontsize=8, labelpad=1); ins.set_title(r'order vs K, $\beta t=4$', fontsize=8); ins.tick_params(labelsize=7)

a = ax[2]
Us = [3, 4, 5, 6, 7]
signs = [result(f'fig5/U{u}', 'Sign') for u in Us]
a.errorbar(Us, [s for s, e in signs], [e for s, e in signs], color=blue, lw=2, marker='o', ms=6)
a.set_ylim(0, 1.05); a.set_xlabel(r'$U/t$'); a.set_ylabel(r'$\langle$sign$\rangle$')
a.set_title(r"frustrated plaquette, $n=1$, $t'/t=0.9$, $\beta t=10$", fontsize=10)
for a in ax:
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig('ctaux_dca.png', dpi=150)
```

对上述运行（`SEED = 1`），其输出为：

```
Part 1: real-space G(tau), U/t = 4, n = 0.9, beta t = 2.5
  tau t   G_onsite     G_nn    G_nnn
   0.00    -0.5494   0.2088   0.0332
   0.50    -0.2361   0.0411   0.0995
   1.00    -0.1715   0.0018   0.0961
   1.50    -0.1720  -0.0220   0.0864
   2.00    -0.2296  -0.0656   0.0635
   2.50    -0.4506  -0.2088  -0.0332
  density per site: 0.9013, sign: 1.000

Part 2: expansion order versus beta, U = 2, t = 0.25, MU = -0.3757
  beta*t   <n> CT-AUX     eq. (22)   sign
    1.0     14.48 +/- 0.28     14.74   1.000
    2.0     29.02 +/- 0.42     28.95   1.000
    4.0     56.87 +/- 0.63     59.08   0.980
    6.0     87.11 +/- 0.69     85.75   0.970
    8.0    115.46 +/- 0.83    116.40   1.000
   10.0    144.59 +/- 0.91    143.40   0.990

  expansion order versus K at beta = 16
  K     <n> CT-AUX     eq. (22)
    1     58.08 +/- 0.64     58.31
    5     61.70 +/- 0.59     61.52
   10     66.66 +/- 0.62     67.05
   20     75.90 +/- 0.69     76.42
   40     96.97 +/- 0.72     96.86

Part 3: average sign at half filling, t'/t = 0.9, beta t = 10
  U/t   sign             <n> CT-AUX   density
  3     0.994 +/- 0.002      39.4     1.003
  4     0.932 +/- 0.008      55.3     1.007
  5     0.774 +/- 0.015      74.8     1.009
  6     0.491 +/- 0.019      94.9     1.007
  7     0.223 +/- 0.025     117.9     1.010
```

![2x2 DCA 团簇的 CT-AUX 结果：实空间格林函数、展开阶数随 beta t 和 K 的变化，以及受挫方格的平均符号随 U/t 的变化](/figs/dca01_ctaux.png)

与论文比较：

- **图 2（左图）。** 在位格林函数从 $G(0)=-(1-n/2)=-0.549$ 开始，到 $G(\beta)=-n/2=-0.451$ 结束。最近邻格林函数是反对称的，两端分别为 $\pm0.209$；次近邻格林函数在 $0.10$ 附近有一个宽的极大值。三条曲线都与论文图 2 上图中的曲线重合。
- **图 3（中图）。** 展开阶数随 $\beta$ 线性增长，在 $\beta t=10$ 处达到 $145$，与论文一致。由于一次扫描的计算量为 $\mathcal O(n^3)$，它随 $\beta^3$ 增长。叉号是用测得的密度和双占据计算的式 (22)；在每个温度下，以及在插图中对每个 $K$（图 1 插图），它们都与测得的展开阶数在误差范围内一致，而展开阶数随 $K$ 线性增长。在无受挫时符号保持在 $0.97$ 或以上。这些短时间运行在每个温度只有 200 次测量，在其误差范围内与论文报告的 $\langle\mathrm{sign}\rangle\gtrsim0.99$ 一致。
- **图 5（右图）。** 当两条对角线上都有 $t'/t=0.9$ 时，方格受到强烈的阻挫，半满时符号从 $U/t=3$ 时的 $0.994$ 降到 $U/t=7$ 时的 $0.223$。论文的 CT-AUX 曲线在 $U/t=3,4,5,6,7$ 处的符号为 $1.00$、$0.95$、$0.79$、$0.50$ 和 $0.19$，弱耦合算法的符号几乎相同。该图的图注没有给出填充数，但符号与填充有关：$\mu=0$ 时，密度随 $U$ 从 $0.79$ 增加到 $0.97$，$U/t=4$ 到 $7$ 处的符号高于论文的值，例如 $U/t=5$ 时约为 $0.86$，而不是 $0.79$。

由于这些是蒙特卡洛模拟，换用其他种子或机器得到的结果会在误差范围内有所不同。

### 总结与展望

CT-AUX 在连续虚时中求解 $2\times2$ DCA 团簇，并重现了论文中的团簇格林函数。它的展开阶数通过式 (22) 由 $K$、双占据和密度精确确定，并随 $\beta$ 线性增长。它在受挫方格上的符号问题随 $U$ 增强，与弱耦合展开的情况相同。

1. 图 2 下图给出八格点团簇 `Betts2D-8A` 在 $\beta=20$、$t=0.25$、$U=2$、$\mu=-0.3757$ 下的结果，论文中其平均矩阵大小为 $136$。用 `--dca.LATTICE=Betts2D-8A --dca.SITES=8 --BETA=20` 和较小的 `ctaux.SWEEPS` 运行 `parm_fig3`，比较展开阶数。在相同 $\beta$ 下，运行时间与四格点团簇相比如何？
2. 用 `--sc.ADJUST_MU=false --MU=0` 运行第 3 部分。每个 $U$ 对应的密度是多少？符号与半满时有何不同？在固定 $U/t=5$ 时，半满时的符号如何随 $\beta$ 变化？
3. 论文指出，较大的 $K$ 使辅助自旋更容易翻转，但会增大矩阵。在 $U/t=6$ 的受挫方格中，在固定运行时间下分别对 $K=1$ 和 $K=20$ 测量符号以及双占据的误差。哪个 $K$ 值效率更高？
4. 论文图 4 将贝特格子上 $\beta=32$、$U=3$ 的单格点 DMFT 的 CT-AUX 自能与精确对角化进行比较。`dca` 不支持贝特格子，但 [DMFT-06](../../dmft/dmft06) 用 CT-HYB 和 CT-INT 计算了同一基准。利用单格点团簇 `Betts2D-1A`，`dca` 和 `ctaux` 可以在正方格子上进行单格点 DMFT。由 `selfenergy_<n>` 计算该情形下的 $\mathrm{Im}\,\Sigma(i\omega_n)$，并将其低频行为与贝特格子的结果比较。
5. 在半满和更低温度下，用 `dca.AFM_SELFCONSISTENCY = true` 和种子场 `dca.H_INIT = 0.1` 运行第 1 部分。$2\times2$ 团簇在哪个 $\beta t$ 下出现反铁磁序？这与 [DMFT-09](../../dmft/dmft09) 中单格点 DMFT 的 Néel 温度相比如何？
