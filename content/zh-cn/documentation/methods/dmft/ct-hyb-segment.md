---
title: CT-HYB 片段求解器
linkTitle: CT-HYB-SEGMENT
description: "ct-hyb-segment 程序：片段表示下的连续时间杂化展开杂质求解器。"
math: true
weight: 20
---

`ct-hyb-segment` 用连续时间量子蒙特卡洛方法求解量子杂质问题，对杂质与热库之间的杂化 $\Delta$ 进行展开。杂质有 `FLAVORS` 个自旋轨道，具有密度-密度相互作用

$$H_\text{loc} = -\sum_i \mu_i n_i + \frac12 \sum_{i \ne j} U_{ij} n_i n_j ,$$

每个味（flavor）有自己的杂化函数 $\Delta_i(\tau)$，它描述热库。由于 $H_\text{loc}$ 与所有 $n_i$ 对易，一个构型就是轨道被占据的虚时区间（片段）的集合，局域部分的权重由片段的长度和重叠计算。因此该求解器速度快，在展开阶数保持较小的强耦合和低温下尤其高效。

求解器测量格林函数 $G(\tau)$，并默认用改进估计量测量 $G(i\omega_n)$ 和自能 $\Sigma(i\omega_n)$。它还可以测量勒让德系数、密度-密度关联函数、扇区统计和两粒子格林函数，并支持推迟（频率依赖）相互作用。

它不能处理密度-密度型以外的相互作用（自旋翻转和对跃迁），也不能处理非对角的杂化函数。`ct-hyb-segment` 是 Hafermann、Werner 和 Gull 所描述的实现，与 [`dmft`](../dmft) 程序的 `hybridization` 求解器源自同一代码。

## 示例

两个位于 $\varepsilon = \pm 1$ 的热库能级、各以 $V = 0.5$ 耦合的安德森杂质，有

$$\Delta(\tau) = -\sum_k V_k^2 \frac{e^{-\varepsilon_k \tau}}{1 + e^{-\beta\varepsilon_k}}.$$

下面的脚本为两个自旋列出 $\Delta(\tau)$，并在 $U = 2$、$\beta = 10$、稍偏离半满的条件下运行求解器 30 秒：

```python
import numpy as np
import pyalps.cthyb_segment

# 位于 -1 和 1 的两个热库能级，各以 V = 0.5 耦合
beta, N = 10.0, 1000
eps, V = np.array([-1.0, 1.0]), np.array([0.5, 0.5])

# N+1 个点上的 Delta(tau) = -sum_k V_k^2 exp(-eps_k tau) / (1 + exp(-beta eps_k))
tau = np.linspace(0, beta, N + 1)
delta = -(V**2 * np.exp(-np.outer(tau, eps)) / (1 + np.exp(-beta * eps))).sum(axis=1)

# 每行：索引、味 0（自旋向上）的 Delta、味 1（自旋向下）的 Delta
np.savetxt("delta.dat", np.column_stack([np.arange(N + 1), delta, delta]),
           fmt=["%d", "%.15e", "%.15e"])

pyalps.cthyb_segment.solve({
    "BETA": beta,
    "U": 2.0,
    "MU": 0.5,                    # 相对于半满：能级位于 -(MU + U/2)
    "FLAVORS": 2,
    "N": N,
    "NMATSUBARA": 50,
    "MAX_TIME": 30,
    "cthyb.DELTA": "delta.dat",
    "cthyb.N_MEAS": 10,
    "cthyb.SWEEPS": 10**9,        # 由 MAX_TIME 停止
    "cthyb.THERMALIZATION": 10000,
    "cthyb.TEXT_OUTPUT": True,
    "BASENAME": "anderson",
})
```

求解器打印它所用的相互作用矩阵和化学势、读入的杂化函数以及参数。结果写入 `anderson.out.h5`，以及工作目录中的文本文件。打印密度和自能在最低松原频率处的值：

```python
import numpy as np

print(open("observables.dat").read().strip())
w, *S = np.loadtxt("Sw.dat")[0]
print(f"Sigma(i omega_0) = {S[0]:.3f} {S[1]:+.3f}i")
```

```text
n0=0.549044;
n1=0.547448;
Sigma(i omega_0) = 1.646 -0.561i
```

