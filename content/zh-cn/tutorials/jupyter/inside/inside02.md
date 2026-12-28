---
title: "Inside ALPS 2：一个模型，多个程序"
linkTitle: "Inside ALPS 2：一个模型，多个程序"
description: "所有 ALPS 程序共享的晶格库和模型库：定义自己的模型，并用 fulldiag、loop 和 dirloop_sse 求解。"
toc: true
math: true
weight: 2
cascade:
    type: docs
---
在 [Inside ALPS 1](../inside01/) 中，我们跟踪了 `loop` 的一次运行，从参数一直到结果。本笔记本关注每个程序底下的那一层：**晶格库和模型库**。我们在一个小的 XML 文件中定义自己的模型，并用三个不同的程序求解它：精确对角化和两个量子蒙特卡洛程序，全程无需编写任何 C++ 代码。

**你将学到**

- `"chain lattice"` 这样的晶格和 `"spin"` 这样的模型定义在哪里，以及这些定义的含义；
- 如何编写自己的模型文件，并通过 `MODEL_LIBRARY` 参数使用它；
- 为什么 `fulldiag`、`loop` 和 `dirloop_sse` 在同一个模型上给出一致的结果，以及程序在什么情况下会拒绝某个模型。

**准备工作** `pip install pyalps`。已在 pyalps 3.1.0 上测试。建议先学习 [Inside ALPS 1](../inside01/)。

下载笔记本: [inside-02-one-model-many-programs.ipynb](/codes/inside/zh-cn/inside-02-one-model-many-programs.ipynb)

## 1. 本笔记本在代码地图中的位置

```text
                     parameters:  LATTICE, L, MODEL, J, D, …
                                       │
            ┌──────────────────────────┼──────────────────────────┐
            ▼                          ▼                          ▼
        fulldiag                     loop                    dirloop_sse        layer 2: programs
   (exact diagonalization)   (loop-cluster QMC)         (directed-loop SSE QMC)
       scheduler                  parapack                   scheduler          layer 3: frameworks
            └──────────────────────────┼──────────────────────────┘
                                       ▼
                 lattice library  ◀──  lattices.xml                             layer 4: core libraries
                 model library    ◀──  models.xml, or your own file
```

这三个程序都不包含哈密顿量的公式。每个程序都向晶格库索取格点和键，向模型库索取算符及其矩阵元。正因如此，同一组参数可以用于全部三个程序，而一个新模型只需要一个新的 XML 文件。

```python
import os
import pyalps

pkg = os.path.dirname(pyalps.__file__)
xmldir = os.path.join(pkg, "xml")
bindir = os.path.join(pkg, "bin")

workdir = "inside02"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)

def show(path, start, end):
    # 打印文件中从包含 start 的行到包含 end 的行之间的部分
    lines = open(path).read().splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i, len(lines)) if end in lines[k])
    print("\n".join(lines[i:j + 1]))
```

## 2. 晶格库

`LATTICE = "chain lattice"` 是一个名称。晶格库在 `lattices.xml` 中查找它，该文件由 ALPS 安装在程序旁边。一个晶格由三部分组装而成。

```python
lattices = os.path.join(xmldir, "lattices.xml")
show(lattices, '<LATTICE name="chain lattice"', "</LATTICE>")
print()
show(lattices, '<UNITCELL name="simple1d"', "</UNITCELL>")
print()
show(lattices, '<LATTICEGRAPH name = "chain lattice"', "</LATTICEGRAPH>")
```

```text
<LATTICE name="chain lattice" dimension="1">
  <PARAMETER name="a" default="1"/>
  <BASIS><VECTOR>a</VECTOR></BASIS>
  <RECIPROCALBASIS><VECTOR>2*pi/a</VECTOR></RECIPROCALBASIS>
</LATTICE>

<UNITCELL name="simple1d" dimension="1">
  <VERTEX/>
  <EDGE><SOURCE vertex="1" offset="0"/><TARGET vertex="1" offset="1"/></EDGE>
</UNITCELL>

<LATTICEGRAPH name = "chain lattice">
  <FINITELATTICE>
    <LATTICE ref="chain lattice"/>
    <EXTENT dimension="1" size ="L"/>
    <BOUNDARY type="periodic"/>
  </FINITELATTICE>
  <UNITCELL ref="simple1d"/>
</LATTICEGRAPH>
```

