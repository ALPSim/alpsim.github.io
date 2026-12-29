---
title: 环算法
linkTitle: Loop
description: "loop 程序：在路径积分或 SSE 表示下，用于量子自旋模型的多团簇量子蒙特卡洛方法。"
math: true
weight: 3
---

`loop` 用环（多团簇）算法在有限温度下模拟量子自旋系统。一个构型是虚时中的世界线构型，可以用连续虚时（路径积分表示）或算符串（随机级数展开，SSE）表示。

在每个蒙特卡洛步中，`loop` 根据相互作用在世界线上放置图元，把构型划分成若干个环，然后独立决定是否翻转每个环。无纵场时，翻转概率为 $1/2$。有纵场时，翻转概率为 $(1 + \tanh(\beta w))/2$，其中 $\beta$ 是逆温度，$w$ 是代码中使用的带符号的团簇权重。

大的环能全局地改变构型，因此即使在临界点附近自关联时间也很短；改进估计量则利用环的大小以较小的方差测量关联函数和磁化率。

`loop` 可以处理[晶格库](../../../intro/latticehowtos/)中任意晶格上任意自旋 $S$ 的自旋模型，包括

- 两个自旋之间的 XXZ 交换：海森堡、XY 和伊辛耦合，铁磁或反铁磁；
- $S > 1/2$ 时的单离子各向异性 $D (S^z_i)^2$；
- 横场 $\Gamma S^x_i$；
- 纵场 $h S^z_i$（仅路径积分表示）。

