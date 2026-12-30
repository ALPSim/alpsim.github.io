---
title: "Inside ALPS 4：程序为程序提供输入"
linkTitle: "Inside ALPS 4：程序为程序提供输入"
description: "跟踪一次 DMFT 计算的数据：从 dmft 经杂质求解器 ct-hyb-segment 到 maxent。"
toc: true
math: true
weight: 4
cascade:
    type: docs
---
有些计算需要不止一个 ALPS 程序。在动力学平均场理论（DMFT）中，`dmft` 程序运行自洽循环，并在每次迭代中调用一个**杂质求解器**，即另一个独立的程序。之后，`maxent` 把虚时格林函数变换为实频轴上的谱。本笔记本沿着这条链追踪数据：每个程序写出什么，下一个程序读入什么，以及如何手动运行链中的一环。

**你将学到**

- `dmft` 与其杂质求解器如何通过 HDF5 文件相互传递数据；
- DMFT 计算的各个文件逐次迭代包含哪些内容；
- 如何在 `dmft` 交给它的同一输入上，单独运行杂质求解器 `ct-hyb-segment`；
- 如何把求解器的 $G(\tau)$ 传给 `maxent`，以及如何用数据检验所得的谱。

**你需要** `pip install pyalps` 和 `matplotlib`。已在 pyalps 3.1.0 上测试。整个笔记本运行约一分钟。[Inside ALPS 3](../inside03/) 介绍了 `ct-hyb-segment` 所基于的 mcbase 框架。

下载笔记本: [inside-04-programs-feed-programs.ipynb](/codes/inside/zh-cn/inside-04-programs-feed-programs.ipynb)

## 1. 代码地图上的这条链

```text
   parameters (text file)
        │
        ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ dmft                                     layer 2, own driver │
 │   start from the non-interacting G0                          │
 │   repeat:                                                    │
 │     write the impurity problem      ──▶ solver_in.h5         │
 │       (parameters, Δ(τ), U matrix,      /parameters, /Delta  │
 │        orbital energies)                /Umatrix, /MUvector  │
 │                                                              │
 │     run  "ct-hyb-segment in.h5 out.h5" ─────────────────┐    │
 │                                                         ▼    │
 │                              ┌──────────────────────────────┐│
 │                              │ ct-hyb-segment               ││
 │                              │ layer 2, built on mcbase     ││
 │                              │ samples the impurity, writes ││
 │                              │ /G_tau to out.h5             ││
 │                              └──────────────────────────────┘│
 │     read G(τ)                     ◀── solver_out.h5          │
 │     Fourier transform, self-energy, new G0 (self-consistency)│
 │     write G_tau_k, G_omega_k, selfenergy_k, …                │
 │   until G stops changing (CONVERGED) or MAX_IT               │
 └─────────────────────────────────────────────────────────────┘
        │  G(τ)
        ▼
     maxent                                   layer 2
        │
        ▼
     A(ω): the spectral function
```

`dmft` 并不链接求解器的代码。它用 `std::system` 把求解器作为一个独立的程序启动，就像你在终端里做的那样，并且只通过两个 HDF5 文件与它通信：求解器从第一个文件读取参数和 $\Delta$，并把 `/G_tau` 写入第二个文件。`SOLVER = hybridization` 和 `SOLVER = ct-hyb-segment` 是以这种方式工作的两个程序。

```python
import os, re, subprocess
import numpy as np
import matplotlib.pyplot as plt
import pyalps
import pyalps.hdf5 as hdf5

workdir = "inside04"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)
```

## 2. 模型与参数

我们求解贝特晶格上半满的单带 Hubbard 模型，这是一个标准的 DMFT 测试算例。跃迁为 $t$ 时，非相互作用态密度是半宽 $D = 2t$ 的半圆；我们取 $t = 1/\sqrt2$，于是 $D = \sqrt2$，并取 $U = 3$、逆温度 $\beta = 6$。

