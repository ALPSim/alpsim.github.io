---
title: "Inside ALPS 1：跟随一次运行走遍 ALPS"
linkTitle: "Inside ALPS 1：跟随一次运行走遍 ALPS"
description: "按照 ALPS 代码的层次，一步步跟踪一次 loop 模拟从参数到结果文件的全过程。"
toc: true
math: true
weight: 1
cascade:
    type: docs
---
大多数 ALPS 教程把模拟程序当作黑箱：输入参数，输出数字。本笔记本将打开这个黑箱。我们运行一个小型量子蒙特卡洛模拟，并在每一步停下来查看 ALPS 写出了什么、是代码的哪一部分完成了这项工作，以及最终的数字从何而来。

**您将学到**

- ALPS 代码如何组织为五个层次，以及一次运行的每一步用到哪一层；
- `writeInputFiles`、`runApplication` 和 `loadMeasurements` 实际上做了什么；
- 一次运行产生的每个文件包含什么内容，以及如何直接读取结果文件；
- 如何在 shell 中完成同样的运行，而无需 Python。

**您只需要** Python 包：`pip install pyalps`。本笔记本已在 pyalps 3.1.0 下测试。

下载笔记本: [inside-01-follow-a-run.ipynb](/codes/inside/zh-cn/inside-01-follow-a-run.ipynb)

## 1. 代码地图

ALPS 源代码树是分层构建的。每一层都使用其下方的一层。

```text
 ┌────────────────────────────────────────────────────────────────────────────┐
 │ 1  How you call ALPS     Python package pyalps, command-line tools         │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 2  Simulation programs   loop, dirloop_sse, worm, spinmc, fulldiag,        │
 │                          sparsediag, dmrg, dmft, ct-hyb-segment, maxent …  │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 3  Frameworks            scheduler · parapack · mcbase                     │
 │                          (read parameters, run tasks, checkpoint, collect  │
 │                          measurements)                                     │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 4  Core libraries        lattice · model · alea · random · params · hdf5 · │
 │                          xml · numerics …                                  │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 5  External packages     Boost · HDF5 · BLAS/LAPACK …                      │
 └────────────────────────────────────────────────────────────────────────────┘
```

- **第 1 层**是您直接接触的部分：Python 函数和小型命令行工具。
- **第 2 层**是每种方法对应的一个可执行程序。每个都是独立的 C++ 程序。
- **第 3 层**是程序赖以构建的底层机制。它读取输入文件、遍历各组参数、保存检查点并计算结果。ALPS 有三个这样的框架；我们今天使用的程序 `loop` 构建在 **parapack** 之上。
- **第 4 层**由所有程序共享。同一个晶格库为 `loop`、`fulldiag` 和 `dmrg` 构建链；同一个 ALEA 库计算每一个蒙特卡洛误差棒。

pip 包中包含了所有这些内容，并且都已编译好。我们来找到它们。

```python
import os
import pyalps

pkg = os.path.dirname(pyalps.__file__)
print("pyalps is installed in", pkg)
for sub in ["bin", "lib", "xml", "_ext"]:
    names = sorted(os.listdir(os.path.join(pkg, sub)))
    print(f"\n{sub}/  ({len(names)} files)")
    print("  " + "  ".join(n for n in names if not n.startswith("__")))
```

