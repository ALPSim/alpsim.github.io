---
title: 动力学团簇近似
linkTitle: DCA
description: "dca 程序：Hubbard 模型的动力学团簇近似自洽循环。"
math: true
weight: 10
---

动力学团簇近似（DCA）把动力学平均场理论（DMFT）从单个格点推广到含 $N_c$ 个格点的团簇。它把布里渊区分成 $N_c$ 个小块，每块围绕一个团簇动量 $K$，并认为自能在每块内为常数：$\Sigma(k, i\omega_n) \approx \Sigma(K, i\omega_n)$。团簇内部的短程关联被精确处理，更长程的关联则按平均场处理。$N_c = 1$ 时 DCA 就是单格点 DMFT；随着 $N_c$ 增大，它趋于格点模型的精确解。

自洽循环的每次迭代：

1. 在每个小块上对格点格林函数做**粗粒化**：
   $$\bar G(K, i\omega_n) = \frac{N_c}{N} \sum_{\tilde k} \frac{1}{i\omega_n + \mu - \varepsilon_{K + \tilde k} - \Sigma(K, i\omega_n)}$$
   其中 $\tilde k$ 取遍该小块内的动量。
2. 求团簇的**库**：$\mathcal G_0(K, i\omega_n)^{-1} = \bar G(K, i\omega_n)^{-1} + \Sigma(K, i\omega_n)$。
3. 对 $\mathcal G_0$ 和相互作用 $U$ **求解团簇杂质问题**，得到团簇格林函数 $G(K, i\omega_n)$。
4. **更新自能**：$\Sigma(K, i\omega_n) = \mathcal G_0(K, i\omega_n)^{-1} - G(K, i\omega_n)^{-1}$。

当 $G$ 不再变化时，循环结束。

## `dca` 程序

`dca` 对具有最近邻跃迁 $t$ 和次近邻跃迁 $t'$ 的 Hubbard 型模型，在一维、二维和三维团簇上运行这一循环。色散关系为：

| 维数 | $\varepsilon_k$ |
| :-- | :-- |
| 1 | $-2t\cos k - 2t'\cos 2k$ |
| 2 | $-2t(\cos k_x + \cos k_y) - 4t'\cos k_x \cos k_y$ |
| 3 | $-2t(\cos k_x + \cos k_y + \cos k_z) - 4t'(\cos k_x \cos k_y + \cos k_y \cos k_z + \cos k_x \cos k_z)$ |

即 $t'$ 在一维中是沿链的次近邻跃迁，在二维中位于每个正方形的两条对角线上，在三维中位于面对角线上。`dca` 支持四种框架：

| 框架 | 参数 | 用途 |
| :-- | :-- | :-- |
| 正常态 | （默认） | 顺磁、非超导的解 |
| 反铁磁双倍原胞 | `dca.AFM_SELFCONSISTENCY = true` | Néel 序；需要二分团簇 |
| 电荷序双倍原胞 | `dca.CO_SELFCONSISTENCY = true` | 棋盘状电荷序；需要二分团簇 |
| 超导（Nambu 表象） | `sc.NAMBU = true` | d 波配对 |