| 参数 | 读取者 | 含义 |
| :--- | :--- | :--- |
| `t`, `U`, `BETA`, `MU`, `H`, `FLAVORS`, `SITES` | `dmft` | 晶格模型：跃迁、相互作用、温度、化学势（0 为半满）、磁场、两种自旋 flavor、一个格点 |
| `OMEGA_LOOP`, `SYMMETRIZATION`, `MAX_IT`, `CONVERGED` | `dmft` | 自洽循环：在松原频率上进行，施加自旋对称性和粒子-空穴对称性，在 `MAX_IT` 次迭代后或 $G$ 的变化小于 `CONVERGED` 时停止 |
| `N`, `NMATSUBARA` | 两者 | 虚时上的 $N+1$ 个点，以及松原频率的个数 |
| `SOLVER`, `SC_WRITE_DELTA` | `dmft` | 由哪个程序求解杂质问题，以及把杂化函数 $\Delta(\tau)$ 传给它 |
| `MAX_TIME`, `SWEEPS`, `THERMALIZATION`, `N_MEAS`, `SEED` | 求解器 | 每次迭代的 Monte Carlo 时间（秒）、步数和随机数种子；`dmft` 会把它们转换成求解器自己的参数名 |

```python
parms = {
    "t": 1 / np.sqrt(2), "U": 3.0, "BETA": 6.0, "MU": 0.0, "H": 0.0,
    "FLAVORS": 2, "SITES": 1,
    "OMEGA_LOOP": 1, "SYMMETRIZATION": 1, "MAX_IT": 8, "CONVERGED": 0.005,
    "N": 250, "NMATSUBARA": 250,
    "SOLVER": "ct-hyb-segment", "SC_WRITE_DELTA": 1,
    "MAX_TIME": 3, "SWEEPS": 10**8, "THERMALIZATION": 1000, "N_MEAS": 1000, "SEED": 0,
}
parmfile = pyalps.writeParameterFile("hubbard", parms)
print(open(parmfile).read())
```

```text
t = 0.7071067811865475
U = 3.0
BETA = 6.0
MU = 0.0
H = 0.0
FLAVORS = 2
SITES = 1
OMEGA_LOOP = 1
SYMMETRIZATION = 1
MAX_IT = 8
CONVERGED = 0.005
N = 250
NMATSUBARA = 250
SOLVER = "ct-hyb-segment"
SC_WRITE_DELTA = 1
MAX_TIME = 3
SWEEPS = 100000000
THERMALIZATION = 1000
N_MEAS = 1000
SEED = 0
```

`dmft` 读取由 `name = value` 行组成的纯文本文件，而不是 XML 作业文件：它既不基于 scheduler，也不基于 parapack。

`dmft` 必须找到求解器程序。它在环境变量 `ALPS_BIN_PATH` 给出的文件夹中查找。`pyalps.runDMFT(parmfile)` 会把它设为软件包的 `bin/` 文件夹并运行 `dmft`；这里我们用 `subprocess` 做同样的事，以便保留日志。（在终端中，请自己设置 `ALPS_BIN_PATH`，以及 [Inside ALPS 1](../inside01/) 中介绍的 `PATH` 和 `ALPS_XML_PATH`。）

```python
dmft = pyalps.check_existence("dmft")
env = dict(os.environ, ALPS_BIN_PATH=os.path.dirname(dmft))
log = subprocess.run([dmft, parmfile], env=env,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout.splitlines()
print(len(log), "lines of log")
```

```text
801 lines of log
```

## 3. 阅读日志

日志混合了 `dmft` 以及它启动的每一次求解器运行的消息。`dmft` 自身输出的行讲述了循环的过程：

```python
for line in log:
    if line.startswith(("starting iteration", "dmft:", "convergence loop", "DMFT loop")):
        print(line)
    elif line.startswith("Calling external solver"):
        command = line.split(" as: ")[1]
        print("    runs:", os.path.basename(command.split('"')[1]), *command.split()[1:])
```