```text
pyalps is installed in /path/to/site-packages/pyalps

bin/  (26 files)
  alps2fcidump  checksign  convert2xml  ct-hyb-segment  dca  dirloop_sse  dmft  dmrg  fulldiag  fulldiag_evaluate  hirschfye  hybridization  interaction  loop  maxent  parameter2xml  printgraph  qwl  qwl_evaluate  simplemc  snap2vtk  sparsediag  spinmc  spinmc_evaluate  worm  worm_evaluate

lib/  (11 files)
  libalps.3.1.dylib  libalps_accumulators.3.1.dylib  libalps_cli.3.1.dylib  libalps_gf.3.1.dylib  libalps_hdf5.3.1.dylib  libalps_mc.3.1.dylib  libalps_osiris.3.1.dylib  libalps_params.3.1.dylib  libalps_utilities.3.1.dylib  libalps_xml.3.1.dylib  libpyalps_nanobind.dylib

xml/  (12 files)
  ALPS.xsl  QMCXML2text.xsl  archive2plot.xsl  changestylesheet.xsl  helpers.xsl  lattices.xml  models.xml  plot2gp.xsl  plot2mpl.xsl  plot2text.xsl  plot2xmgr.xsl  plot2xsl.xsl

_ext/  (18 files)
  cthyb.abi3.so  cthyb_segment.abi3.so  ctint.abi3.so  maxent_c.abi3.so  pyalea_c.abi3.so  pymcdata_c.abi3.so  pyngsapi_c.abi3.so  pyngsbase_c.abi3.so  pyngshdf5_c.abi3.so  pyngsobservable_c.abi3.so  pyngsobservables_c.abi3.so  pyngsparams_c.abi3.so  pyngsrandom01_c.abi3.so  pyngsresult_c.abi3.so  pyngsresults_c.abi3.so  pytools_c.abi3.so
```

每个文件夹都对应地图中的一层：

| 文件夹 | 层次 | 内容 |
| :--- | :--- | :--- |
| `bin/` | 第 2 层，以及部分第 1 层 | 模拟程序（`loop`、`fulldiag`、…）以及 `parameter2xml` 等工具。 |
| `lib/` | 第 3 层和第 4 层 | C++ 库：`libalps`（框架、晶格、模型、ALEA、…）以及独立的 `libalps_hdf5`、`libalps_params`、`libalps_xml`、… |
| `xml/` | 第 4 层 | 库在运行时读取的数据：`lattices.xml` 和 `models.xml` 定义了具名的晶格和模型，`.xsl` 文件则用于在浏览器中格式化显示 XML 输出。 |
| `_ext/` | 第 1 层 | 编译好的 Python 扩展，使 Python 可以直接调用 C++ 库。 |

下面调用的 Python 函数位于该包的普通 `.py` 文件中，主要是 `tools.py`（写入输入、运行程序）和 `load.py`（读取结果）。

## 2. 一次运行的全貌

这就是我们将要跟随的路径。每个箭头对应下文的一个步骤。

```text
 parms  (a Python dict)
   │   pyalps.writeInputFiles                                    layer 1
   ▼
 chain.in.xml  +  chain.task1.in.xml        job file and task file
   │   pyalps.runApplication("loop", …)                          layer 1 → 2
   ▼
 loop                                                            layer 2
   │   parapack scheduler: reads the job, runs each task          layer 3
   │   lattice library + lattices.xml → the chain                 layer 4
   │   model library   + models.xml   → the Hamiltonian           layer 4
   │   loop-cluster updates, ALEA measurements, HDF5 checkpoint   layers 2, 4
   ▼
 chain.task1.out.h5   (results)     chain.task1.clone1.h5  (checkpoint)
 chain.task1.out.xml, chain.out.xml (summaries)
   │   pyalps.loadMeasurements                                   layer 1
   ▼
 Energy Density = mean ± error
```

我们在一个新建的文件夹中工作，以便清楚地看到各个文件。

```python
workdir = "inside01"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)
print("working in", os.getcwd())
```

```text
working in /home/user/inside01
```

## 3. 第 1 步：参数

一次模拟由一个参数字典来描述。这里我们要求计算自旋 1/2 海森堡链

$$H = J \sum_{i=1}^{L} \mathbf{S}_i \cdot \mathbf{S}_{i+1}$$

体系为 $L = 8$ 个格点的环，温度 $T = 0.5$，用圈算法进行模拟。

| 参数 | 使用者 | 含义 |
| :--- | :--- | :--- |
| `LATTICE`、`L` | 晶格库（第 4 层） | `lattices.xml` 中某个晶格的名称，及其长度 |
| `MODEL`、`local_S`、`J` | 模型库（第 4 层） | `models.xml` 中某个模型的名称，及其参数 |
| `T`、`SWEEPS`、`THERMALIZATION`、`ALGORITHM` | `loop`（第 2 层） | 温度、蒙特卡洛步数，以及使用圈算法的哪个变体 |
| `SEED` | 随机数库（第 4 层） | 随机数种子 |