- `LATTICE` 给出几何结构：一维，晶格常数为 `a`。
- 名为 `simple1d` 的 `UNITCELL`（原胞）包含一个格点（`VERTEX`）和一条键（`EDGE`），这条键从该格点连到下一个原胞中的同一格点（`offset="1"`）。
- `LATTICEGRAPH` 把两者结合起来。它将原胞重复 `L` 次（`EXTENT size="L"`），并采用周期边界条件。

程序本身从不读取这个文件。它把参数交给晶格库，由晶格库返回一个由格点和键构成的**图**。工具 `printgraph` 可以显示某个参数文件对应的图：

```python
import subprocess

with open("lattice_parms", "w") as f:
    f.write('LATTICE = "chain lattice"\nL = 6\n')
print(subprocess.run([os.path.join(bindir, "printgraph"), "lattice_parms"],
                     capture_output=True, text=True, check=True).stdout)
```

```text
<GRAPH dimension="1" vertices="6" edges="6">
  <VERTEX id="1" type="0"><COORDINATE>0</COORDINATE></VERTEX>
  <VERTEX id="2" type="0"><COORDINATE>1</COORDINATE></VERTEX>
  <VERTEX id="3" type="0"><COORDINATE>2</COORDINATE></VERTEX>
  <VERTEX id="4" type="0"><COORDINATE>3</COORDINATE></VERTEX>
  <VERTEX id="5" type="0"><COORDINATE>4</COORDINATE></VERTEX>
  <VERTEX id="6" type="0"><COORDINATE>5</COORDINATE></VERTEX>
  <EDGE source="1" target="2" id="1" type="0" vector="1"/>
  <EDGE source="2" target="3" id="2" type="0" vector="1"/>
  <EDGE source="3" target="4" id="3" type="0" vector="1"/>
  <EDGE source="4" target="5" id="4" type="0" vector="1"/>
  <EDGE source="5" target="6" id="5" type="0" vector="1"/>
  <EDGE source="6" target="1" id="6" type="0" vector="1"/>
</GRAPH>
```

六个格点和六条键，最后一条（`6 → 1`）使链首尾相连成环。本笔记本中的每个程序处理的都正是这个图。`"open chain lattice"` 会给出相同的格点，但少一条键；带有 `L` 和 `W` 的 `"square lattice"` 给出一个二维图。你也可以在文件中定义自己的晶格，并通过 `LATTICE_LIBRARY` 传入；晶格教程（LM-00、LM-01）介绍了具体做法。

## 3. 模型库

`MODEL = "spin"` 同样是一个名称，在 `models.xml` 中查找。下面是 ALPS 对 `"spin"` 使用的哈密顿量：

```python
models = os.path.join(xmldir, "models.xml")
show(models, '<HAMILTONIAN name="spin">', "</HAMILTONIAN>")
```

```text
<HAMILTONIAN name="spin">
  <PARAMETER name="J0" default="0"/>
  <PARAMETER name="J" default="J0"/>
  <PARAMETER name="Jz" default="J"/>
  <PARAMETER name="Jxy" default="J"/>
  <PARAMETER name="Jz0" default="Jz"/>
  <PARAMETER name="Jxy0" default="Jxy"/>
  <PARAMETER name="J1" default="0"/>
  <PARAMETER name="J'" default="J1"/>
  <PARAMETER name="Jz'" default="J'"/>
  <PARAMETER name="Jxy'" default="J'"/>
  <PARAMETER name="Jz1" default="Jz'"/>
  <PARAMETER name="Jxy1" default="Jxy'"/>
  <PARAMETER name="h" default="0"/>
  <PARAMETER name="Gamma" default="0"/>
  <PARAMETER name="D" default="0"/>
  <PARAMETER name="K" default="0"/>
  <PARAMETER name="K0" default="K"/>
  <BASIS ref="spin"/>
  <SITETERM site="i">
  <PARAMETER name="h#" default="h"/>
  <PARAMETER name="Gamma#" default="Gamma"/>
  <PARAMETER name="D#" default="D"/>
    -h#*Sz(i)-Gamma#*Sx(i)+D#*Sz(i)*Sz(i)
  </SITETERM> 
  <BONDTERM source="i" target="j">
    <PARAMETER name="J#" default="0"/>
    <PARAMETER name="Jz#" default="J#"/>
    <PARAMETER name="Jxy#" default="J#"/>
    <PARAMETER name="K#" default="0"/>
    Jz#*Sz(i)*Sz(j)+Jxy#*exchange_xy(i,j)+K#*biquadratic(i,j)
  </BONDTERM>
</HAMILTONIAN>
```