`dca` 本身不包含杂质求解器：每次迭代时，它运行 `solver.SOLVER` 指定的求解器程序（见下文[杂质求解器](#杂质求解器)）。

{{< callout type="warning" >}}
**ALPS 3.1.0 中没有可供 `dca` 使用的团簇求解器。** ALPS 的杂质求解器（`hybridization`、`interaction`、`ct-hyb-segment`、`hirschfye`）是供 [`dmft`](../dmft) 程序使用的单格点求解器，尚未与 `dca` 一起测试过。您需要一个遵循下述接口的团簇求解器。CT-AUX 团簇求解器 `ctaux` 已加入 ALPS 的开发版，将随下一个版本发布。
{{< /callout >}}

## 团簇

团簇定义在 ALPS 源码 `src/apps/dmft/dca/libcluster/` 下的三个文件中：

- `cluster.xml`：二维 Betts 团簇，从 `Betts2D-1A`（单格点）经 `Betts2D-4A`、`Betts2D-8A`、… 到 `Betts2D-256A`。它还包含 `cluster3d.xml` 中的 `Betts3D` 和 `Kent3D` 团簇，以及其他文件中都没有的三维 `Fuchs3D` 团簇（从 `Fuchs3D-46B` 到 `Fuchs3D-1000B`）。
- `cluster1d.xml`：链，从 `Chain1D_1` 到 `Chain1D_16`。
- `cluster3d.xml`：三维团簇，从 `Betts3D-1A` 到 `Betts3D-36A`，以及从 `Kent3D-8A` 到 `Kent3D-102A`。

`dca.LATTICE` 是团簇名称，`dca.SITES` 是其格点数（名称中的数字），`dca.LATTICE_LIBRARY` 是文件路径。从源码安装时，这些文件位于安装目录的 `share/alps/dca` 中。通过 pip 安装的 `pyalps` 包不含这些文件；请从发布版本中下载所需的文件，例如：

```ShellSession
curl -LO https://raw.githubusercontent.com/ALPSim/ALPS/v3.1.0/src/apps/dmft/dca/libcluster/cluster.xml
```

## 参数文件

`dca` 读取 INI 格式的参数文件。下面的例子在 $\beta t = 10$ 下计算 4 格点 Betts 团簇。当 $t' = 0$ 时，对于像 `ctaux` 那样以粒子-空穴对称形式 $U(n_\uparrow n_\downarrow - (n_\uparrow + n_\downarrow)/2)$ 写出相互作用的求解器，`MU = 0` 即为半满：

```ini
BETA = 10
MU = 0
U = 4
t = 1
N = 1000
NMATSUBARA = 500
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_omega_in
dca.G0_OMEGA_OUTPUT = G0_omega_out
sc.MAX_IT = 20
solver.SOLVER = /path/to/your/cluster/solver
```

运行方式：

```ShellSession
dca parm.ini
```

任何参数也可以在命令行中给出，例如 `dca parm.ini --U=6`。`dca --help` 列出全部参数，`dca --citations` 列出需要引用的论文。

## 参数

### 模型与离散化

| **名称** | **说明** |
| :------- | :-------------- |
| BETA | 逆温度。 |
| MU | 化学势。 |
| U | 在位相互作用。`dca` 用它构造 $G$ 的高频尾部，求解器用它作为相互作用。 |
| V | 最近邻相互作用，用于 $G$ 的尾部（默认 0）。 |
| t | 最近邻跃迁。 |
| tprime | 次近邻跃迁（默认 0）。 |
| N | 虚时间点数。 |
| NMATSUBARA | 松原频率数。 |
| FLAVORS | 自旋或对角轨道的数目（默认 2）。 |

### 团簇与框架

| **名称** | **说明** |
| :------- | :-------------- |
| dca.LATTICE | 团簇名称，例如 `Betts2D-4A`。 |
| dca.LATTICE_LIBRARY | 团簇定义文件的路径。 |
| dca.SITES | 团簇的格点数。 |
| dca.L | 粗粒化时每个小块在每个方向上的格点动量数。必须为偶数（辛普森法则）。 |
| dca.AFM_SELFCONSISTENCY | 反铁磁双倍原胞（默认 false）。 |
| dca.H_INIT, dca.H | 交错磁场，分别只在第一次迭代中和在每次迭代中施加（默认 0）。 |
| dca.CO_SELFCONSISTENCY | 电荷序双倍原胞（默认 false）。 |
| dca.MU_STAG_INIT, dca.MU_STAG | 交错化学势，分别只在第一次迭代中和在每次迭代中施加（默认 0）。 |
| sc.NAMBU | 在 Nambu 空间中进行超导计算（默认 false）。 |
| dca.ETA1_INIT, dca.ETA2_INIT, dca.ETA1, dca.ETA2 | d 波配对场，分别只在第一次迭代中和在每次迭代中施加（默认 0）。 |

`_INIT` 场用于在开始时破缺对称性，第一次迭代后即关闭；因此若有序相得以保持，它就是自发的。它们只进入初始的 $G_0$，所以当 `dca.G0_OMEGA_INPUT` 已存在时会被忽略。

### 自洽循环

| **名称** | **说明** |
| :------- | :-------------- |
| dca.G0_OMEGA_INPUT | 初始 $\mathcal G_0$ 的文件。必需；若该文件不存在，`dca` 从 `dca.INITIAL_G0` 开始，并把这个初始 $\mathcal G_0$ 写入该文件。 |
| dca.G0_OMEGA_OUTPUT | 每次迭代后，`dca` 将供下一次迭代使用的 $\mathcal G_0$ 写入此文件。必需。 |
| dca.INITIAL_G0 | 没有输入文件时的初始 $\mathcal G_0$：`FREE`（粗粒化的无相互作用格点，默认）或 `ISOLATED`（孤立团簇）。 |
| sc.MAX_IT | 最大迭代次数（默认 1000）。 |
| sc.SELFCONSISTENCY_CONVERGENCE | 两次迭代间 $G$ 的变化小于此值时停止（默认 $10^{-10}$）。 |
| sc.ADJUST_MU, sc.TARGET_DENSITY | 每次迭代调整 MU 以达到目标密度（默认 false）。 |
| sc.SPIN_SYMMETRIZATION | 每次调用求解器后对自旋向上和向下取平均（默认 true）。 |
| sc.WRITE_ITERATIONS | 写出每次迭代的格林函数（默认 true）。 |

### 求解器

| **名称** | **说明** |
| :------- | :-------------- |
| solver.SOLVER | 启动杂质求解器的命令。它由 shell 执行，因此可以包含 MPI 启动器，例如 `mpirun -np 12 ctaux`。 |
| solver.INFILE_H5GF | `dca` 向求解器传递 $\mathcal G_0$ 的文件（默认 `alps_solver_in.h5gf`）。 |
| solver.OUTFILE_H5GF | 求解器返回 $G$ 的文件（默认 `alps_solver_out.h5gf`）。 |

## 杂质求解器

每次迭代中，`dca` 以 ALPS 格林函数 HDF5 格式把参数写入 `/parameters`、把 $\mathcal G_0(K, i\omega_n)$ 写入 `/G0`、把 $\mathcal G_0(K, \tau)$ 写入 `/G0_tau`，保存在 `solver.INFILE_H5GF` 中。然后它运行

```ShellSession
<solver.SOLVER> <parameter file> [--NAME=value ...] --MU=<mu>
```

参数文件和命令行参数与 `dca` 相同，`<mu>` 为当前的化学势。求解器必须把 $G(K, i\omega_n)$ 写入 `/G_omega`、把 $G(K, \tau)$ 写入 `/G_tau`，保存在 `solver.OUTFILE_H5GF` 中，网格与 $\mathcal G_0$ 相同。两个文件在每次迭代后都会被删除。

在使用真正的求解器之前，可以在 `U = 0` 下用一个返回 $G = \mathcal G_0$ 的替代求解器检查设置，这正是此时的精确解。`dca` 应在两次迭代后停止，自能为零：

```python
#!/usr/bin/env python3
# U = 0 时的替代求解器：返回 G = G0。需要 h5py。
import h5py

with h5py.File("alps_solver_in.h5gf", "r") as fin, h5py.File("alps_solver_out.h5gf", "w") as fout:
    fin.copy("G0", fout, "G_omega")
    fin.copy("G0_tau", fout, "G_tau")
```

## 输出

`dca` 在每次迭代中打印 $G$ 的变化，并说明它停止的原因：变化低于 `sc.SELFCONSISTENCY_CONVERGENCE`，或已完成 `sc.MAX_IT` 次迭代。通常的做法是运行固定次数的迭代，之后再根据输出判断收敛情况。在相变附近，循环收敛缓慢，所需的迭代次数比远离相变时多得多。

当 `sc.WRITE_ITERATIONS = true` 时，第 `n` 次迭代会写出文本文件 `G0_omega_n`、`G0_tau_n`、`G_omega_n`、`G_tau_n` 和 `selfenergy_n`，并把三个松原函数 $G$、$G_0$ 和 $\Sigma$ 写入 `Greens_n.h5`。松原函数已按自旋和团簇的点群对称化；`G_tau_n` 是求解器原样返回的 $G(\tau)$。

要继续计算，把 `dca.G0_OMEGA_INPUT` 设为上次的 `dca.G0_OMEGA_OUTPUT`，再次运行 `dca`。若文件是用不同的 `BETA`、`NMATSUBARA`、团簇或 `FLAVORS` 计算的，`dca` 会拒绝读取。若设 `sc.MAX_IT = 1` 并让输入和输出使用同一个文件，则每次调用 `dca` 都会接着上一次运行一次迭代，这样就可以在迭代之间改变求解器的参数，例如随机数种子。

{{< callout type="info" >}}
请在各自独立的目录中运行每个计算。若 `dca.G0_OMEGA_INPUT` 已存在，`dca` 会从它开始；即使在写出该文件后改变了 `U`、`MU` 等 `dca` 不检查的参数，也是如此。
{{< /callout >}}

## 参考文献

发表用 `dca` 得到的结果时，请引用[论文](../../../pubs/papers/)页面上的 ALPS 发布论文，以及[实现论文与算法论文](../../../pubs/refs/#dca)页面上为 `dca` 列出的论文。

- M. H. Hettler, A. N. Tahvildar-Zadeh, M. Jarrell, T. Pruschke and H. R. Krishnamurthy, Nonlocal dynamical correlations of strongly interacting electron systems, Phys. Rev. B 58, R7475 (1998).
- T. Maier, M. Jarrell, T. Pruschke and M. H. Hettler, Quantum cluster theories, Rev. Mod. Phys. 77, 1027 (2005).
- E. Gull, O. Parcollet, P. Werner and A. J. Millis, Momentum-sector-selective metal-insulator transition in the eight-site dynamical mean-field approximation to the Hubbard model in two dimensions, Phys. Rev. B 80, 245102 (2009).
- E. Gull, O. Parcollet and A. J. Millis, Superconductivity and the pseudogap in the two-dimensional Hubbard model, Phys. Rev. Lett. 110, 216405 (2013).