具有伊辛型（易轴）各向异性的模型可以高效模拟，因为算法能够把成对的世界线冻结在一起。阻挫模型也能运行，但存在符号问题，`loop` 会打印 `WARNING: model is classically frustrated` 或 `WARNING: model has negative signs`。对于玻色子，或含有 `loop` 不支持的项的自旋模型，请使用 [`dirloop_sse`](../sse/#dirloop_sse) 或 [`worm`](../worm/)。`loop` 是 Todo 和 Kato 的 ALPS/looper 代码，随 pip 的 `pyalps` 一起安装。

## 示例

下面的脚本在 $T = 0.5$ 下对 10 个格点的自旋 1/2 海森堡链在两种表示中各运行一次，并打印每格点能量和均匀磁化率：

```python
import pyalps

# T = 0.5 下 10 个格点的自旋 1/2 海森堡链，两种表示各一次
parms = []
for algorithm in ["loop", "loop; sse"]:
    parms.append({
        "LATTICE": "chain lattice",
        "L": 10,
        "MODEL": "spin",
        "local_S": 0.5,
        "J": 1,
        "T": 0.5,
        "ALGORITHM": algorithm,
        "SWEEPS": 200000,
        "THERMALIZATION": 10000,
    })

input_file = pyalps.writeInputFiles("chain", parms)
pyalps.runApplication("loop", input_file)

data = pyalps.loadMeasurements(pyalps.getResultFiles(prefix="chain"),
                               ["Energy Density", "Susceptibility"])
for task in data:
    for d in task:
        v = d.y[0]
        print(f"{d.props['ALGORITHM']:10s} {d.props['observable']:15s} {v.mean:.5f} +/- {v.error:.5f}")
```

在调度器的进度信息之后，它打印

```text
loop; sse  Energy Density  -0.34226 +/- 0.00067
loop; sse  Susceptibility  0.14366 +/- 0.00024
loop       Energy Density  -0.34173 +/- 0.00080
loop       Susceptibility  0.14398 +/- 0.00026
```

同一条链的精确对角化给出 $-0.34177$ 和 $0.14387$。蒙特卡洛的结果每次运行都会在误差棒范围内变化。

### 从命令行运行

用参数文件 `parm` 进行同样的模拟：

```ini
LATTICE = "chain lattice"
L = 10
MODEL = "spin"
local_S = 1/2
J = 1
T = 0.5
SWEEPS = 200000
THERMALIZATION = 10000
{ ALGORITHM = "loop" }
{ ALGORITHM = "loop; sse" }
```

```ShellSession
parameter2xml parm
loop parm.in.xml
```

每个 `{ }` 块是一个任务。结果在 `parm.task1.out.h5`、`parm.task2.out.h5`、... 中，可以像上面那样用 `pyalps.loadMeasurements` 读取。`loop --help` 列出调度器的选项，例如 `--time-limit` 和 `--mpi`；`loop --citations` 列出应引用的论文。教程 [MC-02](../../../../tutorials/mcs/mc02/) 和 [MC-08](../../../../tutorials/mcs/mc08/) 使用 `loop`。

## 算法

`ALGORITHM` 选择表示，并可选择副本交换：

| `ALGORITHM` | 表示 |
| :-- | :-- |
| `loop` 或 `loop; path integral` | 连续虚时的路径积分（默认）。 |
| `loop; sse` | 随机级数展开。不支持纵场。 |
| `loop; exchange`, `loop; path integral; exchange`, `loop; sse; exchange` | 同上，并在温度之间进行副本交换。 |

两种表示对同一分布抽样，在误差棒范围内给出相同的结果；哪种更高效取决于模型。`loop; sse` 在 [SSE 表示](../sse/)中使用环团簇更新；[`dirloop_sse`](../sse/#dirloop_sse) 程序在同一表示中使用有向环，并且也能处理玻色子。

### 副本交换

使用 `exchange` 时，`loop` 在每个温度上运行一个副本，并在相邻温度之间交换构型。请给出一组温度来代替 `T`：

| **名称** | **说明** |
| :------- | :------- |
| T_MIN, T_MAX, NUM_REPLICAS | 在 $T$ 上等间隔的 `NUM_REPLICAS` 个温度。 |
| BETA_MIN, BETA_MAX, NUM_REPLICAS | 在 $\beta$ 上等间隔的温度。 |
| TEMPERATURE_SET, INVERSE_TEMPERATURE_SET | 以空格分隔的显式列表：`"0.5 1 1.5 2"`。逗号或方括号无法被正确读取。 |
| EXCHANGE_INTERVAL | 两次交换尝试之间的扫描数（默认 1）。 |
| OPTIMIZE_TEMPERATURE | 在热化期间优化温度组（默认 false）。 |

每个温度的结果写入单独的文件 `*.replica1.h5`、`*.replica2.h5`、...，除下面的观测量外，还包含 `EXMC: Temperature` 和 `EXMC: Acceptance Rate`（与下一个温度交换的接受率）。

## 参数

除了晶格、模型及其参数（见[通用参数](../../../intro/parameters/)）之外：

| **名称** | **默认值** | **说明** |
| :------- | :--------- | :------- |
| T | | 温度。也可以给出 `BETA`。 |
| ALGORITHM | `loop` | 见[算法](#算法)。 |
| SWEEPS | 65536 | 热化之后的蒙特卡洛步数。 |
| THERMALIZATION | SWEEPS/8 | 热化的蒙特卡洛步数。 |
| MEASURE[Correlations] | false | 测量自旋关联 $\langle S^z_i S^z_j \rangle$。 |
| INITIAL_SITE | | 在 `MEASURE[Correlations]` 时，只测量与该格点的关联；否则测量所有格点对。 |
| MEASURE[Structure Factor] | false | 在晶格的所有动量上测量静态结构因子 $S(k)$。 |
| T_START_n, T_DURATION_n | | 热化期间的温度退火：在第 `n` 个块（从 0 开始）中，温度在 `T_DURATION_n` 步内从 `T_START_n` 线性变到下一个块的起始温度，最后一个块则变到 `T`。各段时长之和不得超过 `THERMALIZATION`。 |
| DISABLE_IMPROVED_ESTIMATOR | false | 使用普通估计量。有纵场时自动如此。 |
| FORCE_SCATTER | 0 | 散射图的最小概率，可帮助阻挫模型的遍历性。 |
| USE_SITE_INDICES_AS_TYPES, USE_BOND_INDICES_AS_TYPES | false | 给每个格点（键）一个独立的类型，以便在模型中逐格点（逐键）设置耦合。 |
| LOOPER_DEBUG[MODEL OUTPUT] | | 在模拟之前打印耦合常数：输出到标准输出，值为 `cerr` 时输出到标准错误。 |

`loop` 不测量格林函数：设置 `MEASURE[Green Function] = true` 时会报错停止。格林函数请使用 [`dirloop_sse`](../sse/#dirloop_sse)。

## 测量

| **观测量** | **说明** |
| :--------- | :------- |
| Energy, Energy Density, Energy^2 | 总能量、每格点能量及其平方。 |
| Specific Heat | 每格点比热。 |
| Magnetization, Magnetization Density, ^2, ^4 | 均匀磁化 $M = \sum_i S^z_i$、每格点的值及其各阶矩。 |
| Susceptibility | 每格点均匀磁化率 $\beta \langle \bar{M}^2 \rangle / N$，其中 $\bar{M} = \beta^{-1} \int_0^\beta M(\tau) d\tau$ 是均匀磁化的虚时平均值。 |
| Binder Ratio of Magnetization | $\langle M^2 \rangle^2 / \langle M^4 \rangle$。 |
| Staggered Magnetization, ..., Staggered Susceptibility | 交错磁化的相应量。仅限二分晶格。 |
| Generalized ... | 广义磁化的相应量（见下）。仅在使用改进估计量时。 |
| Stiffness | 由缠绕数得到的自旋刚度。 |
| Spin Correlations, Staggered Spin Correlations | 以格点对标记的 $\langle S^z_i S^z_j \rangle$，需 `MEASURE[Correlations]`。 |
| Spin Structure Factor | 以 $k$ 标记的 $S(k) = \frac1N \sum_{ij} e^{ik(r_i - r_j)} \langle S^z_i S^z_j \rangle$，需 `MEASURE[Structure Factor]`。 |
| Sign | 模型有负权重时的平均符号。 |
| Number of Clusters | 每步环的平均数目。 |

`Susceptibility` 不减去 $\beta \langle \bar{M} \rangle^2 / N$。有纵场时，连通磁化率为 `Susceptibility` $- \beta N \langle m \rangle^2$，其中 $\langle m \rangle = \langle \bar{M} \rangle / N$ 为 `Magnetization Density`。

广义观测量由环的大小测量，方差更小。"广义"磁化对应模型所偏好的序，"广义交错"磁化对应相反的序，因此对反铁磁体名称互换：

| 模型 | Generalized Susceptibility | Generalized Staggered Susceptibility |
| :-- | :-- | :-- |
| 铁磁，伊辛或海森堡 | 均匀 $zz$ | 交错 $zz$ |
| 铁磁，XY | 均匀 $xx$ | 交错 $xx$ |
| 反铁磁，伊辛或海森堡 | 交错 $zz$ | 均匀 $zz$ |
| 反铁磁，XY | 交错 $xx$ | 均匀 $xx$ |

在海森堡点，$zz$ 与 $xx$ 相等。广义磁化和广义关联也同样如此。

## 参考文献

发表用 `loop` 得到的结果时，请引用[论文](../../../pubs/papers/)页面上的 ALPS 发布论文，以及[实现论文与算法论文](../../../pubs/refs/#looper)页面上为 `loop` 列出的论文：

- [F. Alet et al., The ALPS project release 3.0: open source software for strongly correlated systems, arXiv:2610.03884 (2026).](../../../pubs/papers/)
- [S. Todo and K. Kato, Cluster algorithms for general-S quantum spin systems, Phys. Rev. Lett. 87, 047203 (2001).](../../../pubs/refs/#ref-todo2001)
- [H. G. Evertz, G. Lana and M. Marcu, Cluster algorithm for vertex models, Phys. Rev. Lett. 70, 875 (1993).](../../../pubs/refs/#ref-evertz1993)
- [B. B. Beard and U.-J. Wiese, Simulations of discrete quantum systems in continuous Euclidean time, Phys. Rev. Lett. 77, 5130 (1996).](../../../pubs/refs/#ref-beard1996)
- [H. G. Evertz, The loop algorithm, Adv. Phys. 52, 1 (2003).](../../../pubs/refs/#ref-evertz2003)

SSE 表示和副本交换见：

- [A. W. Sandvik, Stochastic series expansion method with operator-loop update, Phys. Rev. B 59, R14157 (1999).](../../../pubs/refs/#ref-sandvik1999)
- K. Hukushima and K. Nemoto, Exchange Monte Carlo method and application to spin glass simulations, J. Phys. Soc. Jpn. 65, 1604 (1996).