该模型有六个轨道（杂质和两个热库能级，各有两个自旋），因此也可以精确求解：$\langle n \rangle = 0.5484$，$\Sigma(i\omega_0) = 1.646 - 0.558i$。蒙特卡洛的结果每次运行都会在统计误差范围内有所不同。

### 从命令行运行

`ct-hyb-segment` 读取 INI 格式的参数文件，命令行上的参数会覆盖文件中的值：

```ini
BETA = 10
U = 2
MU = 0.5
FLAVORS = 2
N = 1000
NMATSUBARA = 50
MAX_TIME = 30
cthyb.DELTA = "delta.dat"
cthyb.N_MEAS = 10
cthyb.SWEEPS = 1000000000
cthyb.THERMALIZATION = 10000
```

```ShellSession
ct-hyb-segment parm.ini
ct-hyb-segment parm.ini MU=0
```

结果写入 `sim.h5`。`ct-hyb-segment --help` 列出所有参数，`ct-hyb-segment --citations` 列出应引用的论文。另一种形式 `ct-hyb-segment input.h5 output.h5` 从 `input.h5` 的 `/parameters` 读取参数；`dmft` 程序就是这样调用它的。当 ALPS 以 MPI 构建时，每个进程运行自己的马尔可夫链，最后合并结果。

### 在 DMFT 计算中使用

[`dmft`](../dmft) 程序通过 `SOLVER = ct-hyb-segment` 使用这个求解器。参数按 `hybridization` 求解器的方式给出（`SWEEPS`、`THERMALIZATION`、`N_MEAS`、`MU` 等）：`dmft` 会转换它们，包括 `MU` 和一次扫描的不同含义，并把循环的相互作用矩阵和轨道能量传给求解器。在 Python 中，`pyalps.cthyb_segment_compat.solve` 对为 `pyalps.cthyb` 编写的参数做同样的转换；设置环境变量 `ALPS_CTHYB_SOLVER=ct-hyb-segment` 时，`hybridization` 和 `dmft` 教程会使用这个求解器运行。

## 输入

### 杂化函数

`cthyb.DELTA` 指定一个文件，其中包含每个味在 $N + 1$ 个点 $\tau_n = n\beta/N$（$n = 0, \ldots, N$）上的 $\Delta_i(\tau)$。文本文件中每行为一个标签（索引或 $\tau$，不会被使用）和每个味的一个值。设置 `cthyb.DELTA_IN_HDF5 = true` 时文件为 HDF5 格式，包含一个由 `FLAVORS`$\times(N+1)$ 个值按味依次排列的数组 `/Delta`，或者每个味一个数组 `/Delta_i`。

$\Delta(\tau)$ 必须处处为负，否则求解器会停止。轨道能量和双重计数项不应放入 $\Delta$，请通过 `MU` 或 `MU_VECTOR` 给出。当 $\Delta(\tau)$ 小到机器精度量级时，例如在深度绝缘相或完全占据的轨道中，结果会变得噪声很大。

### 相互作用

没有 `U_MATRIX` 时，求解器由 `U`、`Uprime` 和 `cthyb.J` 构造 $U_{ij}$，味的顺序为 $1\!\uparrow, 1\!\downarrow, 2\!\uparrow, 2\!\downarrow, \ldots$（因此 `FLAVORS` 必须为偶数）：

| 味对 | $U_{ij}$ |
| :-- | :-- |
| 同一轨道，相反自旋 | `U` |
| 不同轨道，相反自旋 | `Uprime` |
| 不同轨道，相同自旋 | `Uprime` − `cthyb.J` |

`Uprime` 和 `cthyb.J` 默认为 0。例如 `U = 4`、`Uprime = 3.6`、`cthyb.J = 0.2`、`FLAVORS = 4` 给出

```text
0 4 3.4 3.6
4 0 3.6 3.4
3.4 3.6 0 4
3.6 3.4 4 0
```

其他任何密度-密度相互作用都可以完整给出：`U_MATRIX` 指定一个逐行写出 `FLAVORS`$\times$`FLAVORS` 矩阵的文本文件，或者在 `UMATRIX_IN_HDF5 = true` 时指定一个含数组 `/Umatrix` 的 HDF5 文件。