我们固定 `SEED`，以便您得到与本笔记本中打印的完全相同的数字。如果不设置它，`writeInputFiles` 会随机选取一个种子。

```python
parms = [{
    "LATTICE": "chain lattice",
    "L": 8,
    "MODEL": "spin",
    "local_S": 0.5,
    "J": 1,
    "T": 0.5,
    "ALGORITHM": "loop",
    "THERMALIZATION": 5000,
    "SWEEPS": 50000,
    "SEED": 42,
}]
```

## 4. 第 2 步：输入文件

`writeInputFiles(prefix, parms)` 将字典列表转换为 XML 文件。它返回**作业文件**的名称。

```python
job = pyalps.writeInputFiles("chain", parms)
print("job file:", job)
print("files now:", sorted(os.listdir(".")))
```

```text
job file: chain.in.xml
files now: ['ALPS.xsl', 'chain.in.xml', 'chain.task1.in.xml']
```

```python
print(open("chain.in.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="ALPS.xsl"?>
<JOB xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/job.xsd">
  <OUTPUT file="chain.out.xml"/>
  <TASK status="new">
    <INPUT file="chain.task1.in.xml"/>
    <OUTPUT file="chain.task1.out.xml"/>
  </TASK>
</JOB>
```

作业文件列出了各个**任务**，每组参数对应一个任务。每个任务都指明了它的输入文件以及程序应写出的输出文件。如果 `parms` 中有三个字典，就会得到三个任务。任务文件中保存的是参数本身：

```python
print(open("chain.task1.in.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="ALPS.xsl"?>
<SIMULATION xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/QMCXML.xsd">
  <PARAMETERS>
<PARAMETER name="LATTICE">chain lattice</PARAMETER>
<PARAMETER name="L">8</PARAMETER>
<PARAMETER name="MODEL">spin</PARAMETER>
<PARAMETER name="local_S">0.5</PARAMETER>
<PARAMETER name="J">1</PARAMETER>
<PARAMETER name="T">0.5</PARAMETER>
<PARAMETER name="ALGORITHM">loop</PARAMETER>
<PARAMETER name="THERMALIZATION">5000</PARAMETER>
<PARAMETER name="SWEEPS">50000</PARAMETER>
<PARAMETER name="SEED">42</PARAMETER>
  </PARAMETERS>
</SIMULATION>
```

`ALPS.xsl` 是复制到 XML 文件旁边的样式表，使网页浏览器能够将这些文件显示为表格。这种 XML 格式正是较早的程序（第 2 层和第 3 层）所读取的格式：每个构建在 scheduler 或 parapack 之上的程序都接受像这样的作业文件。

## 5. 第 3 步：运行程序

`runApplication(name, job)` 在包的 `bin/` 文件夹中找到可执行文件，并以作业文件为参数将其作为独立进程启动。Python 会等待程序运行结束，程序的输出信息显示在单元格下方。它返回退出状态以及该作业输出文件的名称。

```python
print("executable:", pyalps.check_existence("loop"))
status, out = pyalps.runApplication("loop", job)
print("exit status:", status, " output:", out)
```

```text
executable: /path/to/site-packages/pyalps/bin/loop
/path/to/site-packages/pyalps/bin/loop chain.in.xml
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

[2026-Dec-20 11:23:52]: starting scheduler on localhost
  master input file  = /home/user/inside01/chain.in.xml
  master output file = /home/user/inside01/chain.out.xml
  termination file   = [disabled]
  total number of thread(s) = 1
  thread(s) per clone       = 1
  number of thread group(s) = 1
  auto evaluation = yes
[... 6 more lines ...]
  worker dump policy = running workers only
[2026-Dec-20 11:23:52]: task status: total number of tasks = 1
  new = 1, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 0, skipped = 0
[2026-Dec-20 11:23:52]: starting 1 threadgroup(s)
[2026-Dec-20 11:23:52]: dispatching a new clone[1,1] on threadgroup[1]
[2026-Dec-20 11:23:52]: clone[1,1] finished on threadgroup[1]
[2026-Dec-20 11:23:52]: all tasks have been finished
[2026-Dec-20 11:23:52]: task status: total number of tasks = 1
  new = 0, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 1, skipped = 0
[2026-Dec-20 11:23:52]: all threads halted
[2026-Dec-20 11:23:52]: starting evaluation on localhost
evaluating chain.task1.out.xml
  loading clones: 1 
[2026-Dec-20 11:23:52]: all tasks evaluated
exit status: 0  output: chain.out.xml
```

