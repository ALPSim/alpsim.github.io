---
title: "Inside ALPS 3：你的程序由哪个框架运行？"
linkTitle: "Inside ALPS 3：你的程序由哪个框架运行？"
description: "scheduler、parapack 和 mcbase 三种框架：中断与继续运行、比较它们的文件，并在 mcbase 上编写蒙特卡罗程序。"
toc: true
math: true
weight: 3
cascade:
    type: docs
---
每个 ALPS 模拟程序都构建在一个**框架**（代码地图中的第 3 层）之上。框架是程序中与物理无关的部分：它读取参数、运行每个任务、决定何时停止、保存检查点、恢复被中断的运行，并计算误差棒。ALPS 有三个框架，程序使用哪一个，决定了你如何运行它、停止它以及继续它。

**你将学到**

- 框架一步一步地做了什么；
- 如何判断一个程序使用哪个框架；
- **parapack**（`loop`）和 **scheduler**（`dirloop_sse`）如何在达到时间限制时停止、如何从检查点继续，以及它们的文件有何不同；
- **mcbase** 如何工作：在它之上用 Python 编写一个小型蒙特卡洛程序。

**你需要** `pip install pyalps`。已在 pyalps 3.1.0 下测试。[Inside ALPS 1](../inside01/) 介绍了一次运行所产生的文件。

下载笔记本: [inside-03-frameworks.ipynb](/codes/inside/zh-cn/inside-03-frameworks.ipynb)

## 1. 框架做什么

```text
 parameters (job file, parameter file or dict)
   │
   ▼  read the parameters, make one task per parameter set
   │
   ├─▶ for each task:
   │      start one or more independent Monte Carlo runs ("clones" or "runs")
   │      │
   │      │  ┌────────────────────────────────────────────┐
   │      └─▶│ repeat:  update()   ← the program's physics │
   │         │          measure()  ← the program's physics │
   │         │ until the work is done or time is up        │
   │         └────────────────────────────────────────────┘
   │      save a checkpoint (configuration + measurements)
   │      combine the runs, compute means and error bars → results file
   │
   ▼
 results (.out.h5)  — or checkpoints to continue from next time
```

程序只提供标有 *physics* 的两个方框，其余一切都属于框架。在 ALPS 中：

| 框架 | 源代码 | 基于它的程序 | 识别方法 |
| :--- | :--- | :--- | :--- |
| **scheduler** | `src/alps/scheduler` | `spinmc`、`dirloop_sse`、`worm`、`qwl`、`fulldiag`、`sparsediag`、`dmrg`、`hirschfye` | 日志中有 `using the ALPS parallelizing scheduler`；文件为 `*.run1.h5` |
| **parapack** | `src/alps/parapack` | `loop`、`simplemc` | 日志中有 `using ALPS/parapack scheduler`；文件为 `*.clone1.h5` |
| **mcbase** | `src/alps/mc` | `ct-hyb-segment`、`hybridization`、`interaction`、`ctaux`，以及 Python 模拟 | 输入是参数或 HDF5 文件，而不是 XML 作业文件；一个带有 `update` 和 `measure` 的 Python 类 |

scheduler 最古老；parapack 增加了多线程、温度集合和副本交换；mcbase 来自 ALPSCore，是最新的。物理结果与框架无关，框架只决定你如何驱动程序。

```python
import os, subprocess, time
import pyalps
import pyalps.hdf5 as hdf5

pkg = os.path.dirname(pyalps.__file__)
workdir = "inside03"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)

def run(program, *args):
    # 运行一个 ALPS 程序，并返回其日志中除引用信息框以外的各行
    out = subprocess.run([pyalps.check_existence(program), *args],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return [l for l in out.stdout.splitlines() if l.strip() and not l.startswith("*")]

def count(h5file, observable="Energy Density"):
    # 结果文件中某个观测量的测量次数及其当前估计值
    ar = hdf5.archive(h5file, "r")
    base = "/simulation/results/" + observable
    return ar[base + "/count"], ar[base + "/mean/value"], ar[base + "/mean/error"]
```

## 2. 两个程序使用同一个模型

我们在 16 × 16 的正方晶格上模拟自旋 1/2 海森堡反铁磁体，温度 $T = 0.3$，扫描次数足够多，使一次运行需要数秒。两个程序读取相同的参数。

