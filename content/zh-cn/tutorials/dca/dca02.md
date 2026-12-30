---
title: DCA-02 三维奈尔转变
math: true
toc: true
---

## 三维 Hubbard 模型的反铁磁转变

半满时，简单立方晶格上的 Hubbard 模型在奈尔温度 $T_N$ 以下形成反铁磁序：立方晶格两个子格上的电子获得相反的自旋极化，交错磁化强度 $m_s$ 变为非零。在二维中，Mermin–Wagner 定理禁止任何有限温度下的这种序，但在三维中转变确实存在，其温度是所有声称能描述关联电子磁性的方法的基准。弱耦合时 $T_N$ 指数地小（由费米面嵌套驱动的 Slater 反铁磁体）；强耦合时模型映射为交换常数 $J=4t^2/U$ 的 Heisenberg 反铁磁体，$T_N\propto J$ 随 $1/U$ 减小。在两者之间，约 $U\approx 8t$ 或 $U\approx 2W/3$ 处（$W=12t$ 为带宽），$T_N$ 达到最大。

单格点动力学平均场理论（DMFT，[DMFT-09](../../dmft/dmft09)）能够描述有序相，但它忽略了序参量的空间涨落，因而显著高估 $T_N$。动力学团簇近似（DCA）在团簇尺度内恢复这些涨落，随着团簇增大，$T_N$ 向精确值下降（[Kent, Jarrell, Maier and Pruschke (2005)](https://doi.org/10.1103/PhysRevB.72.060411)，[Fuchs *et al.* (2011)](https://doi.org/10.1103/PhysRevB.83.235113)）。本教程使用反铁磁模式下的 `dca` 和 CT-AUX 求解器 `ctaux`（[DCA-01](../dca01)），在 $U=0.67\,W$ 下计算 18 格点团簇的交错磁化强度随温度的变化。整个温度扫描在笔记本电脑上使用 12 个 MPI 进程，不到半小时即可完成。

{{< callout type="info" >}}
`dca` 已包含在 ALPS 3.1.0 中。`ctaux` 目前只包含在开发版中。本教程需要以 MPI（`ALPS_ENABLE_MPI`）编译的 `ctaux`：每次 DCA 迭代都在多个 MPI 进程上运行求解器。`dca --help` 和 `ctaux --help` 列出所有参数。
{{< /callout >}}

### 模型

我们研究简单立方晶格上具有最近邻跃迁 $t$ 的 Hubbard 模型（[Hubbard (1963)](https://doi.org/10.1098/rspa.1963.0204)），

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

色散关系为 $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y + \cos k_z)$，带宽 $W=12t$。相互作用写成粒子-空穴对称形式，因此 $\mu=0$ 对应半满。我们取 $U=0.67\,W=8.04\,t$，温度以 $W$ 为单位。

序参量是交错磁化强度

$$
m_s = \frac{1}{2N_c}\left|\sum_{i=1}^{N_c} \epsilon_i \langle \hat n_{i\uparrow}-\hat n_{i\downarrow}\rangle\right|,
$$

其中 $\epsilon_i=\pm1$ 分别对应两个子格；其最大值 $m_s=1/2$ 对应完全极化的奈尔态。

**反铁磁相中的 DCA。** DCA（[Hettler *et al.* (1998)](https://doi.org/10.1103/PhysRevB.58.R7475)，[Maier *et al.* (2005)](https://doi.org/10.1103/RevModPhys.77.1027)）用团簇自能近似晶格自能，后者在团簇动量 $\mathbf K$ 周围的 $N_c$ 个布里渊区区块内各为常数（[DCA-01](../dca01)）。奈尔态使原胞加倍：它把每个动量 $\mathbf k$ 与 $\mathbf k+\mathbf Q$ 耦合，其中 $\mathbf Q=(\pi,\pi,\pi)$。设置 `dca.AFM_SELFCONSISTENCY = true` 时，`dca` 保留约化（磁）布里渊区中的团簇动量，并对每个动量、每个自旋分别以 $(\mathbf K, \mathbf K+\mathbf Q)$ 上的 $2\times2$ 矩阵问题求解粗粒化。这要求团簇是二分的，即其动量中包含 $\mathbf Q$。初始浴中的交错场 `dca.H_INIT` 打破自旋对称性；它在第一次迭代后关闭，因此经过 DCA 迭代后仍然存在的磁化都是自发的。

### 参数

| 参数 | 含义 | 取值 |
| :-------- | :------ | :---- |
| `t` | 最近邻跃迁，能量单位 | $1$ |
| `U` | 在位相互作用，$0.67\,W$ | $8.04$ |
| `MU` | 化学势（$0$ 为半满） | $0$ |
| `BETA` | 逆温度 $\beta t = 1/(12\,T/W)$，由 `run.sh` 设定 | $2.083$ 至 $4.167$（$T/W=0.040$ 至 $0.020$） |
| `N`, `NMATSUBARA` | 虚时点数和 Matsubara 频率数 | $200$ |
| `dca.LATTICE`, `dca.SITES` | DCA 团簇及其格点数 $N_c$ | `Kent3D-18B`, $18$ |
| `dca.LATTICE_LIBRARY` | 随 ALPS 安装的团簇定义文件 | `share/alps/dca/cluster3d.xml` |
| `dca.L` | 粗粒化中每个区块每个方向的晶格动量数 | $8$ |
| `dca.AFM_SELFCONSISTENCY` | 在加倍（反铁磁）原胞中做 DCA | `true` |
| `dca.H_INIT` | 初始浴中的交错场，第一次迭代后关闭 | $0.12$ |
| `dca.G0_OMEGA_INPUT`, `dca.G0_OMEGA_OUTPUT` | 每次 `dca` 调用开始时读入、结束时写出的浴；两者为同一文件，使每次调用接续上一次 | `G0.h5` |
| `sc.MAX_IT` | 每次 `dca` 调用的 DCA 迭代数；`run.sh` 每次迭代调用一次 `dca` | $1$ |
| `solver.SOLVER` | 运行杂质求解器的命令 | `mpirun -np 12 ctaux` |
| `solver.INFILE_H5GF`, `solver.OUTFILE_H5GF` | 在 `dca` 与 `ctaux` 之间传递 $\mathcal G_0$ 和 $G$ 的文件 | `alps_solver_in.h5gf`, `alps_solver_out.h5gf` |
| `ctaux.SWEEPS` | 每个 MPI 进程每次迭代的测量扫描数 | $2000$（总计 $24000$） |
| `ctaux.THERMALIZATION` | 每个进程每次迭代的热化扫描数 | $500$ |
| `MAX_TIME` | 每次迭代求解器运行时间的上限（秒） | $3600$ |
| `SEED` | 随机数种子；`run.sh` 每次迭代使用新种子 | $1,2,\ldots$ |

`run.sh` 在 $T/W = 0.020, 0.025, 0.030, 0.033, 0.035, 0.037, 0.040$ 七个温度下各运行 40 次 DCA 迭代。

### 参数文件

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/parm_afm3d" data-filename="parm_afm3d" target="_blank" rel="noopener">`parm_afm3d`</a>，$U=0.67\,W$ 下 18 格点团簇的一次 DCA 迭代。`BETA` 和 `SEED` 在命令行给出：

```
t = 1
U = 8.04
MU = 0
N = 200
NMATSUBARA = 200
dca.LATTICE = Kent3D-18B
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster3d.xml
dca.SITES = 18
dca.L = 8
dca.AFM_SELFCONSISTENCY = true
dca.H_INIT = 0.12
dca.G0_OMEGA_INPUT = G0.h5
dca.G0_OMEGA_OUTPUT = G0.h5
sc.MAX_IT = 1
solver.SOLVER = mpirun -np 12 ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 2000
ctaux.THERMALIZATION = 500
MAX_TIME = 3600
SEED = 1
```

`run.sh` 在命令行把团簇库的路径传给 `dca`。若要手动运行参数文件，请把 `/path-to-alps-installation` 替换为 ALPS 的安装前缀。

### 晶格与团簇

晶格是无限大的简单立方晶格，键上为跃迁 $t$，每个格点上为 $U$。它是二分的：每条键连接子格 A 的一个格点与子格 B 的一个格点，在奈尔态中两个子格的磁化方向相反。晶格的一个立方体：

```
          B-------t-------A            A, B : sites of the two sublattices of the Neel state,
         /|              /|                   each with on-site interaction U
        t |             t |            - | / : nearest-neighbor bond, hopping t
       /  t            /  t
      A-------t-------B   |            the 18-site DCA cluster is spanned by the
      |   |           |   |            superlattice vectors (1,1,2), (2,2,-2), (2,-1,-1);
      |   A-------t---|---B            it tiles the lattice, and the rest of the lattice
      t  /            t  /             acts as its bath through the self-consistency
      | t             | t
      |/              |/
      B-------t-------A
```

DCA 团簇 `Kent3D-18B` 由超晶格矢量 $\mathbf a_1=(1,1,2)$、$\mathbf a_2=(2,2,-2)$ 和 $\mathbf a_3=(2,-1,-1)$ 张成，包含 $|\mathbf a_1\cdot(\mathbf a_2\times\mathbf a_3)|=18$ 个格点。其 $18$ 个团簇动量包含 $\mathbf Q=(\pi,\pi,\pi)$，因此团簇是二分的，可以容纳奈尔态；在加倍原胞中它们组成 $9$ 对 $(\mathbf K,\mathbf K+\mathbf Q)$。每个格点的六个最近邻都是团簇中互不相同的格点，因此团簇包含立方晶格完整的第一近邻壳层。这类团簇按照 Betts 等人在自旋模型有限尺寸研究中提出的近邻壳层完整性和立方对称性标准选取，[Kent *et al.* (2005)](https://doi.org/10.1103/PhysRevB.72.060411) 将其用于三维 Hubbard 模型。在我们关心的温度下，18 格点是笔记本电脑上每次迭代只需数秒即可求解的最大团簇。

团簇定义在随 ALPS 安装的团簇库 `share/alps/dca/cluster3d.xml` 中（采用 [ALPS 晶格库](../../../documentation/intro/latticehowtos)的格式）。`dca` 由实空间基矢计算倒格子基矢及团簇动量；`RECIPROCALBASIS` 元素仅供参考：

```xml
  <LATTICE name="Kent3D-18B superlattice" dimension="3">
    <BASIS>
      <VECTOR>1 1 2</VECTOR>
      <VECTOR>2 2 -2</VECTOR>
      <VECTOR>2 -1 -1</VECTOR>
    </BASIS>
    <RECIPROCALBASIS>
      <VECTOR>-8*pi/-18 -4*pi/-18 -12*pi/-18</VECTOR>
      <VECTOR>-2*pi/-18 -10*pi/-18 6*pi/-18</VECTOR>
      <VECTOR>-12*pi/-18 12*pi/-18 0*pi/-18</VECTOR>
    </RECIPROCALBASIS>
  </LATTICE>

  <LATTICEGRAPH name = "Kent3D-18B">
    <FINITELATTICE>
      <LATTICE ref="Kent3D-18B superlattice"/>
      <PARAMETER name="L" default="30"/>
      <EXTENT dimension="1" size="L"/>
      <EXTENT dimension="2" size="L"/>
      <EXTENT dimension="3" size="L"/>
      <BOUNDARY type="periodic"/>
    </FINITELATTICE>
    <UNITCELL ref="simple3d"/>
  </LATTICEGRAPH>
```

同一文件还包含其他三维团簇，从 `Betts3D-8A` 到 68 格点的 `Kent3D-68B`。

### 方法选择

18 格点团簇远超杂化展开的能力，其局域希尔伯特空间将有 $4^{18}\approx7\times10^{10}$ 个态。CT-AUX 改为对相互作用展开采样，其矩阵大小等于展开阶数，半满时 $\langle n\rangle\approx\beta U N_c(1/2-\langle n_\uparrow n_\downarrow\rangle)$（[DCA-01](../dca01)）。这里测得的阶数从 $T=0.040\,W$ 的 $128$ 增长到 $T=0.020\,W$ 的 $258$，在 12 个 MPI 进程上每次迭代约需 $2$ 至 $7$ 秒。由于团簇是二分的且为半满，CT-AUX 没有符号问题。

计算量在于迭代次数，而不是单次求解器运行。远低于 $T_N$ 时，磁化强度约五次迭代即可收敛。在 $T_N$ 附近，DCA 循环出现临界慢化：把一次迭代的磁化映射到下一次迭代的自洽映射在不动点处斜率接近 1，而每次迭代的蒙特卡罗噪声会被反馈到下一次迭代中。因此 `run.sh` 在每个温度运行 40 次迭代，结果取最后 20 次迭代的平均。这些迭代并不独立，因为每次迭代都从上一次迭代的浴出发，所以它们的标准误差会偏小；`analyze.py` 改为由四个数据块（每块五次相继迭代）的平均值来求误差。在 $T_N$ 附近，关联持续的迭代次数超过一个数据块，因此即使这个误差也很可能偏小。

### 运行模拟

参数文件和脚本位于 ALPS 安装目录的 `tutorials/dca-02-afm3d`（`share/alps/tutorials/dca-02-afm3d`）中，也可下载：<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/parm_afm3d" data-filename="parm_afm3d" target="_blank" rel="noopener">`parm_afm3d`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a> 和 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>。`dca` 在每次迭代中通过 `mpirun` 启动 `ctaux`，因此 `dca`、`ctaux` 和 `mpirun` 都必须在 `PATH` 中。请在空的工作目录中运行教程：

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dca02 && cd dca02
sh /path-to-alps-installation/share/alps/tutorials/dca-02-afm3d/run.sh
```

在核数较少的机器上，用 `NP` 设置 MPI 进程数，例如 `NP=4 sh .../run.sh`。`run.sh` 把总扫描数固定为 $24000$ 并分配给各进程，因此结果与 `NP` 无关，只有运行时间会变化。`NITER` 和 `TLIST` 改变迭代次数和温度：

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
#
# DCA-02: antiferromagnetic transition of the half-filled 3D Hubbard model,
# U = 0.67 W (W = 12t), on the 18-site DCA cluster Kent3D-18B.
#
# Usage: sh /path/to/dca-02-afm3d/run.sh, from an empty working directory.
#
# For each temperature T (in units of W), runs NITER DCA iterations, one dca
# call per iteration with a new seed, and keeps the solver output of each
# iteration as sim_<it>.h5; then runs analyze.py. dca, ctaux and mpirun must
# be on the PATH. Environment variables:
#   NP     MPI ranks of the solver (default 12)
#   NITER  DCA iterations per temperature (default 40)
#   TLIST  temperatures in units of W (default 0.020 0.025 0.030 0.033 0.035 0.037 0.040)
# ctaux.SWEEPS is per rank; run.sh keeps 24000 sweeps in total, whatever NP.
set -e

here=$(cd "$(dirname "$0")" && pwd)
NP=${NP:-12}
NITER=${NITER:-40}
TLIST=${TLIST:-"0.020 0.025 0.030 0.033 0.035 0.037 0.040"}

for program in dca ctaux mpirun; do
  command -v "$program" >/dev/null 2>&1 || { echo "run.sh: $program is not on the PATH" >&2; exit 1; }
done
library=${DCA_CLUSTER_LIBRARY:-$(dirname "$(command -v dca)")/../share/alps/dca/cluster3d.xml}
[ -f "$library" ] || { echo "run.sh: no cluster library at $library; set DCA_CLUSTER_LIBRARY" >&2; exit 1; }

# One thread per MPI rank: multithreaded BLAS would oversubscribe the cores.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
sweeps=$((24000 / NP))

for T in $TLIST; do
  beta=$(python3 -c "print(f'{1/(12*$T):.6f}')")
  mkdir -p T$T
  sed -e "s/-np 12/-np $NP/" -e "s/^ctaux.SWEEPS = .*/ctaux.SWEEPS = $sweeps/" \
      "$here/parm_afm3d" > T$T/parm
  start=$(date +%s)
  it=0
  while [ $it -lt "$NITER" ]; do
    (cd T$T && dca parm --dca.LATTICE_LIBRARY="$library" --BETA=$beta \
        --SEED=$((it + 1)) > dca.log 2>&1 \
        && cp sim.h5 sim_$it.h5) \
        || { echo "run.sh: dca failed at T = $T W, iteration $it; see $PWD/T$T/dca.log" >&2; exit 1; }
    it=$((it + 1))
  done
  echo "T = $T W (beta t = $beta): $NITER iterations in $(( $(date +%s) - start )) s"
done

python3 "$here/analyze.py"
```

每个温度在自己的目录 `T<T>` 中运行，因为 `dca` 从当前目录的 `G0.h5` 读取上一次迭代的浴。`dca.log` 保存最后一次迭代的输出，`sim_<it>.h5` 保存第 `it` 次迭代的求解器结果。

### 输出数据与图

`ctaux` 把测量结果保存在 `sim.h5` 的 `/simulation/results` 下；除 `Sign` 和 `order` 外，`Sz` 保存每个团簇格点的 $\langle n_{i\uparrow}-n_{i\downarrow}\rangle$（累积时乘以了符号）。在加倍原胞中团簇格点在两个子格之间交替，因此 $\epsilon_i=(-1)^i$。`run.sh` 最后运行的 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a> 计算每次迭代、每个温度的 $m_s$，打印收敛历史和平均值，并生成下图：

```python
# SPDX-License-Identifier: MIT
"""DCA-02: analysis of the 18-site AFM DCA runs of the 3D Hubbard model.

Reads the output of run.sh in the current directory. For each temperature
it computes the staggered magnetization m_s of every DCA iteration from the
spin densities S_z = n_up - n_dn that ctaux measures on the cluster sites,
prints the convergence history and m_s(T), averaged over up to half of the
iterations, the last ones, and writes the two panels to afm3d.png.
"""
import glob
import numpy as np
import h5py

NBLOCKS = 4  # blocks of iterations for the error of m_s(T)
NMIN = 16    # fewest iterations for an average: blocks of two


def staggered(path):
    """m_s = |sum_i (-1)^i S_z,i| / (2 N_c) and expansion order of one ctaux run."""
    with h5py.File(path, 'r') as f:
        r = f['simulation/results']
        sign = r['Sign/mean/value'][()]
        sz = r['Sz/mean/value'][()] / sign
        err = r['Sz/mean/error'][()] / sign
        order = r['order/mean/value'][()]
    eps = (-1.0) ** np.arange(len(sz))   # the two sublattices alternate in the AFM double cell
    m = abs(eps @ sz) / (2 * len(sz))
    e = np.sqrt((err**2).sum()) / (2 * len(sz))
    return m, e, order


def average(m):
    """Mean of m_s over the last iterations, its error, and their number.

    The iterations are the second half of the run, cut to equal blocks.

    Each iteration starts from the bath of the previous one, so consecutive
    values are correlated. The error is therefore that of the means of NBLOCKS
    blocks of consecutive iterations. It is still too small on average if the
    correlations are longer than a block, as happens near T_N.
    """
    length = len(m) // 2 // NBLOCKS
    blocks = m[-NBLOCKS * length:].reshape(NBLOCKS, length).mean(axis=1)
    return blocks.mean(), blocks.std(ddof=1) / np.sqrt(NBLOCKS), blocks.size * length


runs = {}
for d in sorted(glob.glob('T0.*'), key=lambda d: float(d[1:])):
    files = sorted(glob.glob(d + '/sim_*.h5'), key=lambda p: int(p.split('_')[-1][:-3]))
    if files:
        runs[float(d[1:])] = np.array([staggered(p) for p in files])

print('Staggered magnetization per DCA iteration, U = 0.67 W, Kent3D-18B')
print('  it ' + ''.join(f'  T={T:.3f}W' for T in runs))
for it in range(max(len(h) for h in runs.values())):
    print(f'  {it:2d} ' + ''.join(f'   {h[it, 0]:8.4f}' if it < len(h) else ' ' * 11 for h in runs.values()))

print(f'\nm_s, mean of the last iterations; error from {NBLOCKS} blocks, probably too small'
      '\nnear T_N, where the iterations are correlated for longer than a block')
print('  T/W     beta t   m_s                 last   order')
Ts, ms, es = [], [], []
for T, h in runs.items():
    if len(h) < NMIN:
        print(f'  {T:.3f}   {1/(12*T):6.3f}   no average: {len(h)} iterations, {NMIN} needed')
        continue
    m, e, n = average(h[:, 0])
    Ts.append(T); ms.append(m); es.append(e)
    print(f'  {T:.3f}   {1/(12*T):6.3f}   {m:.4f} +/- {e:.4f}   {n:4d}  {h[-1, 2]:6.1f}')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
a = ax[0]
colors = plt.cm.viridis(np.linspace(0, 0.9, len(runs)))
for (T, h), c in zip(runs.items(), colors):
    a.errorbar(np.arange(len(h)), h[:, 0], h[:, 1], color=c, marker='o', ms=4, lw=1.5, label=f'T = {T:.3f} W')
a.set_xlabel('DCA iteration'); a.set_ylabel(r'$m_s$'); a.set_ylim(bottom=0)
a.set_title('convergence from the seed field', fontsize=10)
a.legend(frameon=False, fontsize=8, ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.17))
a = ax[1]
a.errorbar(Ts, ms, es, color='#257de0', marker='o', ms=6, lw=2, label='Kent3D-18B, this tutorial')
a.set_xlabel('T / W'); a.set_ylabel(r'$m_s$'); a.set_xlim(0.015, 0.045); a.set_ylim(0, 0.5)
a.set_title(r'3D Hubbard model, $U = 0.67\,W$, half filling', fontsize=10)
a.legend(frameon=False, fontsize=9)
for a in ax:
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig('afm3d.png', dpi=150)
```

对上述运行，其输出为：

```
T = 0.020 W (beta t = 4.166667): 40 iterations in 295 s
T = 0.025 W (beta t = 3.333333): 40 iterations in 218 s
T = 0.030 W (beta t = 2.777778): 40 iterations in 165 s
T = 0.033 W (beta t = 2.525253): 40 iterations in 143 s
T = 0.035 W (beta t = 2.380952): 40 iterations in 123 s
T = 0.037 W (beta t = 2.252252): 40 iterations in 111 s
T = 0.040 W (beta t = 2.083333): 40 iterations in 95 s
Staggered magnetization per DCA iteration, U = 0.67 W, Kent3D-18B
  it   T=0.020W  T=0.025W  T=0.030W  T=0.033W  T=0.035W  T=0.037W  T=0.040W
   0      0.1103     0.1045     0.0772     0.0701     0.0805     0.0739     0.0728
   1      0.2168     0.1744     0.0816     0.0881     0.0820     0.0623     0.0511
   2      0.3086     0.2395     0.1031     0.0823     0.0662     0.0734     0.0573
   3      0.3520     0.2950     0.1151     0.0923     0.0720     0.0611     0.0479
   4      0.3796     0.3342     0.1555     0.1183     0.0645     0.0702     0.0435
   5      0.3708     0.3475     0.1882     0.1109     0.0735     0.0607     0.0421
   6      0.3719     0.3530     0.1958     0.1343     0.0760     0.0667     0.0457
   7      0.3746     0.3571     0.2436     0.1395     0.0626     0.0652     0.0312
   8      0.3801     0.3562     0.2649     0.1354     0.0571     0.0486     0.0364
   9      0.3743     0.3608     0.2738     0.1429     0.0432     0.0505     0.0143
  10      0.3824     0.3436     0.2770     0.1705     0.0335     0.0567     0.0068
  11      0.3787     0.3473     0.2789     0.1697     0.0329     0.0407     0.0050
  12      0.3854     0.3506     0.2978     0.1748     0.0239     0.0330     0.0032
  13      0.3795     0.3517     0.2951     0.1778     0.0308     0.0389     0.0075
  14      0.3791     0.3576     0.2916     0.2009     0.0477     0.0409     0.0006
  15      0.3856     0.3537     0.2912     0.2016     0.0464     0.0358     0.0064
  16      0.3864     0.3609     0.3049     0.2193     0.0359     0.0249     0.0169
  17      0.3701     0.3528     0.3021     0.2241     0.0473     0.0296     0.0351
  18      0.3708     0.3671     0.3056     0.2189     0.0473     0.0167     0.0512
  19      0.3784     0.3510     0.3074     0.2302     0.0438     0.0222     0.0455
  20      0.3819     0.3499     0.3034     0.2308     0.0420     0.0014     0.0430
  21      0.3769     0.3593     0.3045     0.2354     0.0316     0.0130     0.0334
  22      0.3809     0.3579     0.3119     0.2397     0.0464     0.0073     0.0380
  23      0.3776     0.3542     0.2952     0.2395     0.0542     0.0050     0.0290
  24      0.3806     0.3542     0.2980     0.2278     0.0533     0.0103     0.0074
  25      0.3831     0.3654     0.3016     0.2293     0.0474     0.0262     0.0042
  26      0.3827     0.3636     0.2981     0.2297     0.0607     0.0226     0.0038
  27      0.3888     0.3585     0.3023     0.2384     0.0646     0.0174     0.0248
  28      0.3742     0.3595     0.2851     0.2125     0.0799     0.0076     0.0234
  29      0.3779     0.3655     0.2972     0.2341     0.0718     0.0050     0.0007
  30      0.3804     0.3640     0.2913     0.2327     0.0820     0.0111     0.0088
  31      0.3761     0.3577     0.2993     0.2350     0.1126     0.0281     0.0003
  32      0.3813     0.3594     0.2880     0.2382     0.1106     0.0301     0.0074
  33      0.3786     0.3591     0.2947     0.2472     0.1147     0.0324     0.0000
  34      0.3812     0.3599     0.2966     0.2318     0.1434     0.0255     0.0158
  35      0.3753     0.3475     0.2908     0.2259     0.1394     0.0089     0.0240
  36      0.3740     0.3557     0.3017     0.2147     0.1266     0.0233     0.0236
  37      0.3772     0.3629     0.2970     0.2130     0.1180     0.0130     0.0142
  38      0.3770     0.3567     0.2936     0.2085     0.1271     0.0076     0.0333
  39      0.3719     0.3592     0.3063     0.2115     0.1115     0.0108     0.0240

m_s, mean of the last iterations; error from 4 blocks, probably too small
near T_N, where the iterations are correlated for longer than a block
  T/W     beta t   m_s                 last   order
  0.020    4.167   0.3789 +/- 0.0013     20   258.0
  0.025    3.333   0.3585 +/- 0.0017     20   205.9
  0.030    2.778   0.2978 +/- 0.0018     20   171.3
  0.033    2.525   0.2288 +/- 0.0050     20   156.3
  0.035    2.381   0.0869 +/- 0.0189     20   146.4
  0.037    2.252   0.0153 +/- 0.0038     20   139.2
  0.040    2.083   0.0180 +/- 0.0055     20   127.8
```

![18 格点 DCA 团簇的交错磁化强度：七个温度下随 DCA 迭代的收敛，以及收敛后的 m_s 随 T/W 的变化](/figs/dca02_afm3d.png)

左图显示交错磁化强度如何从种子场发展而来；种子场在第一次迭代给出 $m_s\approx0.07$–$0.11$：

- **深入有序相**（$T=0.020$ 和 $0.025\,W$）时，$m_s$ 在五次迭代内收敛到 $0.379$ 和 $0.358$。磁化强度远低于经典值 $1/2$：量子涨落以及中等耦合模型中的电荷涨落（双占据 $\langle n_\uparrow n_\downarrow\rangle\approx0.075$）削弱了局域磁矩。
- **更接近 $T_N$**（$T=0.030$ 和 $0.033\,W$）时，循环需要 $15$ 至 $20$ 次迭代，之后 $m_s$ 分别在 $0.298$ 和 $0.229$ 附近以约 $\pm0.01$ 涨落。
- **在 $T=0.035\,W$**，磁化强度先衰减到 $0.03$–$0.05$ 并维持 $25$ 次迭代，然后增长到 $0.11$–$0.14$。这是 DCA 循环的临界慢化：刚低于 $T_N$ 时，非零不动点的吸引很弱。$0.087\pm0.019$ 这一数值是对这一增长过程的平均：它尚未收敛，其误差棒低估了不确定性。
- **高于 $T_N$**（$T=0.037$ 和 $0.040\,W$）时，磁化强度衰减后在 $0$ 与 $0.05$ 之间涨落。由于 $m_s$ 的定义中含有绝对值，顺磁体的噪声给出一个小的正平均值，这里为 $0.015$–$0.02$；这并不是序。

因此，$U=0.67\,W$ 下 18 格点团簇的奈尔温度位于 $0.035$ 与 $0.037\,W$ 之间，即 $T_N/t\approx0.43$。低于 $T_N$ 时磁化强度陡峭上升，符合连续相变的预期，并在低温下趋于饱和（右图）。所有温度下平均符号均为 $1$。

由于这是蒙特卡罗模拟，其他种子和机器给出的结果会在 DCA 循环的涨落范围内有所不同；在 $T_N$ 附近这些涨落很大。

### 总结与展望

$U=0.67\,W$ 的半满三维 Hubbard 模型在 18 格点 DCA 团簇上于 $T_N\approx0.036\,W$ 以下形成反铁磁序，其交错磁化强度在 $T=0.020\,W$ 时达到 $0.38$。在 $T_N$ 附近，DCA 自洽本身出现临界慢化，因此限制转变温度精度的是迭代次数，而不是单次求解器运行的代价。

1. 用 `NITER=100` 重新运行最接近 $T_N$ 的点。$T=0.035\,W$ 处的磁化强度需要多长时间才能稳定，其迭代间的涨落有多大？用 `dca.H_INIT = 1` 启动同一温度并比较：循环能否从上方到达同一不动点？
2. 设置 `dca.AFM_SELFCONSISTENCY = false` 并运行 $T=0.030\,W$。反铁磁序去了哪里？双占据和展开阶数如何变化？
3. 在 $T=0.025\,W$ 下用 `MU = 0.5` 使模型偏离半满。掺杂多快破坏反铁磁序？是否出现符号问题？
4. 用八格点团簇 `Betts3D-8A` 重复扫描，其运行时间只是 18 格点的一小部分。尺寸相同但形状不同的团簇给出不同的 $T_N$；八格点的值与 18 格点的相比如何？
5. 更大的团簇使 $T_N$ 更接近精确值。[Iskakov and Gull (2022)](https://doi.org/10.1103/PhysRevB.105.045109) 给出了 68 格点团簇 `Kent3D-68B` 在 $U=6t$ 下的交错磁化强度平方（图 3）。用 `dca.LATTICE = Kent3D-68B`、`dca.SITES = 68`、`U = 6` 并借助计算集群，重现该曲线上的几个点：$M^2 = (2m_s)^2$，以及 $T_N/t\approx0.34$。
