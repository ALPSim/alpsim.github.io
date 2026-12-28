---
title: 随机级数展开（SSE）
description: "随机级数展开与 dirloop_sse 程序：用于自旋和玻色子模型的有向环量子蒙特卡洛方法。"
math: true
weight: 4
aliases:
  - /documentation/methods/qmc/sse_old/
---

随机级数展开（SSE）方法是一种有限温度 QMC 技术，它将量子系统的配分函数 $Z$ 展开为哈密顿量的幂级数。它最初被应用于海森堡模型 [^Sandvik99]，但可以很容易地推广到其他量子模型，例如玻色-Hubbard 模型。

量子模型的配分函数为：

$$
Z = \text{Tr}(e^{-\beta \mathcal{H}}),
$$

其中 $\beta = 1/(k_B T)$ 为逆温度，$\mathcal{H}$ 为哈密顿量。SSE 的核心思想是将指数算符 $e^{-\beta \mathcal{H}}$ 表示为泰勒级数：

$$
e^{-\beta \mathcal{H}} = \sum_{n=0}^\infty \frac{(-\beta)^n}{n!} \mathcal{H}^n.
$$

插入一组完备基矢 $\{|\alpha\rangle\}$ 后，配分函数可以改写为：

$$
Z = \sum_{\alpha} \sum_{n=0}^\infty \frac{(-\beta)^n}{n!} \langle \alpha | \mathcal{H}^n | \alpha \rangle.
$$

取决于温度，模拟中的 SSE 展开阶数永远不会超过某个有限阶数 $N$。于是 SSE 方法在 $N$ 阶处截断该展开级数，并对其中各项进行随机采样。哈密顿量 $\mathcal{H}$ 通常被分解为一系列基本相互作用项 $H_{i,j}$ 之和，例如海森堡模型中的键算符：

$$
\mathcal{H} = -\sum_{i,j} H_{i,j}.
$$

每一项 $H_{i,j}$ 作用在一对格点上，并可以在合适的基下表示。SSE 算法随后对由这些算符组成的序列构成的构型进行采样。

对于海森堡模型，键算符 $H_{i,j}$ 可以表示为：

$$
H_{i,j} = J \left( S_i^z S_j^z + \frac{1}{2} (S_i^+ S_j^- + S_i^- S_j^+) \right),
$$

其中 $S_i^z$ 是自旋算符的 $z$ 分量，$S_i^+$ 和 $S_i^-$ 分别是自旋升算符和降算符。第一项 $S_i^z S_j^z$ 表示相互作用的**对角部分**，第二项 $\frac{1}{2} (S_i^+ S_j^- + S_i^- S_j^+)$ 表示**非对角部分**。

### 对角与非对角矩阵元

#### 海森堡模型
在 SSE 框架中，海森堡哈密顿量用对角算符和非对角算符来表示。对于给定的基矢 $|\alpha\rangle$，键算符 $H_{i,j}$ 的矩阵元为：

1. **对角矩阵元**：
   它们对应于 $S_i^z S_j^z$ 项，由下式给出：
   $$
   \langle \alpha | S_i^z S_j^z | \alpha \rangle = S_i^z S_j^z,
   $$
   其中 $S_i^z$ 和 $S_j^z$ 是态 $|\alpha\rangle$ 中自旋的 $z$ 分量。