```python
parms = {
    "LATTICE": "square lattice",
    "L": 16,
    "MODEL": "spin",
    "local_S": 0.5,
    "J": 1,
    "T": 0.3,
    "THERMALIZATION": 2000,
    "SWEEPS": 60000,
    "SEED": 3,
}
pp_job = pyalps.writeInputFiles("pp", [dict(parms, ALGORITHM="loop")])
ss_job = pyalps.writeInputFiles("ss", [parms])
print(pp_job, ss_job)
```

```text
pp.in.xml ss.in.xml
```

## 3. parapack：`loop`

基于 scheduler 或 parapack 的程序都接受 `-T seconds`（或 `--time-limit`），使程序在该时间之后停止。我们给 `loop` 2 秒，这不足以让它完成。

```python
log = run("loop", "-T", "2", "pp.in.xml")
print("\n".join(l for l in log if "parapack" in l or "time limit" in l or "suspended (" in l))
print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("pp")))
```

```text
using ALPS/parapack scheduler
  time limit = 2 seconds
[2026-Dec-20 11:24:03]: time limit reached
[2026-Dec-20 11:24:03]: clone[1,1] suspended (59.5% done) on threadgroup[1]

files: ['pp.in.xml', 'pp.task1.clone1', 'pp.task1.clone1.h5', 'pp.task1.in.xml', 'pp.task1.out.h5', 'pp.task1.out.xml']
```

parapack **挂起**（suspended）了这个克隆（clone），并写出两个检查点文件：

- `pp.task1.clone1.h5` 保存参数、运行日志以及到目前为止的测量结果；
- `pp.task1.clone1` 保存模拟本身的构型（loop 和自旋），以便能从停止的地方精确地继续。

它还对已有的数据做了分析：`pp.task1.out.h5` 中已经包含结果，只是测量次数比完成的运行少，误差棒也更大。

```python
n, mean, err = count("pp.task1.out.h5")
print(f"after 2 s:  {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
after 2 s:   34864 measurements, E/N = -0.65976 ± 0.00036
```

要继续，只需再次运行**同一个作业文件**。parapack 会发现被挂起的克隆，加载它的检查点并继续运行。没有时间限制时，它会一直运行到结束。

```python
log = run("loop", "pp.in.xml")
print("\n".join(l for l in log if "resuming" in l or "finished" in l))
n, mean, err = count("pp.task1.out.h5")
print(f"\nfinished:   {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
print("files:", sorted(f for f in os.listdir(".") if f.startswith("pp")))
```

```text
  new = 1, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 0, skipped = 0
[2026-Dec-20 11:24:03]: resuming a suspended clone[1,1] on threadgroup[1]
[2026-Dec-20 11:24:05]: clone[1,1] finished on threadgroup[1]
[2026-Dec-20 11:24:05]: all tasks have been finished
  new = 0, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 1, skipped = 0

finished:    60000 measurements, E/N = -0.65956 ± 0.00027
files: ['pp.in.xml', 'pp.out.xml', 'pp.task1.clone1.h5', 'pp.task1.in.xml', 'pp.task1.out.h5', 'pp.task1.out.xml']
```

现在测量次数等于 `SWEEPS`，与不中断的运行相同。构型文件 `pp.task1.clone1` 已经消失：parapack 只为尚未完成的克隆保留它。

## 4. scheduler：`dirloop_sse`

scheduler 每隔几秒才检查一次时间限制：`--Tmin` 和 `--Tmax` 设置两次检查之间的最短和最长时间（默认分别为 60 秒和 900 秒）。我们把两者都设为 1 秒，使 2 秒的时间限制能被及时发现。

```python
log = run("dirloop_sse", "-T", "2", "--Tmin", "1", "--Tmax", "1", "ss.in.xml")
print("\n".join(l for l in log if "scheduler" in l or "Time limit" in l or "Checkpointing" in l))
print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("ss")))
n, mean, err = count("ss.task1.out.h5")
print(f"\nafter 2 s:  {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
using the ALPS parallelizing scheduler
Time limit exceeded
Checkpointing Simulation 1

files: ['ss.in.xml', 'ss.out.xml', 'ss.task1.in.xml', 'ss.task1.out.h5', 'ss.task1.out.run1', 'ss.task1.out.run1.h5', 'ss.task1.out.xml']

after 2 s:   50054 measurements, E/N = -0.65984 ± 0.00029
```

scheduler 的文件与 parapack 不同：

- 检查点是 `ss.task1.out.run1.h5` 加上 `ss.task1.out.run1`（是一个*运行*（run），而不是*克隆*）；
- 作业的输出文件 `ss.out.xml` 已经写出，并把该任务标记为正在运行：