对照代码地图阅读日志：

| 日志行 | 发生了什么 | 层次 |
| :--- | :--- | :--- |
| 命令行（`…/bin/loop chain.in.xml`） | `runApplication` 打印它所运行的命令 | 1 |
| `ALPS/looper version …` | 程序本身：`loop` 是由 **looper** 代码构建的 | 2 |
| `using ALPS/parapack scheduler` | 程序所基于的框架 | 3 |
| `based on the ALPS libraries version …`、引用说明框 | 共享库的版本，以及需要引用的论文 | 4, 2 |
| `starting scheduler`、`master input file`、`worker dump format = hdf5`、`task status` | **parapack** 读取作业文件并规划任务 | 3 |
| `dispatching a new clone[1,1]` … `clone[1,1] finished` | 任务 1 的一个**克隆**（一次独立的蒙特卡洛运行）在运行。在其内部，晶格库和模型库构建出链和哈密顿量，圈算法更新构型，ALEA 记录每一次测量。 | 2, 4 |
| `starting evaluation`、`evaluating chain.task1.out.xml` | parapack 合并各个克隆并计算平均值和误差棒 | 3, 4 |

物理部分（第 2 层）只是程序的一部分。读取输入、调度、检查点和误差分析都来自共享的各层，这就是为什么每个 ALPS 程序都具有相同的输入和输出文件。

## 6. 第 4 步：一次运行留下的文件

```python
for f in sorted(os.listdir(".")):
    print(f"{os.path.getsize(f):>9,d}  {f}")
```

```text
   18,836  ALPS.xsl
      374  chain.in.xml
      871  chain.out.xml
  460,361  chain.task1.clone1.h5
      692  chain.task1.in.xml
  499,399  chain.task1.out.h5
    1,646  chain.task1.out.xml
```

| 文件 | 写入者 | 内容 |
| :--- | :--- | :--- |
| `chain.in.xml`、`chain.task1.in.xml` | `writeInputFiles` | 作业及其参数（第 2 步） |
| `chain.task1.clone1.h5` | parapack，运行期间 | 克隆 1 的**检查点**：模拟的完整状态，使中断的运行可以继续 |
| `chain.task1.out.h5` | parapack，结果计算时 | 任务 1 的 HDF5 格式**结果**：参数，以及每个观测量的平均值、误差等 |
| `chain.task1.out.xml` | parapack | 任务 1 的可读摘要：参数、种子、运行时间和平均值 |
| `chain.out.xml` | parapack | 再次写出的作业文件，现在指向每个任务的输出及其状态 |

对数据分析而言，真正重要的是 HDF5 结果文件。HDF5 是一种用于科学数据的二进制格式，其组织方式类似文件系统：**组**（文件夹）中包含**数据集**（数组或数字）。ALPS 通过其 hdf5 库（第 4 层）读写该格式，该库在 Python 中也可以通过 `pyalps.hdf5` 使用。

```python
import pyalps.hdf5 as hdf5

ar = hdf5.archive("chain.task1.out.h5", "r")
print("top level:          ", ar.list_children("/"))
print("parameters:         ", ar.list_children("/parameters"))
obs = ar.list_children("/simulation/results")
print(f"observables ({len(obs)}):", obs[:8], "…")
```

```text
top level:           ['parameters', 'simulation']
parameters:          ['local_S', 'THERMALIZATION', 'T', 'SWEEPS', 'SEED', 'MODEL', 'J', 'L', 'ALGORITHM', 'LATTICE']
observables (42): ['|Magnetization Density|', '|Staggered Magnetization Density|', 'Volume', 'Staggered Magnetization Density^2', 'Magnetization^2', 'Susceptibility', 'Generalized Staggered Magnetization^2', 'Energy^2'] …
```

每个观测量都是一个具有相同结构的组。`mean/value` 和 `mean/error` 是结果及其误差棒；`count` 是测量次数；`timeseries` 保存误差分析所用的分箱数据。