```text
starting iteration nr. 1
dmft: MU is measured from half filling: the impurity solver gets the orbital energy MU + sum_j U(f,j)/2 for flavor f, so MU = 0 is half filling for every flavor. Orbital energies: 1.5 1.5
    runs: ct-hyb-segment alps_external_solver_in_QudWxb alps_external_solver_out_ZWfVRp
starting iteration nr. 2
    runs: ct-hyb-segment alps_external_solver_in_9HTuCl alps_external_solver_out_HhiQHA
convergence loop: max diff in dressed Green (Matsubara freq): 0.0740482	(convergency criterion: 0.005)
starting iteration nr. 3
    runs: ct-hyb-segment alps_external_solver_in_zIH9zq alps_external_solver_out_q301UW
convergence loop: max diff in dressed Green (Matsubara freq): 0.0411204	(convergency criterion: 0.005)
starting iteration nr. 4
    runs: ct-hyb-segment alps_external_solver_in_pYobmx alps_external_solver_out_vDDKdo
convergence loop: max diff in dressed Green (Matsubara freq): 0.0211146	(convergency criterion: 0.005)
starting iteration nr. 5
    runs: ct-hyb-segment alps_external_solver_in_gK2zTj alps_external_solver_out_Q9hiOC
convergence loop: max diff in dressed Green (Matsubara freq): 0.0101691	(convergency criterion: 0.005)
starting iteration nr. 6
    runs: ct-hyb-segment alps_external_solver_in_GlBY3O alps_external_solver_out_1hYWjX
convergence loop: max diff in dressed Green (Matsubara freq): 0.00518749	(convergency criterion: 0.005)
starting iteration nr. 7
    runs: ct-hyb-segment alps_external_solver_in_YgFRjo alps_external_solver_out_ZK8QoJ
convergence loop: max diff in dressed Green (Matsubara freq): 0.00158714	(convergency criterion: 0.005)
DMFT loop converged after 7 iterations: max diff 0.00158714 <= CONVERGED = 0.005.
```

- `dmft: MU is measured from half filling …` —— `dmft` 为求解器转换其参数。求解器得到的轨道能量为 $U/2 = 1.5$，对应半满。
- `runs: ct-hyb-segment alps_external_solver_in_… alps_external_solver_out_…` —— 每次迭代都把求解器作为一个新进程启动，输入和输出 HDF5 文件以一个临时文件命名。`dmft` 读完后会删除这两个文件；若设置参数 `TMPNAME = name`，则改用 `name.in.h5` 和 `name.out.h5`。
- `convergence loop: max diff …` —— 两次迭代之间 $G(i\omega_n)$ 的最大变化。当它降到 `CONVERGED` 以下时，循环停止。

在 `dmft` 的各行之间，每次求解器运行都会打印自己的日志，开头如下：

```python
start = next(i for i, l in enumerate(log) if l.startswith("Calling external solver"))
print("\n".join(l for l in log[start + 1:start + 40] if l.strip() and not l.startswith("*"))[:2500])
```

```text
Warning::parameter U_MATRIX exists, ignoring parameter U
(effective) U matrix with 2 orbitals: 
0 3 
3 0 
(effective) chemical potential with 2 orbitals: 
1.5 1.5 
local configuration: 
0 empty
1 empty
the hybridization function is: 
0 -0.25 -0.25 
1 -0.246668 -0.246668 
2 -0.243407 -0.243407 
3 -0.240214 -0.240214 
4 -0.237089 -0.237089 
5 -0.234029 -0.234029 
6 -0.231034 -0.231034 
7 -0.228102 -0.228102 
8 -0.225231 -0.225231 
9 -0.22242 -0.22242 
... *** etc *** ...
250 -0.25 -0.25 
Hybridization Expansion Simulation CT-HYB
Part of the ALPS DMFT Project
Usage requires citation of the ALPS CT-HYB paper and the ALPS paper
Refer to the documentation for more information.
process 0 starting simulation
based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt
```

## 4. 循环产生的文件

`dmft` 为每次迭代 $k$ 写出文本文件，并把最后一次迭代的文件再以不带编号的文件名写一遍：