模型定义与纸面上的哈密顿量由相同的部分组成：

| XML | 含义 |
| :--- | :--- |
| `<PARAMETER name="J" default="J0"/>` | 一个耦合常数及其默认值；参数中给出的值会覆盖它 |
| `<BASIS ref="spin"/>` | 局域态和算符：对自旋 $S$，态为 $S^z = -S, …, S$，算符为 `Sz`、`Splus`、`Sminus` |
| `<SITETERM>` | 作用在每个格点 $i$ 上的项，这里是 $-h S^z_i - \Gamma S^x_i + D (S^z_i)^2$ |
| `<BONDTERM>` | 作用在图的每条键 $(i, j)$ 上的项，这里是 $J_z S^z_i S^z_j + J_{xy}(S^x_i S^x_j + S^y_i S^y_j) + K(\ldots)^2$ |

模型库将这些项与晶格库给出的图结合起来，构造出完整的哈密顿量；根据程序的需要，它可以是算符表达式，也可以是矩阵。

## 4. 编写自己的模型

我们定义带单离子各向异性的自旋-1 海森堡链，

$$H = J \sum_{\langle i,j \rangle} \mathbf{S}_i\cdot\mathbf{S}_j + D \sum_i (S^z_i)^2 ,$$

并把它写在我们自己的文件中。（内置的 `"spin"` 模型已经包含这种情形；完整写出来可以展示每一个组成部分。）通过 `MODEL_LIBRARY` 传入的模型文件会在该次运行中取代 `models.xml`，因此它也必须定义自己所用的基。

```python
my_models = """<MODELS>
  <SITEBASIS name="spin">
    <PARAMETER name="local_S" default="1"/>
    <QUANTUMNUMBER name="S" min="local_S" max="local_S"/>
    <QUANTUMNUMBER name="Sz" min="-S" max="S"/>
    <OPERATOR name="Splus" matrixelement="sqrt(S*(S+1)-Sz*(Sz+1))">
      <CHANGE quantumnumber="Sz" change="1"/>
    </OPERATOR>
    <OPERATOR name="Sminus" matrixelement="sqrt(S*(S+1)-Sz*(Sz-1))">
      <CHANGE quantumnumber="Sz" change="-1"/>
    </OPERATOR>
    <OPERATOR name="Sz" matrixelement="Sz"/>
  </SITEBASIS>

  <BASIS name="spin">
    <SITEBASIS ref="spin"/>
    <CONSTRAINT quantumnumber="Sz" value="Sz_total"/>
  </BASIS>

  <HAMILTONIAN name="anisotropic spin chain">
    <PARAMETER name="J" default="1"/>
    <PARAMETER name="D" default="0"/>
    <BASIS ref="spin"/>
    <SITETERM site="i">
      D*Sz(i)*Sz(i)
    </SITETERM>
    <BONDTERM source="i" target="j">
      J*(Sz(i)*Sz(j) + 1/2*(Splus(i)*Sminus(j) + Sminus(i)*Splus(j)))
    </BONDTERM>
  </HAMILTONIAN>
</MODELS>
"""
with open("my_models.xml", "w") as f:
    f.write(my_models)
```

从下往上阅读：

- `HAMILTONIAN` 用基中的算符写出 $H$。$\mathbf{S}_i\cdot\mathbf{S}_j = S^z_i S^z_j + \tfrac12(S^+_i S^-_j + S^-_i S^+_j)$。
- `BASIS` 由单格点基构造多格点态。其中的 `CONSTRAINT` 把总 $S^z$ 指定为 $H$ 守恒的量子数，因此能够利用它的程序可以把问题分解为总 $S^z$ 固定的各个扇区。
- `SITEBASIS` 列出单个格点的量子数（$S$ 和 $S^z$）以及每个算符的矩阵元。`Splus` 将 $S^z$ 升高 1，矩阵元为 $\sqrt{S(S+1) - S^z(S^z+1)}$。