### 化学势

`MU` 从单轨道的半满算起：求解器对所有味使用 $\mu_i = $ `MU` $+ U/2$，因此对两个自旋的单轨道，`MU = 0` 即半满。多轨道时，半满位于 $\mu_i = \frac12 \sum_j U_{ij}$，对上面的矩阵为 5.5，因此那里应取 `MU = 3.5`。`MU` 需要 `U`。

`MU_VECTOR` 直接给出轨道能量 $\mu_i$，不做平移：每个味一个值的文本文件，或者在 `MU_IN_HDF5 = true` 时含数组 `/MUvector` 的 HDF5 文件。与 `U_MATRIX` 一起使用时、以及用于晶体场和双重计数项时，请使用它。

### 推迟相互作用

`cthyb.RET_INT_K` 指定一个文件，在 $N + 1$ 个点上给出两次积分的推迟相互作用 $K(\tau)$ 及其导数 $K'(\tau)$：三列，分别为标签、$K$ 和 $K'$；或在 `cthyb.K_IN_HDF5 = true` 时给出数组 `/Ret_int_K` 和 `/Ret_int_Kp`。$K$ 对所有味相同，为正，并在 $\tau = 0$ 和 $\beta$ 处为零。求解器对 $i \ne j$ 作平移 $U_{ij} \to U_{ij} - 2K'(0^+)$，以及 $\mu_i \to \mu_i + K'(0^+)$，并打印有效值。该方法由 Werner 和 Millis 描述。

## 参数

### 必需参数