```python
print(open("ss.out.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="/path/to/site-packages/pyalps/xml/ALPS.xsl"?>
<JOB xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/job.xsd">
  <TASK status="running">
    <INPUT file="ss.task1.out.xml"/>
  </TASK>
</JOB>
```

要继续，需要在**输出**文件 `ss.out.xml` 上运行程序，该文件记录了每个任务的进度。如果再次运行 `ss.in.xml`，则会从头开始一次新的运行，并覆盖已有结果。

```python
log = run("dirloop_sse", "--Tmin", "1", "--Tmax", "1", "ss.out.xml")
print("\n".join(l for l in log if "Loading" in l or "Finished" in l))
n, mean, err = count("ss.task1.out.h5")
print(f"\nfinished:   {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
Loading information about run 1 from file /home/user/inside03/ss.task1.out.run1
Loading run 1 locally on 0
Finished with everything.

finished:    60000 measurements, E/N = -0.65996 ± 0.00026
```

两个程序模拟的是同一个模型，因此它们的能量应在误差棒范围内一致：

```python
(_, a, da), (_, b, db) = count("pp.task1.out.h5"), count("ss.task1.out.h5")
print(f"loop        {a:.5f} ± {da:.5f}")
print(f"dirloop_sse {b:.5f} ± {db:.5f}")
print(f"difference  {(a - b) / (da**2 + db**2) ** 0.5:+.1f} combined error bars")
```

```text
loop        -0.65956 ± 0.00027
dirloop_sse -0.65996 ± 0.00026
difference  +1.1 combined error bars
```

## 5. mcbase：只写物理，框架现成可用

mcbase 是最能直接使用的框架，因为它在 Python 中以 `pyalps.ngs.mcbase` 的形式提供。你只需编写一个包含四个方法的类，其余部分通过继承获得：

| 你编写 | mcbase 提供 |
| :--- | :--- |
| `update()`：一次蒙特卡洛扫描 | `self.parameters`、`self.random`（一个已设定种子的随机数生成器） |
| `measure()`：记录观测量 | `self.measurements`，带分箱（binning）和误差分析 |
| `fraction_completed()`：已完成的工作比例 | `run(stop)`：update/measure 循环，直到完成或 `stop()` 为真 |
| `save(ar)`、`load(ar)`：你自己的状态 | 将参数、测量结果和随机数生成器保存到 HDF5 并从中加载 |

下面是一维 Ising 模型 $H = -\sum_i s_i s_{i+1}$，采用单自旋 Metropolis 更新：

```python
import numpy as np
import pyalps.ngs as ngs

class IsingChain(ngs.mcbase):
    def __init__(self, parms, seed=42):
        ngs.mcbase.__init__(self, parms, seed)
        self.measurements << ngs.RealObservable("Energy Density")
        self.measurements << ngs.RealObservable("Magnetization^2")
        self.L = int(self.parameters["L"])
        self.beta = 1.0 / float(self.parameters["T"])
        self.thermalization = int(self.parameters["THERMALIZATION"])
        self.total = int(self.parameters["SWEEPS"])
        self.sweeps = 0
        self.spins = np.array([1.0 if self.random() < 0.5 else -1.0 for _ in range(self.L)])

    def update(self):
        for _ in range(self.L):
            i = int(self.L * self.random())
            field = self.spins[(i + 1) % self.L] + self.spins[i - 1]
            if self.random() < np.exp(-2 * self.beta * self.spins[i] * field):
                self.spins[i] *= -1

    def measure(self):
        self.sweeps += 1
        if self.sweeps > self.thermalization:
            self.measurements["Energy Density"] << -np.dot(self.spins, np.roll(self.spins, 1)) / self.L
            self.measurements["Magnetization^2"] << self.spins.mean() ** 2

    def fraction_completed(self):
        if self.sweeps < self.thermalization:
            return 0.0
        return (self.sweeps - self.thermalization) / self.total

    def save(self, ar):
        ngs.mcbase.save(self, ar)
        ar["checkpoint/sweeps"] = self.sweeps
        ar["checkpoint/spins"] = self.spins

    def load(self, ar):
        ngs.mcbase.load(self, ar)
        self.sweeps = int(ar["checkpoint/sweeps"])
        self.spins = np.array(ar["checkpoint/spins"])
```