```python
base = "/simulation/results/Energy Density"
print(base, "→", ar.list_children(base))
print("count      =", ar[base + "/count"])
print("mean/value =", ar[base + "/mean/value"])
print("mean/error =", ar[base + "/mean/error"])
```

```text
/simulation/results/Energy Density → ['count', 'variance', 'tau', 'timeseries', 'mean', 'sum', 'sum2']
count      = 50000
mean/value = -0.344275
mean/error = 0.00183665066552657
```

## 7. 第 5 步：在 Python 中加载结果

`loadMeasurements(files, observables)` 读取的正是这些数字。它为每个文件返回一个列表；列表中的每一项都是一个 `DataSet`，其 `props` 保存参数，`y` 保存数值及其误差。

```python
data = pyalps.loadMeasurements(["chain.task1.out.h5"],
                               ["Energy Density", "Susceptibility"])
for d in data[0]:
    print(f"{d.props['observable']:15s} {d.y[0]}    (T = {d.props['T']:g}, L = {d.props['L']:g})")
```

```text
Energy Density  -0.344275 +/- 0.00183665066552657    (T = 0.5, L = 8)
Susceptibility  0.143055 +/- 0.0006223995575776266    (T = 0.5, L = 8)
```

能量与文件中的 `mean/value ± mean/error` 一致。`loadMeasurements` 的便利之处在于附带了参数，因此可以对多个任务的结果进行分组和绘图，例如使用 `pyalps.collectXY` 和 `pyalps.plot`。

## 8. 检验结果

一个由 8 个自旋组成的环只有 $2^8 = 256$ 个状态，因此我们可以用 NumPy 对角化 $H$，计算精确的热平均值：

$$\frac{E}{N} = \frac{1}{N}\frac{\operatorname{Tr} H e^{-H/T}}{Z},\qquad \chi = \frac{1}{N T}\,\frac{\operatorname{Tr} M_z^2 e^{-H/T}}{Z},\qquad M_z = \sum_i S^z_i .$$

`loop` 将 `Susceptibility` 定义为 $\langle M_z^2\rangle/(NT)$，由于 $\langle M_z\rangle = 0$，它在这里就是均匀磁化率。

```python
import numpy as np

def heisenberg_ring(L):
    sz = np.diag([0.5, -0.5])
    sp = np.array([[0.0, 1.0], [0.0, 0.0]])
    def site_op(o, i):
        m = np.ones((1, 1))
        for k in range(L):
            m = np.kron(m, o if k == i else np.eye(2))
        return m
    H = sum(site_op(sz, i) @ site_op(sz, (i + 1) % L)
            + 0.5 * (site_op(sp, i) @ site_op(sp.T, (i + 1) % L)
                     + site_op(sp.T, i) @ site_op(sp, (i + 1) % L))
            for i in range(L))
    M = sum(site_op(sz, i) for i in range(L))
    return H, M

L, T = 8, 0.5
H, M = heisenberg_ring(L)
E, V = np.linalg.eigh(H)
w = np.exp(-(E - E[0]) / T)
m2 = np.einsum("ji,jk,ki->i", V, M @ M, V)
exact = {"Energy Density": (w * E).sum() / w.sum() / L,
         "Susceptibility": (w * m2).sum() / w.sum() / (L * T)}

for d in data[0]:
    name = d.props["observable"]
    qmc = d.y[0]
    print(f"{name:15s} QMC {qmc.mean:.5f} ± {qmc.error:.5f}   exact {exact[name]:.5f}"
          f"   difference {(qmc.mean - exact[name]) / qmc.error:+.1f} error bars")
```

```text
Energy Density  QMC -0.34427 ± 0.00184   exact -0.34321   difference -0.6 error bars
Susceptibility  QMC 0.14305 ± 0.00062   exact 0.14305   difference +0.0 error bars
```

两个结果都在误差棒范围内与精确值一致。一个蒙特卡洛结果大约有三分之二的概率落在一个误差棒以内，大约有 20 分之 19 的概率落在两个误差棒以内。

## 9. 在 shell 中完成同样的运行