下面这些参数选定了模型文件、文件中的模型、晶格以及耦合常数。三个程序将共用这组参数：

```python
common = {
    "LATTICE": "chain lattice",
    "L": 6,
    "MODEL_LIBRARY": "my_models.xml",
    "MODEL": "anisotropic spin chain",
    "local_S": 1,
    "J": 1,
    "D": 0.5,
}
T = 0.5
```

## 5. 程序 1：用 `fulldiag` 做精确对角化

六个自旋 1 共有 $3^6 = 729$ 个态，数量少到足以计算全部本征值。`fulldiag` 向模型库索取哈密顿量**矩阵**，对总 $S^z$ 的每个取值各取一个块（因为我们设置了 `CONSERVED_QUANTUMNUMBERS = "Sz"`），然后对每个块做对角化。

```python
ed_parms = dict(common, CONSERVED_QUANTUMNUMBERS="Sz")
job = pyalps.writeInputFiles("ed", [ed_parms])
status, _ = pyalps.runApplication("fulldiag", job)
print("exit status", status)
```

```text
/path/to/site-packages/pyalps/bin/fulldiag ed.in.xml
ALPS full diagonalization application version 1.1
  available from http://alps.comp-phys.org/
  copyright (c) 2003-2007 by Matthias Troyer <troyer@comp-phys.org>
                          and Andreas Honecker <ahoneck@uni-goettingen.de>

using the ALPS parallelizing scheduler
  copyright (c) 1994-2006 by Matthias Troyer <troyer@comp-phys.org>.

based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS full diagonalization:                         *
* Framework: [1]; Implementation: [1], [2]                                     *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] M. Troyer, B. Ammon, E. Heeb, Computing in Object-Oriented Parallel      *
*     Environments 1505, 191 (1998).                                           *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

parsing task files ... 
Starting task 1.
Quantumnumber Sz going from -6 to 6 with increment 1
Checking if it is finished: not yet, next check in 60 seconds ( 0% done).
Halted Simulation 1
This task took 2 seconds.
Checkpointing Simulation 1
Finished with everything.
exit status 0
```

`fulldiag` 基于 **scheduler** 框架，因此它的日志与笔记本 1 中 `loop` 的 parapack 日志看起来不同（`using the ALPS parallelizing scheduler`、`Starting task 1.`），但文件遵循相同的模式：`ed.in.xml`、`ed.task1.in.xml`，结果保存在 `ed.task1.out.h5` 中。

结果文件保存了能谱，每个扇区一组能量。`loadSpectra` 读取它；每个扇区在 `props` 中带有自己的量子数。

```python
import numpy as np

sectors = pyalps.loadSpectra(pyalps.getResultFiles(prefix="ed"))[0]
energies = np.concatenate([s.y for s in sectors])
sz = np.concatenate([np.full(len(s.y), float(s.props["Sz"])) for s in sectors])
print(len(sectors), "sectors,", len(energies), "eigenvalues in total")
for s in sectors[:3]:
    print(f"  Sz = {float(s.props['Sz']):+.0f}, momentum {s.props['TOTAL_MOMENTUM']}: "
          f"{len(s.y)} states, lowest {min(s.y):.5f}")
print("ground-state energy:", energies.min())
```

```text
68 sectors, 729 eigenvalues in total
  Sz = -6, momentum 0.0: 1 states, lowest 9.00000
  Sz = +2, momentum 2.0943951023931953: 16 states, lowest -2.56303
  Sz = +4, momentum 1.0471975511965976: 3 states, lowest 2.22661
ground-state energy: -6.816205955097558
```

已知每个本征值 $E_n$ 及其总 $S^z_n$ 后，热力学平均值就是求和：

$$\frac{E}{N} = \frac{1}{N}\frac{\sum_n E_n e^{-E_n/T}}{\sum_n e^{-E_n/T}},\qquad \chi = \frac{1}{NT}\frac{\sum_n (S^z_n)^2 e^{-E_n/T}}{\sum_n e^{-E_n/T}} .$$