```python
files = sorted(os.listdir("."))
iterations = max(int(m.group(1)) for f in files if (m := re.fullmatch(r"G_tau_(\d+)", f)))
print("iterations:", iterations)
print([f for f in files if not re.search(r"_\d+$", f)])
print([f for f in files if f.endswith("_1")])
```

```text
iterations: 7
['Delta_itime.dat', 'G0omega_output', 'G_omega', 'G_tau', 'Im_delta_matsubara.dat', 'hubbard', 'hubbard.h5']
['G0_omega_1', 'G0_omegareal_1', 'G0_tau_1', 'G_omega_1', 'G_omegareal_1', 'G_tau_1', 'selfenergy_1']
```

| 文件 | 内容（各列） |
| :--- | :--- |
| `G0_omega_k`, `G0_tau_k` | 浴格林函数 $\mathcal{G}_0$，它定义了第 $k$ 次迭代的杂质问题 |
| `G_tau_k` | 求解器返回的杂质 $G(\tau)$：$\tau$，然后每个 flavor 一列 |
| `G_omega_k` | 它的傅里叶变换：$\omega_n$，然后每个 flavor 一列 $\mathrm{Im}\,G(i\omega_n)$ |
| `selfenergy_k` | $\Sigma(i\omega_n) = \mathcal{G}_0^{-1} - G^{-1}$：$\omega_n$，然后每个 flavor 的 $\mathrm{Re}$ 和 $\mathrm{Im}$ |
| `Delta_itime.dat` | **最后一次**迭代中传给求解器的杂化函数 $\Delta(\tau)$ |
| `G0omega_output` | 最后的 $\mathcal{G}_0$，可通过 `G0OMEGA_INPUT = G0omega_output` 继续计算 |
| `hubbard.h5` | 参数以及每次迭代的结果，HDF5 格式 |

画出每次迭代的 $G(\tau)$ 和 $\Sigma(i\omega_n)$，可以看到循环逐渐收敛：

```python
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
for k in range(1, iterations + 1):
    g = np.loadtxt(f"G_tau_{k}")
    s = np.loadtxt(f"selfenergy_{k}")
    color = plt.cm.viridis(k / iterations)
    ax1.plot(g[:, 0], g[:, 1], color=color, label=f"iteration {k}")
    ax2.plot(s[:30, 0], s[:30, 2], "o-", ms=3, color=color)
ax1.set(xlabel=r"$\tau$", ylabel=r"$G(\tau)$", title="impurity Green's function")
ax2.set(xlabel=r"$\omega_n$", ylabel=r"Im $\Sigma(i\omega_n)$", title="self-energy")
ax1.legend(fontsize=8)
plt.tight_layout()
plt.show()
```

![](/figs/inside/inside-04-programs-feed-programs-1.png)

第一次迭代从非相互作用的浴出发，因此 $|G(\beta/2)|$ 过大：$\omega = 0$ 附近的权重过多。之后的曲线彼此重合。每次迭代都有 $G(0) = G(\beta) = -1/2$，这正是半满时所要求的。

## 5. 手动运行求解器

为了说明求解器只是一个普通程序，我们亲自把最后一次迭代的杂质问题交给 `ct-hyb-segment`。`Delta_itime.dat` 存放 $\Delta(\tau)$：每个 $\tau$ 点一行，先是 $\tau$，然后每个 flavor 一列。这正是求解器读取的文本格式（它只把第一列当作标签）。

`ct-hyb-segment` 读取 INI 文件。它的 `MU` 与 `dmft` 一样从半满算起，因此 `MU = 0` 给出与 `dmft` 传入的相同的轨道能量 $U/2$。Monte Carlo 部分的选项带有前缀 `cthyb.`。结果写入 `sim.h5`。