| **名称** | **说明** |
| :------- | :------- |
| BETA | 逆温度。 |
| FLAVORS | 自旋轨道数。 |
| N | 虚时区间数；$\Delta$、$K$ 和 $G(\tau)$ 有 $N + 1$ 个点。 |
| U 或 U_MATRIX | 相互作用（见[相互作用](#相互作用)）。 |
| MU 或 MU_VECTOR | 化学势（见[化学势](#化学势)）。 |
| cthyb.DELTA | 杂化函数文件。 |
| cthyb.SWEEPS | 热化之后的更新次数。通常设得很大，由 `MAX_TIME` 停止。 |
| cthyb.THERMALIZATION | 热化的更新次数。 |
| cthyb.N_MEAS | 两次测量之间的更新次数。 |
| MAX_TIME | 运行时间（秒）。 |

这里一次扫描就是一次更新。这与 `hybridization` 求解器不同，在那里一次扫描是 `N_MEAS` 次更新。

### 模型与输入文件

| **名称** | **默认值** | **说明** |
| :------- | :--------- | :------- |
| Uprime | 0 | 不同轨道之间的相互作用。 |
| cthyb.J | 0 | 密度-密度相互作用的洪德耦合。 |
| UMATRIX_IN_HDF5, MU_IN_HDF5 | false | `U_MATRIX` 或 `MU_VECTOR` 是 HDF5 文件。 |
| cthyb.DELTA_IN_HDF5 | false | `cthyb.DELTA` 是 HDF5 文件。 |
| cthyb.RET_INT_K, cthyb.K_IN_HDF5 | | 推迟相互作用文件，以及它是否为 HDF5。 |
| SEED | 42 | 随机数种子。 |

### 测量

| **名称** | **默认值** | **说明** |
| :------- | :--------- | :------- |
| NMATSUBARA | 40 | $G(i\omega_n)$ 和 $\Sigma(i\omega_n)$ 的松原频率数。 |
| cthyb.MEASURE_freq | true | 测量 $G(i\omega_n)$、$F(i\omega_n)$ 和 $\Sigma = F/G$。 |
| cthyb.MEASURE_legendre, cthyb.N_LEGENDRE | false, 0 | 用勒让德系数测量 $G$，可滤除噪声。 |
| cthyb.MEASURE_nn | false | 等时密度-密度关联 $\langle n_i n_j \rangle$。 |
| cthyb.MEASURE_nnt, cthyb.N_nn | false, 0 | `cthyb.N_nn` + 1 个点上的 $\langle n_i(\tau) n_j(0) \rangle$。 |
| cthyb.MEASURE_nnw, cthyb.N_W | false, 0 | 同上，在玻色松原频率上。 |
| cthyb.MEASURE_sector_statistics | false | 杂质各占据态的概率。 |
| cthyb.MEASURE_g2w, cthyb.MEASURE_h2w, cthyb.N_w2, cthyb.N_W | false | 费米和玻色频率上的两粒子格林函数。 |
| cthyb.COMPUTE_VERTEX | false | 由两粒子函数计算顶点。 |
| cthyb.N_HISTOGRAM_ORDERS | 200 | 展开阶数直方图的长度。 |
| cthyb.TEXT_OUTPUT | false | 同时写出文本文件。 |
| VERBOSE | false | 打印更多信息。 |

## 输出

HDF5 输出文件（从 Python 为 `BASENAME.out.h5`，从命令行为 `sim.h5` 或指定的文件）包含

| **路径** | **内容** |
| :------- | :------- |
| `/G_tau/i/mean/value` | $N + 1$ 个点上的 $G_i(\tau)$；端点为 $-(1 - n_i)$ 和 $-n_i$。 |
| `/G_omega/i/mean/value`, `/S_omega/i/mean/value`, `/F_omega/i/mean/value` | $G_i(i\omega_n)$、$\Sigma_i(i\omega_n)$ 和 $F_i(i\omega_n)$ 的实部和虚部。 |
| `/G_l_tau`, `/G_l_omega`, `/S_l_omega`, ... | 设置 `cthyb.MEASURE_legendre` 时，由勒让德系数得到的相同量。 |
| `/simulation/results/` | 带误差棒的蒙特卡洛观测量：`density_i`、`order_i`、`Sign`、`g_i` 等。 |

在 `cthyb.MEASURE_freq`（默认）下，总会写出文本文件 `Gw.dat`、`Fw.dat` 和 `Sw.dat`，每行对应一个频率：$\omega_n$，然后是每个味的实部和虚部。设置 `cthyb.TEXT_OUTPUT` 时，求解器还会写出 `Gt.dat`（$G(\tau)$）、`observables.dat`（密度）、`orders.dat`（展开阶数直方图）和 `simulation.dat`（符号、每个味的平均展开阶数和接受率），以及其他测量的文本文件。

## 检查

- **符号**（结果中的 `Sign`，`simulation.dat` 中的 "average sign"）对于对角杂化函数和密度-密度相互作用为 1。
- **展开阶数**决定计算量。它随 $\beta$ 和杂化增大，随 $U$ 减小；`N_HISTOGRAM_ORDERS` 必须大于出现的最大阶数。
- **$\Sigma(i\omega_n)$ 在高频处噪声大**，即使使用改进估计量也是如此。在 DMFT 循环中，用高频展开替换其尾部，或使用勒让德测量。
- **误差棒。** 运行足够长的时间，使 `/simulation/results` 中 `density_i` 和 $G(\tau)$ 的误差棒相比所研究的效应足够小。

## 引用

请引用 Werner 等人关于杂化展开的论文、Gull 等人的综述，以及 Hafermann、Werner 和 Gull 关于实现的论文。`ct-hyb-segment --citations` 列出完整列表，该列表也在[引用页面](../../../pubs/refs/)上。

## 参考文献

- P. Werner, A. Comanac, L. de' Medici, M. Troyer and A. J. Millis, Continuous-time solver for quantum impurity models, Phys. Rev. Lett. 97, 076405 (2006).
- P. Werner and A. J. Millis, Hybridization expansion impurity solver: General formulation and application to Kondo lattice and two-orbital models, Phys. Rev. B 74, 155107 (2006).
- P. Werner and A. J. Millis, Dynamical screening in correlated electron materials, Phys. Rev. Lett. 104, 146401 (2010).
- E. Gull, A. J. Millis, A. I. Lichtenstein, A. N. Rubtsov, M. Troyer and P. Werner, Continuous-time Monte Carlo methods for quantum impurity models, Rev. Mod. Phys. 83, 349 (2011).
- H. Hafermann, P. Werner and E. Gull, Efficient implementation of the continuous-time hybridization expansion quantum impurity solver, Comput. Phys. Commun. 184, 1280 (2013).