2. **非对角矩阵元**：
   它们对应于自旋翻转项 $S_i^+ S_j^-$ 和 $S_i^- S_j^+$。对于态 $|\alpha\rangle$，非对角矩阵元为：
   $$
   \langle \alpha | S_i^+ S_j^- | \alpha^{\prime} \rangle = \frac{1}{2} \delta_{\alpha, \alpha^{\prime} \text{ with } S_i^+ S_j^-},
   $$
   以及
   $$
   \langle \alpha | S_i^- S_j^+ | \alpha^{\prime} \rangle = \frac{1}{2} \delta_{\alpha, \alpha' \text{ with } S_i^- S_j^+},
   $$
   其中 $\alpha$ 和 $\alpha^{\prime}$ 是通过翻转格点 $i$ 和 $j$ 上的自旋得到的态。
   
#### 玻色-Hubbard 模型
玻色-Hubbard 模型描述晶格上具有在位相互作用和最近邻跃迁的玻色子。其哈密顿量为：

$$
H = -t \sum_{\langle i,j \rangle} (b_i^\dagger b_j + \text{h.c.}) + \frac{U}{2} \sum_i n_i (n_i - 1) - \mu \sum_i n_i,
$$

其中：
- $t$ 为跃迁幅度，
- $U$ 为在位相互作用强度，
- $\mu$ 为化学势，
- $b_i^\dagger$ 和 $b_i$ 为格点 $i$ 上的玻色产生算符和湮灭算符，
- $n_i = b_i^\dagger b_i$ 为粒子数算符，
- $\langle i,j \rangle$ 表示最近邻对。

玻色-Hubbard 哈密顿量 $\mathcal{H}$ 被分解为一组键算符 $H_{i,j}$（对应跃迁）和 $H_i$（对应在位相互作用）：
$$
H = -\sum_b H_b,
$$
其中 $b$ 标记键或格点。对于玻色-Hubbard 模型：
- 跃迁项：$H_{i,j} = t (b_i^\dagger b_j + b_j^\dagger b_i)$，
- 在位项：$H_i = \frac{U}{2} n_i (n_i - 1) - \mu n_i$。

### 基矢的插入

在 SSE 方法中，配分函数以基矢 $|\alpha\rangle$ 和算符序列的形式展开。SSE 展开中的一个典型构型包括：

1. 一个基矢 $|\alpha_0\rangle$（初始态）。
2. 作用在该态上的一个算符序列 $H_{i,j}$。

于是配分函数可以写为：

$$
Z = \sum_{\alpha_0} \sum_{n=0}^N \frac{(-\beta)^n}{n!} \sum_{\{H_{i,j}\}} \langle \alpha_0 | H_{i_1,j_1} H_{i_2,j_2} \cdots H_{i_n,j_n} | \alpha_0 \rangle,
$$

其中 $N$ 是展开阶数的截断，$\{H_{i,j}\}$ 表示由 $n$ 个算符组成的序列。算符的矩阵元在基矢中计算，并且算符序列必须满足末态与初态 $|\alpha_0\rangle$ 相同的条件。

### SSE 算法的步骤

1. **初始化**：从一个初始态 $|\alpha\rangle$ 和一个空的算符序列开始。
2. **算符插入**：提议在序列中插入或移除对角算符 $H_{i,j}$，并相应地更新态 $|\alpha\rangle$。
3. **对角更新**：确保算符序列与哈密顿量及基矢相容。
4. **环更新**：执行非局域更新以提高采样效率，通常采用针对自旋或其他玻色模型量身定制的团簇或环算法 [^Syljuasen02] [^pollet04] [^Alet05]。
5. **测量**：通过对采样构型求平均，计算能量、磁化强度和关联函数等物理量。

SSE 方法对海森堡模型特别有利，因为它在某些几何结构（例如二分晶格）上不存在符号问题，并且在低温区和高温区都能高效采样。它已被成功应用于研究广泛的现象，包括量子相变、自旋动力学以及玻色系统。


## `dirloop_sse` 程序 {#dirloop_sse}

`dirloop_sse` 实现了采用有向环更新 [^Syljuasen02] 的 SSE，使用 Alet、Wessel 和 Troyer 的广义形式 [^Alet05]，可处理晶格库中任意晶格上的以下模型：

- 任意自旋 $S$ 的量子自旋模型，可含交换各向异性、单离子各向异性和纵向磁场；
- 软核玻色子模型，例如玻色-哈伯德模型，占据数有上限 `Nmax`。

它不支持横场之类的非对角格点项（会打印 "Offdiagonal site terms are not implemented in this SSE code" 并停止），也不支持使量子数改变 2 或更多的键项，例如对跃迁。对这些情形，以及在 SSE 表示中使用环团簇更新，请使用 [`loop`](../loop/) 并设置 `ALGORITHM = "loop; sse"`。存在符号问题的模型（例如阻挫磁体）也能运行，但在低温下结果不再可靠。

### 示例

$T = 0.5$ 下 6 个格点的玻色-哈伯德链：

```python
import pyalps

parms = [{
    "LATTICE": "chain lattice",
    "L": 6,
    "MODEL": "boson Hubbard",
    "Nmax": 2,
    "t": 1,
    "U": 4,
    "mu": 1,
    "T": 0.5,
    "SWEEPS": 100000,
    "THERMALIZATION": 5000,
}]

input_file = pyalps.writeInputFiles("bh", parms)
pyalps.runApplication("dirloop_sse", input_file)

data = pyalps.loadMeasurements(pyalps.getResultFiles(prefix="bh"),
                               ["Energy Density", "Density"])
for d in data[0]:
    v = d.y[0]
    print(f"{d.props['observable']:15s} {v.mean:.5f} +/- {v.error:.5f}")
```

```text
Energy Density  -1.82453 +/- 0.00239
Density         0.97249 +/- 0.00049
```

同一模型的精确对角化给出 $-1.82433$ 和 $0.97347$；蒙特卡洛的结果每次运行都会在误差棒范围内变化。从命令行运行时，把参数写入文件，用 `parameter2xml` 转换，再像其他 QMC 程序一样对 `.in.xml` 文件运行 `dirloop_sse`。`dirloop_sse --citations` 列出应引用的论文。

### 参数

除了晶格、模型及其参数（见[通用参数](../../../intro/parameters/)）之外：

| **名称** | **默认值** | **说明** |
| :------- | :--------- | :------- |
| T | | 温度。也可以给出 `BETA`。 |
| SWEEPS | | 热化之后的蒙特卡洛扫描数。 |
| THERMALIZATION | SWEEPS/10 | 热化扫描数。 |
| SKIP | 1 | 两次测量之间的扫描数。 |
| NUMBER_OF_WORMS_PER_SWEEP | 自动调整 | 每次扫描的有向环数目。默认在热化期间确定并打印；给出数值则固定该值。 |
| EPSILON | 0 | 加到每个相互作用对角能量上的常数。较小的正值（例如自旋 $S$ 取 $S/2$）以运行时间为代价降低反弹概率。对阻挫模型，某些取值可能使算法不遍历。 |
| WHICH_LOOP_TYPE | `minbounce` | 顶点处的散射概率：`minbounce`（Alet、Wessel 和 Troyer）、`heatbath`（Sandvik）或 `locopt`（Pollet 等）。 |
| NO_WORMWEIGHT | false | 把蠕虫的矩阵元设为 1，而不是其在当前构型中的值。 |
| INITIAL_CUTOFF | 10 | 算符串的初始长度。展开阶数接近它时会增长，热化期间和热化之后都是如此。 |
| WORM_ABORT | 0 | 若不为零，长度超过算符串长度 `WORM_ABORT` 倍的环会被放弃。这会关闭格林函数的测量。 |
| RESTRICT_MEASUREMENTS[N], RESTRICT_MEASUREMENTS[Sz] | | 只在具有该粒子数或磁化的构型中测量。模拟仍是巨正则的，因此需调节 `mu` 或 `h` 使这些构型被抽样到。 |
| MEASURE[Green Function] | false | 由环测量等时格林函数 $\langle b^\dagger_i b_j \rangle$（或 $\langle S^+_i S^-_j \rangle$），对所有距离，或给出 `INITIAL_SITE` 时从该格点出发。 |
| MEASURE[Correlations], MEASURE[Structure Factor], MEASURE[Local Density], ... | false | ALPS 各 QMC 程序共有的其他测量，以及[自定义测量](../../../intro/measuredef/)。 |

### 测量

| **观测量** | **说明** |
| :--------- | :------- |
| Energy, Energy Density | 总能量和每格点能量。 |
| Kinetic Energy, Kinetic Energy Density | 能量的非对角部分。 |
| Stiffness | 由缠绕数得到的刚度（对玻色子即超流密度）。 |
| n, n^2, n^3 | 展开中算符数目的各阶矩。 |
| Magnetization, Magnetization Density, \|Magnetization\|, ^2, ^4 | 自旋模型：均匀磁化的 $z$ 分量及其各阶矩。 |
| Susceptibility | 自旋模型：每格点均匀磁化率 $\beta \langle M^2 \rangle / N$。与 `loop` 一样，不减去 $\langle M \rangle^2$。 |
| Staggered Magnetization, ... | 二分晶格上的自旋模型：交错磁化的相应量。 |
| Density, Density^2 | 玻色子模型：粒子密度及其平方。 |
| Checkerboard Charge Order, ^2, ^4 | 二分晶格上的玻色子模型：交错密度。 |
| Green's Function | 需 `MEASURE[Green Function]`。 |

## 参考文献

发表用 `dirloop_sse` 得到的结果时，请引用[论文](../../../pubs/papers/)页面上的 ALPS 发布论文，以及[实现论文与算法论文](../../../pubs/refs/#dirloop_sse)页面上为 `dirloop_sse` 列出的论文。正文中引用的论文如下：

[^Sandvik99]: Sandvik, A. W., "Stochastic Series Expansion Method with Operator-Loop Update", *Physical Review B*, 59, R14157-R14160 (1999).
[^Syljuasen02]: Syljuåsen, O. F. and Sandvik, A. W., "Quantum Monte Carlo with Directed Loops", *Physical Review E*, 66, 046701 (2002).
[^pollet04]: Pollet, L., et al., "Optimal Monte Carlo Updating", *Physical Review E*, 70, 056705 (2004).
[^Alet05]: Alet, F., et al., "Generalized Directed Loop Method for Quantum Monte Carlo Simulations", *Physical Review E*, 71, 036706 (2005).