```python
with open("impurity.ini", "w") as f:
    f.write(f'''BETA = {parms["BETA"]}
U = {parms["U"]}
MU = 0
FLAVORS = 2
N = {parms["N"]}
NMATSUBARA = {parms["NMATSUBARA"]}
MAX_TIME = 10
SEED = 1
cthyb.DELTA = "Delta_itime.dat"
cthyb.N_MEAS = 10
cthyb.SWEEPS = 1000000000
cthyb.THERMALIZATION = 10000
''')

run = subprocess.run([pyalps.check_existence("ct-hyb-segment"), "impurity.ini"],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print("exit status", run.returncode)
print("new files:", sorted(set(os.listdir(".")) - set(files) - {"impurity.ini"}))
```

```text
exit status 0
new files: ['Fw.dat', 'Gw.dat', 'Sw.dat', 'sim.h5']
```

`sim.h5` 与 `dmft` 在每次求解器运行后读取的文件属于同一类。`/G_tau/0/mean/value` 是 flavor 0 的 $G(\tau)$；`/simulation/results` 存放带误差棒的 Monte Carlo 观测量，其中包括 `g_0`（测得的 $G(\tau)$ 及其误差）和各密度。

```python
ar = hdf5.archive("sim.h5", "r")
print("top level:", ar.list_children("/"))
print("results:  ", ar.list_children("/simulation/results")[:10], "…")

G = (ar["/G_tau/0/mean/value"] + ar["/G_tau/1/mean/value"]) / 2          # 对两个自旋取平均
dG = np.hypot(ar["/simulation/results/g_0/mean/error"],
              ar["/simulation/results/g_1/mean/error"]) / 2
dG[0], dG[-1] = dG[1], dG[-2]       # 端点由密度固定；使用相邻点的误差
for f in (0, 1):
    n, dn = ar[f"/simulation/results/density_{f}/mean/value"], ar[f"/simulation/results/density_{f}/mean/error"]
    print(f"density of flavor {f}: {n:.4f} ± {dn:.4f}")
```

```text
top level: ['parameters', 'simulation', 'G_omega', 'F_omega', 'G_tau', 'S_omega']
results:   ['order_1', 'gw_re_1', 'density_0', 'density_1', 'g_1', 'gw_re_0', 'order_histogram_1', 'gw_im_0', 'g_0', 'order_histogram_total'] …
density of flavor 0: 0.5014 ± 0.0062
density of flavor 1: 0.4984 ± 0.0062
```

两个密度在误差棒范围内都等于 $1/2$：求解器处于半满。将它的 $G(\tau)$ 与 `dmft` 在最后一次迭代中由它自己的求解器运行得到的结果比较：

```python
tau, G_dmft = np.loadtxt(f"G_tau_{iterations}", usecols=(0, 1), unpack=True)
mid = len(tau) // 2
dev = (G - G_dmft) / dG
print(f"G(beta/2): by hand {G[mid]:.4f} ± {dG[mid]:.4f}   from dmft {G_dmft[mid]:.4f}")
print(f"points within 2 error bars: {np.mean(abs(dev) < 2):.0%}")

plt.figure(figsize=(5, 3.5))
plt.errorbar(tau, G, dG, fmt=".", ms=2, lw=0.5, label="ct-hyb-segment by hand")
plt.plot(tau, G_dmft, "r-", label=f"dmft, iteration {iterations}")
plt.xlabel(r"$\tau$"); plt.ylabel(r"$G(\tau)$"); plt.legend()
plt.show()
```

```text
G(beta/2): by hand -0.0766 ± 0.0042   from dmft -0.0735
points within 2 error bars: 96%
```

![](/figs/inside/inside-04-programs-feed-programs-2.png)

两者在 Monte Carlo 误差范围内一致：给定相同的 $\Delta(\tau)$，无论由 `dmft` 启动还是由你启动，求解器算出的 $G(\tau)$ 都相同。（`dmft` 的曲线更平滑，因为在 `SYMMETRIZATION = 1` 时，`dmft` 会利用自旋对称性和粒子-空穴对称性取平均。）

求解器也可以在 Python 内部使用，无需单独的进程：`pyalps.cthyb_segment.solve(parameters)` 通过一个编译好的扩展模块（代码地图的第 1 层）调用同一套 C++ 代码。它的参数与 INI 文件中的相同。

## 6. 用 `maxent` 从 $G(\tau)$ 得到谱