```python
w = np.exp(-(energies - energies.min()) / T)
N = common["L"]
exact = {
    "Energy Density": (w * energies).sum() / w.sum() / N,
    "Susceptibility": (w * sz**2).sum() / w.sum() / (N * T),
}
for k, v in exact.items():
    print(f"{k:15s} {v:.5f}")
```

```text
Energy Density  -1.06335
Susceptibility  0.15832
```

## 6. 程序 2 和 3：用 `loop` 和 `dirloop_sse` 做量子蒙特卡洛

这两个蒙特卡洛程序使用模型库的方式不同。它们从不构造 729 × 729 的矩阵，而是索取每个键项和格点项的矩阵元，并用这些矩阵元对配分函数进行抽样。

- `loop`（基于 **parapack**）把键项转换为其环团簇更新的权重。
- `dirloop_sse`（基于 **scheduler**）构造随机级数展开的顶点，并用有向环在这些顶点间移动。

我们只添加蒙特卡洛运行所需的内容：温度、扫描步数和随机数种子。

```python
mc = dict(common, T=T, THERMALIZATION=5000, SWEEPS=50000, SEED=7)

results = {}
for program, extra in [("loop", {"ALGORITHM": "loop"}), ("dirloop_sse", {})]:
    job = pyalps.writeInputFiles(program, [dict(mc, **extra)])
    pyalps.runApplication(program, job)
    data = pyalps.loadMeasurements(pyalps.getResultFiles(prefix=program),
                                   ["Energy Density", "Susceptibility"])
    results[program] = {d.props["observable"]: d.y[0] for d in data[0]}
print("done")
```

```text
/path/to/site-packages/pyalps/bin/loop loop.in.xml
ALPS/looper version 3.2b12-20100128 (2010/01/28)
  multi-cluster quantum Monte Carlo algorithms for spin systems
  available from http://wistaria.comp-phys.org/alps-looper/
  copyright (c) 1997-2010 by Synge Todo <wistaria@comp-phys.org>


using ALPS/parapack scheduler
  a Monte Carlo scheduler for multiple-level parallelization
  copyright (c) 1997-2026 by Synge Todo <wistaria@comp-phys.org>

based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS loop-cluster quantum Monte Carlo:             *
* Framework: [1]; Algorithm: [2], [3], [4]; Implementation: [5]                *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] H. G. Evertz, G. Lana, M. Marcu, Physical Review Letters 70, 875 (1993). *
* [3] B. B. Beard, U.-J. Wiese, Physical Review Letters 77, 5130 (1996).       *
* [4] H. G. Evertz, Advances in Physics 52, 1 (2003).                          *
* [5] S. Todo, K. Kato, Physical Review Letters 87, 047203 (2001).             *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

[2026-Dec-20 11:23:57]: starting scheduler on localhost
  master input file  = /home/user/inside02/loop.in.xml
  master output file = /home/user/inside02/loop.out.xml
  termination file   = [disabled]
  total number of thread(s) = 1
  thread(s) per clone       = 1
  number of thread group(s) = 1
  auto evaluation = yes
  time limit = unlimited
[... 44 more lines ...]
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

parsing task files ... 
Created run 1 locally
Starting task 1.
NUMBER_OF_WORMS_PER_SWEEP: 4
Checking if it is finished: not yet, next check in 60 seconds ( 0% done).
Halted Simulation 1
This task took 0 seconds.
Checkpointing Simulation 1
Finished with everything.
done
```

`loop` 的输出中有一行 `WARNING: model is classically frustrated`，但这条链并没有阻挫。`loop` 把每个自旋 1 表示为两个自旋 1/2，而 $D > 0$ 使同一格点上的这两个自旋反铁磁耦合，与键一起构成三角形。因此 `loop` 设置 `FORCE_SCATTER = 0.1`，以保证更新的遍历性；结果不受影响。

## 7. 比较