Python 只是第 1 层。程序本身并不需要它：上面的每一步都有对应的命令行操作，而 ALPS 在计算集群上正是这样运行的。

1. 将参数写入一个纯文本文件。
2. 用 `parameter2xml` 工具将其转换为 XML 作业文件。
3. 在作业文件上运行程序。

我们在 Python 中用 `subprocess` 完成这三步。若要在终端中输入同样的命令，shell 需要知道该包的两个文件夹：

- `PATH` 必须包含 `bin/`，即程序所在的位置；
- `ALPS_XML_PATH` 必须指向 `xml/`，晶格库和模型库（第 4 层）会在这里查找 `lattices.xml`、`models.xml` 以及样式表。如果没有设置它，程序会报错 `Cannot find file ALPS.xsl` 并停止运行。

`import pyalps` 会为 Python 进程设置 `ALPS_XML_PATH`，从 Python 启动的程序会继承这一设置。下一个单元格会打印出可以粘贴到终端中的两行命令。

```python
print(f'export PATH="{os.path.join(pkg, "bin")}:$PATH"')
print(f'export ALPS_XML_PATH="{os.environ["ALPS_XML_PATH"]}"')
```

```text
export PATH="/path/to/site-packages/pyalps/bin:$PATH"
export ALPS_XML_PATH="/path/to/site-packages/pyalps/xml"
```

```python
import subprocess

with open("shellparms", "w") as f:
    f.write('LATTICE = "chain lattice"\n'
            'L = 8\n'
            'MODEL = "spin"\n'
            'local_S = 0.5\n'
            'J = 1\n'
            'T = 0.5\n'
            'ALGORITHM = "loop"\n'
            'THERMALIZATION = 5000\n'
            'SWEEPS = 50000\n'
            'SEED = 42\n')

bindir = os.path.join(pkg, "bin")
for cmd in [["parameter2xml", "shellparms"], ["loop", "shellparms.in.xml"]]:
    print("$", " ".join(cmd))
    subprocess.run([os.path.join(bindir, cmd[0])] + cmd[1:],
                   capture_output=True, check=True)

print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("shellparms")))
shell = pyalps.loadMeasurements(["shellparms.task1.out.h5"], ["Energy Density"])[0][0].y[0]
print("Energy Density from the shell run:", shell)
```

```text
$ parameter2xml shellparms
$ loop shellparms.in.xml

files: ['shellparms', 'shellparms.in.xml', 'shellparms.out.xml', 'shellparms.task1.clone1.h5', 'shellparms.task1.in.xml', 'shellparms.task1.out.h5', 'shellparms.task1.out.xml']
Energy Density from the shell run: -0.344275 +/- 0.00183665
```

`parameter2xml shellparms` 会写出 `shellparms.in.xml` 和 `shellparms.task1.in.xml`，与 `writeInputFiles` 的作用完全相同。在参数和种子都相同的情况下，`loop` 得到的能量与 Python 运行的结果相同。在参数文件中，花括号之外的行适用于所有任务，而每个 `{ … }` 块会添加一个具有自己取值的任务。

## 10. 总结

```text
 You write          Layer 1 does                  Layer 2–4 do                       You get
 ─────────          ─────────────                 ────────────                       ───────
 parms dict    ──▶  writeInputFiles  ──▶ .in.xml ─▶ loop: parapack runs the task,  ─▶ .out.h5 ──▶ loadMeasurements
 or parm file  ──▶  parameter2xml                   lattice + model build H,                         ──▶ value ± error
                                                    loop updates, ALEA error bars,
                                                    HDF5 checkpoint and results
```

- `writeInputFiles` 和 `parameter2xml` 只写出 XML 文件，它们不运行任何东西。
- `runApplication` 只负责启动程序。所有的物理计算、调度和统计都在 C++ 中完成（第 2 层到第 4 层）。
- `.out.h5` 文件就是完整的结果。`loadMeasurements` 读取它；您也可以用 `pyalps.hdf5`、`h5py` 或任何 HDF5 工具读取它。

**下一篇：** [Inside ALPS 2：一个模型，多个程序](../inside02/)将展示晶格库和模型库为所有程序所共享：我们用精确对角化和两种不同的量子蒙特卡洛程序来求解同一个自定义模型。