$G(\tau)$ 与谱函数 $A(\omega)$ 的关系为

$$G(\tau) = -\int d\omega\, \frac{e^{-\tau\omega}}{1 + e^{-\beta\omega}}\, A(\omega).$$

从带噪声的 $G(\tau)$ 恢复 $A(\omega)$ 是一个病态问题；`maxent` 选取在误差棒范围内拟合数据、且概率最大的光滑谱。它需要误差棒，这就是我们使用求解器自身的输出、而不是 `dmft` 的文本文件的原因。`maxent` 读取的数据每行为序号、值和误差，位于从 $0$ 到 $\beta$ 的 $N+1$ 个均匀点上。

```python
import pyalps.maxent

np.savetxt("Gtau_for_maxent.dat", np.column_stack([np.arange(len(G)), G, dG]),
           fmt=["%d", "%.12e", "%.12e"])

pyalps.maxent.AnalyticContinuation({
    "BETA": parms["BETA"],
    "NDAT": len(G),
    "DATA": "Gtau_for_maxent.dat",
    "OMEGA_MAX": 6.0,
    "NFREQ": 400,
    "TEXT_OUTPUT": True,
    "BASENAME": "spectrum",
})
print("maxent wrote:", sorted(f for f in os.listdir(".") if f.startswith("spectrum")))
```

```text
Using flat default model
using kernel fermionic in domain time without ph symmetry
# 0	9101.26
# 1	5747.34
# 2	3506.45
# 3	2100.18
# 4	1094.61
# 5	521.512
# 6	233.58
# 7	98.7564
# 8	39.0738
# 9	14.4982
# 10	5.0815
# 11	1.69688
# 12	0.531149
# 13	0.158095
minimal chi2: 0.9335
based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS maximum entropy analytic continuation         *
* (CQMP/Maxent):                                                               *
* Framework: [1]; Algorithm: [2], [3]; Implementation: [4]                     *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] R. K. Bryan, European Biophysics Journal 18, 165 (1990).                 *
* [3] M. Jarrell, J. E. Gubernatis, Physics Reports 269, 133 (1996).           *
* [4] R. Levy, J. P. F. LeBlanc, E. Gull, Computer Physics Communications 215, *
*     149 (2017).                                                              *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

posterior probability of the default model: 3.37625e-70
maxent wrote: ['spectrum.avspec.dat', 'spectrum.chi2.dat', 'spectrum.chispec.dat', 'spectrum.fits.dat', 'spectrum.maxspec.dat', 'spectrum.out.h5', 'spectrum.prob.dat', 'spectrum.spex.dat']
[... 47 more lines ...]
alpha it: 46	Q = 0.5chi^2-\alpha*entropy: 118.782	norm: 1.00321	
alpha it: 47	Q = 0.5chi^2-\alpha*entropy: 118.723	norm: 1.00296	
alpha it: 48	Q = 0.5chi^2-\alpha*entropy: 118.671	norm: 1.00274	
alpha it: 49	Q = 0.5chi^2-\alpha*entropy: 118.626	norm: 1.00255	
alpha it: 50	Q = 0.5chi^2-\alpha*entropy: 118.587	norm: 1.00239	
alpha it: 51	Q = 0.5chi^2-\alpha*entropy: 118.553	norm: 1.00226	
alpha it: 52	Q = 0.5chi^2-\alpha*entropy: 118.523	norm: 1.00214	
alpha it: 53	Q = 0.5chi^2-\alpha*entropy: 118.497	norm: 1.00205	
alpha it: 54	Q = 0.5chi^2-\alpha*entropy: 118.475	norm: 1.00197	
alpha it: 55	Q = 0.5chi^2-\alpha*entropy: 118.456	norm: 1.00191	
alpha it: 56	Q = 0.5chi^2-\alpha*entropy: 118.44	norm: 1.00187	
alpha it: 57	Q = 0.5chi^2-\alpha*entropy: 118.426	norm: 1.00183	
alpha it: 58	Q = 0.5chi^2-\alpha*entropy: 118.414	norm: 1.00181	
alpha it: 59	Q = 0.5chi^2-\alpha*entropy: 118.403	norm: 1.00179	
Ng: 9.22631
```