```python
print(f"{'':15s} {'fulldiag (exact)':>17s} {'loop':>22s} {'dirloop_sse':>22s}")
for name in ["Energy Density", "Susceptibility"]:
    row = f"{name:15s} {exact[name]:17.5f}"
    for program in ["loop", "dirloop_sse"]:
        r = results[program][name]
        row += f"   {r.mean:8.5f} ± {r.error:.5f}"
    print(row)
print()
for program in ["loop", "dirloop_sse"]:
    dev = [(results[program][n].mean - exact[n]) / results[program][n].error for n in exact]
    print(f"{program:12s} differs from exact by {dev[0]:+.1f} and {dev[1]:+.1f} error bars")
```

```text
                 fulldiag (exact)                   loop            dirloop_sse
Energy Density           -1.06335   -1.06233 ± 0.00476   -1.06159 ± 0.00331
Susceptibility            0.15832    0.15881 ± 0.00221    0.15880 ± 0.00136

loop         differs from exact by +0.2 and +0.2 error bars
dirloop_sse  differs from exact by +0.5 and +0.4 error bars
```

三个算法不同、框架不同的程序，在蒙特卡洛误差棒范围内给出了相同的能量和磁化率。它们之所以一致，是因为它们从晶格库读取同一个图，从模型库读取同一个哈密顿量。

想亲自验证，可以修改 `common` 中的 `D`，然后重新运行第 4 至 7 节。三个程序都会随之改变，而且无需重新编译任何东西。

## 8. 程序拒绝某个模型的情形

共享这些库并不意味着每个程序都能求解每个模型。每个程序在启动时都会检查自己能否处理模型库给出的各项，如果不能，就输出一条信息并停止。例如：

| 程序 | 拒绝 | 原因 |
| :--- | :--- | :--- |
| `dirloop_sse` | 横场（$\Gamma S^x_i$） | 其 SSE 顶点没有实现非对角的格点项 |
| `loop`，`ALGORITHM = "loop; sse"` | 纵场 $h$ | 该表示不支持纵场；请使用路径积分版本（`"loop"`） |
| `loop`、`dirloop_sse` | 低 $T$ 下的阻挫耦合 | 程序仍会运行，但符号问题使结果不可靠 |
| `fulldiag` | 大体系 | 对自旋 1，矩阵按 $3^L$ 增长；请使用 `sparsediag` 或 `dmrg` |

我们来试一下第一种情况：在内置的 `"spin"` 模型中加入横场，然后运行 `dirloop_sse`。

```python
bad = {"LATTICE": "chain lattice", "L": 6, "MODEL": "spin", "local_S": 0.5,
       "J": 1, "Gamma": 0.3, "T": T, "SWEEPS": 1000, "SEED": 1}
job = pyalps.writeInputFiles("refused", [bad])
run = subprocess.run([pyalps.check_existence("dirloop_sse"), job],
                     capture_output=True, text=True)
print("exit status", run.returncode)
for line in (run.stdout + run.stderr).splitlines():
    if "Offdiagonal" in line:
        print(line.rsplit(": ", 1)[-1])
```

```text
exit status 2
Offdiagonal site terms are not implemented in this SSE code.
```

这条信息来自 `dirloop_sse`（第 2 层），在模型库（第 4 层）报告了一个该程序无法抽样的项之后发出。同样的参数在 `fulldiag` 和 `sparsediag` 中都能正常运行。`loop` 也能运行，但存在符号问题：对这些参数，平均符号为 0.69，在 `T = 0.1` 时为 0.02，若再取 `Gamma = 1`，能量则为 `nan`。

## 9. 小结

- `LATTICE` 和 `MODEL` 是 `lattices.xml` 和 `models.xml` 中的名称，由第 4 层的晶格库和模型库读取。`LATTICE_LIBRARY` 和 `MODEL_LIBRARY` 则改为指向你自己的文件。
- 模型文件就是用某个基中的算符写出的哈密顿量：`SITEBASIS` → `BASIS` → `HAMILTONIAN`，其中包含 `SITETERM` 和 `BONDTERM`。
- 程序向这些库索取各自需要的东西：矩阵（`fulldiag`）、环团簇权重（`loop`）、SSE 顶点（`dirloop_sse`）。物理是相同的，所以答案一致。
- 每个程序自己决定支持哪些模型，并在无法运行某个模型时明确说明。

**下一篇：** [Inside ALPS 3：你的程序由哪个框架运行？](../inside03/) 比较 scheduler 和 parapack 两个框架：它们的文件、检查点与重启，以及并行运行。