`run(stop)` 反复调用 `update()` 和 `measure()`，直到 `fraction_completed()` 达到 1 或 `stop()` 返回 `True`。我们在 5000 次扫描后停止，以模拟时间限制，然后保存检查点，并在一个**新**对象中继续，就像一个新进程那样。

```python
ising_parms = {"L": 16, "T": 2.0, "THERMALIZATION": 1000, "SWEEPS": 20000}

sim = IsingChain(ising_parms, seed=42)
done = sim.run(lambda: sim.sweeps >= 5000)
print("finished:", done, " sweeps:", sim.sweeps, f" fraction: {sim.fraction_completed():.2f}")

with hdf5.archive("ising.clone0.h5", "w") as ar:
    ar["/"] = sim                       # 调用 sim.save(ar)

resumed = IsingChain(ising_parms, seed=42)
with hdf5.archive("ising.clone0.h5", "r") as ar:
    resumed.load(ar)
print("resumed at sweep", resumed.sweeps)
done = resumed.run(lambda: False)
print("finished:", done, " sweeps:", resumed.sweeps)
```

```text
finished: False  sweeps: 5000  fraction: 0.20
resumed at sweep 5000
finished: True  sweeps: 21000
```

`collectResults` 把测量数据转换为带误差棒的结果，`saveResults` 以与 C++ 程序相同的布局写出它们，因此 `loadMeasurements` 可以像读取任何其他 ALPS 结果文件一样读取它们。

```python
results = ngs.collectResults(resumed)
with hdf5.archive("ising.out.h5", "w") as ar:
    ngs.saveResults(results, resumed.parameters, ar, "/simulation/results")

E = pyalps.loadMeasurements(["ising.out.h5"], ["Energy Density"])[0][0].y[0]

# 周期性 Ising 环的精确能量：E/N = -t (1 + t^(L-2)) / (1 + t^L)，t = tanh(beta)
L, beta = 16, 1 / 2.0
t = np.tanh(beta)
exact = -t * (1 + t ** (L - 2)) / (1 + t ** L)
print(f"Monte Carlo {E.mean:.5f} ± {E.error:.5f}   exact {exact:.5f}"
      f"   difference {(E.mean - exact) / E.error:+.1f} error bars")
```

```text
Monte Carlo -0.46420 ± 0.00227   exact -0.46212   difference -0.9 error bars
```

基于 mcbase 的 C++ 程序（`ct-hyb-segment`、`hybridization`、`interaction`、`ctaux`）也是用同样的方式编写的，只是 `update` 和 `measure` 用 C++ 实现；[Inside ALPS 4](../inside04/) 会运行其中一个。

## 6. 小结

| | scheduler | parapack | mcbase |
| :--- | :--- | :--- | :--- |
| 示例 | `dirloop_sse` | `loop` | 上面的 `IsingChain`、`ct-hyb-segment` |
| 输入 | XML 作业文件（`writeInputFiles`、`parameter2xml`） | XML 作业文件 | 参数（dict、文件或 HDF5） |
| 检查点 | `*.out.run1.h5` + `*.out.run1` | `*.clone1.h5` + `*.clone1` | 由 `save` 写出的内容，按惯例为 `*.clone0.h5` |
| 停止 | `-T seconds`（每隔 `--Tmin` … `--Tmax` 秒检查一次） | `-T seconds` | `run` 的 `stop` 回调函数 |
| 继续 | 在 `*.out.xml` 上运行程序 | 再次在 `*.in.xml` 上运行程序 | `load` 检查点，再次调用 `run` |
| 结果 | `*.task1.out.h5` | `*.task1.out.h5` | `saveResults` → 相同布局 |
| 并行 | MPI（`--mpi`） | 多线程（`-r`、`-p`）和 MPI | MPI（`mpiadapter`，C++ 中） |
| 其他功能 | | 温度集合、副本交换 | Python 子类 |

- 程序的物理部分位于其 update 和 measure 步骤中；停止、检查点和误差分析都来自框架。
- 要判断一个程序使用哪个框架，可以查看其日志的前几行或其检查点文件。
- 使用 `runApplication` 时，以 `T=seconds` 的形式传入时间限制。（在 pyalps 3.1.0 中，`runApplication(..., Tmax=…)` 传递的选项名拼写有误，因此在需要 `--Tmax` 时，请像上面那样直接调用程序。）

**下一篇：** [Inside ALPS 4：程序为程序提供输入](../inside04/) 跟踪一个 DMFT 计算中的数据，从 `dmft` 经过杂质求解器，一直到 `maxent`。