`maxent` 会打印其核的奇异值，以及对每个 $\alpha$ 的计算进度。它同样是一个独立的程序（在终端中运行 `maxent spectrum.in.h5`）；`pyalps.maxent.AnalyticContinuation` 在 Python 内部运行同一套代码。`spectrum.avspec.dat` 存放对正则化参数 $\alpha$ 取平均后的谱，各列为 $\omega$、$A(\omega)$ 和默认模型。

```python
w, A, default = np.loadtxt("spectrum.avspec.dat", unpack=True)
dw = w[1] - w[0]

plt.figure(figsize=(5, 3.5))
plt.plot(w, A, label="DMFT + MaxEnt, U = 3")
D = np.sqrt(2)
w0 = np.linspace(-D, D, 400)
plt.plot(w0, 2 / (np.pi * D**2) * np.sqrt(D**2 - w0**2), "k--", lw=1, label="U = 0 (semicircle)")
plt.xlabel(r"$\omega$"); plt.ylabel(r"$A(\omega)$"); plt.legend(loc="upper right", fontsize=8); plt.xlim(-5, 5)
plt.show()

print(f"total weight  ∫A dω = {A.sum() * dw:.3f}   (should be close to 1)")
```

![](/figs/inside/inside-04-programs-feed-programs-3.png)

```text
total weight  ∫A dω = 1.016   (should be close to 1)
```

与非相互作用的半圆相比，相互作用把权重从 $\omega = 0$ 处移到了两个宽的侧峰上：在 $U = 3 \approx 2.1\,D$ 和这一温度下，系统接近 Mott 渡越区。更精细的结构，例如窄的准粒子峰或尖锐的 Hubbard 带，需要更小的误差棒：MaxEnt 只显示数据所支持的内容。

**用数据检验谱。** 谱的好坏取决于它对数据的拟合。把 $A(\omega)$ 代回核中，必须在误差棒范围内重现输入的 $G(\tau)$：

```python
K = -np.exp(-np.outer(tau, w)) / (1 + np.exp(-parms["BETA"] * w))
G_back = K @ A * dw
chi2 = np.mean(((G_back - G) / dG) ** 2)
print(f"G(beta/2): data {G[mid]:.4f} ± {dG[mid]:.4f}   from the spectrum {G_back[mid]:.4f}")
print(f"mean squared deviation in units of the error bars: {chi2:.2f}   (about 1 for a good fit)")
```

```text
G(beta/2): data -0.0766 ± 0.0042   from the spectrum -0.0724
mean squared deviation in units of the error bars: 0.98   (about 1 for a good fit)
```

## 7. 小结

```text
 hubbard (text parameters)
   │  dmft  ──writes──▶ solver_in.h5 ──▶ ct-hyb-segment ──▶ solver_out.h5 ──reads──▶ dmft    × iterations
   │                                     (or: hybridization, or your own program)
   ▼
 G_tau_k, G_omega_k, selfenergy_k, Delta_itime.dat, hubbard.h5
   │  ct-hyb-segment impurity.ini   (one link of the chain, by hand)
   ▼
 sim.h5 : G(τ) with error bars
   │  maxent
   ▼
 spectrum.avspec.dat : A(ω)
```

- `dmft` 是一个驱动程序：它负责自洽计算，把杂质问题留给一个独立的程序，两者仅通过具有固定路径（`/parameters`、`/Delta`、`/G_tau`）的 HDF5 文件相连。
- 每一环都可以单独运行。这就是测试求解器、继续计算或替换链中某个程序的方法。
- 来自不同框架的程序之所以能够协同工作，是因为它们共享第 4 层的文件格式（HDF5、ALPS 参数），而不是因为它们共享代码。
- 解析延拓需要误差棒，因此要把求解器的 Monte Carlo 输出交给 `maxent`，并且始终检查谱能否重现数据。
