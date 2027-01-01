---
title: 对偶费米子（OpenDF）
linkTitle: OpenDF
description: "opendf 程序：用梯形对偶费米子近似计算 Hubbard 模型依赖于动量的自能和极化率。"
math: true
weight: 30
---

`opendf` 在 Hubbard 模型的单格点 DMFT 解中加入动量依赖。DMFT 给出的自能 $\Sigma(i\omega_n)$ 对所有动量都相同。`opendf` 以这个解和 DMFT 杂质的两粒子顶角为出发点，计算 $\Sigma(\mathbf k, i\omega_n)$、$G(\mathbf k, i\omega_n)$，以及静态和动态的自旋与电荷极化率（susceptibility）$\chi(\mathbf q, i\Omega_m)$，动量网格例如为 $32\times32$。

所用方法是梯形对偶费米子近似（ladder dual fermion approximation）。格点与 DMFT 杂质之间的差别用新的（“对偶”）费米子表示，它们通过杂质的完整顶角相互作用。这些费米子的梯形图描述粒子-空穴对的反复散射，自旋和电荷涨落正是这样形成并反过来影响电子的。

**适用情形**

- 您需要 DMFT 之外的空间关联，且其范围超出 [DCA](../dca) 团簇所能容纳的大小；
- 您需要随动量平滑变化的函数，而 DCA 在每个小块中只给出一个值；
- 自旋或电荷涨落明显，但 DMFT 仍是合理的出发点。

**不适用情形**

- 体系有序：`opendf` 只处理顺磁相；
- 涨落过强，使梯形级数发散。此时 `opendf` 会停止（见[状态与退出码](#状态与退出码)）；
- 您需要可控的误差：对偶费米子是一种近似，只有与其他方法比较（例如逐渐增大团簇的 DCA），才能知道它在您的参数下有多准确。

{{< callout type="info" >}}
ALPS 3.1.0 不包含 `opendf`。[从源码](../../../../start/source)构建 ALPS 应用程序时，若 CMake 找到 Eigen 和 FFTW，就会一并构建它；它不属于 `pyalps` 包。提供顶角的求解器 `ctaux` 需要 CMake 选项 `ALPS_ENABLE_NFFT=ON` 和 NFFT 库。并行运行需要 `ALPS_ENABLE_MPI=ON`。
{{< /callout >}}

## 最快得到结果的途径

从零开始得到 $\Sigma(\mathbf k, i\omega_n)$ 需要三步：

1. **收敛 DMFT**：用单格点的 [`dca`](../dca) 和求解器 `ctaux`，不测量计算量很大的两粒子格林函数 $G_4$。保存一份收敛后的库。
2. **测量 $G_4$**：在单独的目录中，从这个库出发再做一次迭代（`dca.G0_OMEGA_INPUT`、`sc.MAX_IT = 1`）。参数文件中的以下几行打开该测量：

   ```ini
   ctaux.FOURPOINT_MEAS_TYPE = MEAS_SPIN_CHANNEL_VERTEX
   ctaux.FOURPOINT_CHANNELS = PH
   ctaux.NOMEGA4 = 10
   ctaux.NOMEGA4_BOSE = 4
   ```

3. 对这次迭代的结果**运行 `opendf`**：

   ```ShellSession
   opendf --lattice=square --kpts=32 --nbosonic=5 --input=vertex/sim.h5 --output=df.h5
   ```

程序最后打印一份摘要：迭代和梯形级数是否收敛、两个动量处的自能，以及最大的静态极化率。全部结果保存在 `df.h5` 的 `/df` 组中。教程 [DMFT-10](../../../../tutorials/dmft/dmft10) 给出完整的文件和命令，只需运行几分钟。

若想不做蒙特卡罗计算就试用程序，可以用孤立 Hubbard 原子的精确解作为输入：

```ShellSession
opendf_atomic --U=4 --beta=1 --nbosonic=3 --output=atomic.h5
opendf --lattice=square --nbosonic=3 --input=atomic.h5 --inp_section=atomic --output=df_atomic.h5
```

此时出现关于 DMFT 格点格林函数的警告是正常的：孤立原子不是该格子的 DMFT 解。对于其他格子，请把维数和跃迁告诉 `opendf_atomic`：`cubic1d` 用 `--dim=1`，`--t` 与 `opendf` 中相同。默认值 `--dim=2` 对应 `square`。如果两者不一致，极化率甚至可能为负。

## 输入

### 来自 `dca` 和 `ctaux`

`opendf` 直接读取单格点 `dca` 计算的文件，无需任何转换。需要两个文件，第三个可选：

| 选项 | 文件 | 由谁写出 |
| :----- | :--- | :--------- |
| `input` | `sim.h5` | `ctaux`，在测量 $G_4$ 的那次迭代中 |
| `ctaux_greens` | 同一次迭代的 `Greens_<n>.h5`。只有当它不是 `sim.h5` 所在目录中的最后一个时才需要给出 | `dca` |
| `ctaux_one_particle`（可选） | 不含 $G_4$ 的更长计算的 `Greens_<n>.h5` | `dca` |

`sim.h5` 在每次迭代中都会被覆盖，因此它属于最后一次迭代。各文件提供：

| 物理量 | 来自一次计算 | 使用 `ctaux_one_particle` 时 |
| :------- | :-------- | :------------------------ |
| 杂质的 $G$ 和 $\Sigma$ | `input` | `ctaux_one_particle` |
| 库 $G_0$，以及由它得到的 $\Delta$ 和 $\mu$ | `ctaux_greens` | `ctaux_one_particle` |
| $G_4$，以及把它转换为顶角所用的 $G$ | `input` | `input` |

#### 一次还是两次计算

测量 $G_4$ 会使 `ctaux` 每个样本的耗时增加到 1.7 至 5.5 倍，因此收敛 DMFT 时不要测量它。

**首选：一次计算。** 从收敛的库出发，做一次测量 $G_4$ 的迭代，所有量都取自这次迭代。这样 $G$ 和 $G_4$ 的误差来自相同的样本，在极化率中大部分相互抵消。

**第二种选择：两次计算。** 通过 `ctaux_one_particle`，从另一次不测量 $G_4$ 的计算中取 $G$、$G_0$ 和 $\Sigma$。对于杂质的 $G$ 和 $\Sigma$，以及最低频率以上的对偶费米子自能，这种做法同样好或更好。两次计算必须从同一个库出发，或从相差很小的库出发（`ctaux_bath_tolerance`），并使用不同的随机数种子。

两种做法收敛到相同的值。在半满、$T/t = 1/3$ 时，总时间相同的情况下，实测的两次计算的误差与一次计算的误差之比为：

| | $U/t=2$，`NOMEGA4 = 10` | $U/t=6$，`NOMEGA4 = 32` |
| :-- | :-- | :-- |
| $(\pi,\pi)$ 处的自旋极化率，顶角部分 | 2.4 倍 | 5 到 6 倍 |
| `opendf` 的 $\mathrm{Im}\,\Sigma(\mathbf k, i\omega_0)$ | 1/1.4，几乎不显著 | 1.2 到 1.8 倍 |

#### 用更少的时间得到更小的误差

- 对从同一个库出发的**多次 $G_4$ 计算取平均**。以列表形式给出这些文件，并为每次计算使用不同的 `SEED`：

  ```ShellSession
  opendf --lattice=square --kpts=32 --nbosonic=5 --input=a/sim.h5,b/sim.h5 --output=df.h5
  ```

- **只测量粒子-空穴道**（`ctaux.FOURPOINT_CHANNELS = PH`），`opendf` 只需要它。
- 用 `ctaux.FOURPOINT_BINNING = false` **关闭 $G_4$ 的分箱分析**。在 7 个核上以 `NOMEGA4 = 64` 所做的测试中，相同时间内的样本数增加到 2.2 倍。$G_4$ 的值不依赖于这一设置，而 `opendf` 只读取这些值，所以对 `opendf` 来说是安全的。但如果您要使用 $G_4$ 本身的误差棒，就不安全：它们忽略样本之间的关联，可能偏小而没有任何警告。请先与一次带分箱分析的短计算比较。

### 哪些参数必须一致

| `dca` 参数文件中 | `opendf` 中 |
| :-------------------------- | :---------- |
| `dca.SITES = 1`，例如 `dca.LATTICE = Betts2D-1A` | –（拒绝更大的团簇） |
| `t` | 从文件读取 |
| `tprime = 0` | `lattice=square` |
| `tprime` 不为 0 | `lattice=square_nnn`；`tp` 从文件读取 |
| 一维或三维的单格点团簇 | `lattice=cubic1d` 或 `cubic3d`（`ctaux` 只在一维和二维中测量 $G_4$） |
| `ctaux.NOMEGA4` | 费米子频率：$n = -$`NOMEGA4` $\ldots$ `NOMEGA4`$-1$ |
| `ctaux.NOMEGA4_BOSE` | `nbosonic` 最大为 `NOMEGA4_BOSE`$+1$ |
| `NMATSUBARA` 至少为 `NOMEGA4` + `NOMEGA4_BOSE` | – |
| `BETA`、`U`、`MU` | 从文件读取；不要给出 `mu` |

`kpts` 也取 `dca.L` 的值。请选择偶数，使 $(\pi,\pi)$ 位于网格上；若需要 $(\pi/2,\pi/2)$，则选 4 的倍数。网格过粗会表现为较大的 `dmft_mismatch`。在低温下，请检查更细的网格是否给出相同的结果。

`opendf` 会检查各文件与格子是否相互匹配，若不匹配则停止。它无法判断 DMFT 是否收敛，也无法判断计算是否足够长。

### 来自其他求解器

`opendf` 也可以读取 HDF5 文件中的一个组（`inp_section`，默认 `dmft`）：

| 数据集 | 内容 |
| :------ | :------ |
| `gw0`、`gw1` | 自旋向上和向下的杂质格林函数 $g(i\omega)$；两者必须相等 |
| `delta0`、`delta1` | 杂化函数 $\Delta(i\omega)$ |
| `F00`、`F01` | 去掉外腿的完整杂质顶角 $F(\Omega, \nu, \nu')$，分别对应 $\uparrow\uparrow\uparrow\uparrow$ 和 $\uparrow\uparrow\downarrow\downarrow$ |

每个量保存为 `<name>/data` 和 `<name>/grids/<i>/values`。前者的最后一维大小为 2，存放实部和虚部，并带有属性 `__complex__`；后者是松原频率。费米子频率必须对称，$n=-N\ldots N-1$。在最低阶 $F_{\uparrow\downarrow} = -U$，各外腿携带 $(\nu, \nu+\Omega, \nu'+\Omega, \nu')$。可以用 `opendf_atomic` 写出的文件作为对照的例子。该文件不包含化学势：**若化学势不为 0，请给出 `--mu`**，否则保存的自能会相差一个常数。

## 选项

选项写作 `--name=value`（不能写作 `--name value`），或在参数文件中写作 `name = value`（`opendf params.ini`）。`opendf --help` 列出全部选项。给出不存在的选项会报错。

| **名称** | **默认值** | **说明** |
| :------- | :---------- | :-------------- |
| lattice | 必需 | `square`（= `cubic2d`）、`square_nnn`（$t'$ 在两条对角线上）、`triangular`（$t'$ 在一条对角线上）、`cubic1d`、`cubic3d`、`cubic4d`。 |
| t | `ctaux` 计算的值，或 1 | 最近邻跃迁。 |
| tp | `ctaux` 计算的值，否则必需 | `square_nnn` 和 `triangular` 的跃迁 $t'$。`tp` 等于 `t` 时为各向同性三角格子。 |
| mu | `ctaux` 计算的值，或 0 | DMFT 计算的化学势。只有[来自其他求解器](#来自其他求解器)的输入才需要给出。 |
| kpts | 16 | 每个方向上的动量数。 |
| nbosonic | 1 | 自能中玻色子频率的数目：$\lvert m\rvert <$ `nbosonic`。**请设为 `NOMEGA4_BOSE` + 1。** 默认值只保留 $\Omega = 0$；若顶角含有更多频率，`opendf` 会给出警告。 |
| input, inp_section | `output.h5`, `dmft` | 见[输入](#输入)。 |
| input_format | 自动识别 | `ctaux` 或 `opendf`。 |
| ctaux_greens, ctaux_one_particle | `sim.h5` 旁边的最后一个文件，无 | 见[输入](#输入)。 |
| ctaux_bath_tolerance | 0.01 | 使用 `ctaux_one_particle` 时，两次计算的库之间允许的最大差别。 |
| output | `output.h5` | 输出文件。其中的 `/df` 组会被替换。 |
| df_sc_cutoff | 1e-7 | 对偶格林函数的残差低于此值时，迭代停止。 |
| df_sc_iter | 1000 | 最大迭代次数。设为 0 时得到 DMFT 的结果：DMFT 自能，以及用 DMFT 顶角计算的极化率。这样的计算会被报告为未收敛。 |
| df_sc_mix | 1 | 相邻迭代之间的混合。若不收敛，请使用 0.5 或更小的值。 |
| resume | false | 从输出文件的 `/df` 继续计算。 |
| save_susc | true | 保存极化率。 |
| allow_bs_divergence | false | 即使梯形级数发散也保存结果。 |

## 输出

输出文件的 `/df` 组包含：

| **路径** | **内容** |
| :------- | :---------- |
| `status/` | 计算是否成功？见下文。 |
| `sigma_lat`、`glat` | 格点的 $\Sigma(\mathbf k, i\omega_n)$ 和 $G(\mathbf k, i\omega_n)$ |
| `sigma_w0` | $\Sigma(\mathbf k, i\omega_0)$ |
| `sigma_dmft` | DMFT 杂质的自能 |
| `sigma_local`、`gloc` | $\Sigma$ 和 $G$ 对动量的平均 |
| `spin_susc_full_W<Ω>_k`、`charge_susc_full_W<Ω>_k` | 作为 $\mathbf q$ 的函数的**极化率**；静态的是 `spin_susc_full_W0.000000_k` 和 `charge_susc_full_W0.000000_k` |
| `spin_susc_W<Ω>_k`、`charge_susc_W<Ω>_k` | 仅含其顶角部分；以 `_r` 结尾的是距离的函数 |
| `spin_eigenvalue_W<Ω>_k`、`charge_eigenvalue_W<Ω>_k` | 每个 $\mathbf q$ 处梯形级数的最大本征值；等于 1 时出现不稳定性 |
| `delta_update` | 供下一步 DMFT 使用的杂化函数 |
| `gd`、`gd0`、`sigma_d` | 对偶格林函数和对偶自能 |
| `parameters/`、`input_sources/` | 全部选项，以及读取过的文件 |

每个函数都有 `data`（最后一维为实部和虚部）和 `grids/<i>/values`（第 `i` 维的频率或动量）。动量从 0 到 $2\pi$。下面的代码读取 $\mathbf k=(\pi,0)$ 处最低正频率的 $\Sigma$：

```python
import h5py

with h5py.File("df.h5", "r") as f:
    d = f["df/sigma_lat/data"][()]      # (frequency, kx, ky, 2)
sigma = d[..., 0] + 1j * d[..., 1]
n0 = sigma.shape[0] // 2                # the first positive frequency
pi = sigma.shape[1] // 2                # the index of k = pi
print(sigma[n0, pi, 0])
```

### 状态与退出码

| 退出码 | 含义 |
| :-------- | :------ |
| 0 | 结果已保存。**迭代未收敛时也是如此**：见 `converged`。 |
| 1 | 选项或输入文件有误，消息会指出是哪一个。没有进行计算。 |
| 2 | 梯形级数发散，或无法检查。只保存了 `/df/status`。 |

使用结果之前，请检查 `/df/status` 中的以下条目：

| 条目 | 正常值 | 含义 |
| :---- | :--------- | :------ |
| `converged` | 1 | 对偶费米子迭代达到了 `df_sc_cutoff`。 |
| `ladder_valid` | 1 | 对自能中的所有频率，梯形级数都收敛。 |
| `susc_valid` | 1 | 对顶角的所有玻色子频率同样成立，极化率会用到这些频率。 |
| `max_eigenvalue` | 小于 1 | 梯形级数的最大本征值。接近 1 时，体系临近不稳定性，所有误差都会被放大。 |
| `dmft_mismatch` | 小于 1e-3 | 输入与该格子上收敛的 DMFT 解相差多少。统计噪声也会有贡献。 |
| `nbosonic` | 与所设相同 | 实际使用的玻色子频率数。 |

## 极化率的归一化

记 $m = n_\uparrow - n_\downarrow = 2S_z$，$n = n_\uparrow + n_\downarrow$。在零频率处：

| 保存的量 | 含义 | 换算 |
| :----- | :- | :----- |
| `spin_susc_full` | $\int_0^\beta d\tau\, \langle S_z(\tau) S_z\rangle = \frac14 \int_0^\beta d\tau\, \langle m(\tau) m\rangle$ | 乘以 4 得到 $m = n_\uparrow - n_\downarrow$ 的极化率 |
| `charge_susc_full` | $\frac12 \int_0^\beta d\tau\, \langle \delta n(\tau)\, \delta n\rangle$ | 乘以 2 得到 $n = n_\uparrow + n_\downarrow$ 的极化率 |

它们是两部分之和：

- **气泡项**：自旋道为 $-\frac{T}{2N}\sum_{\mathbf k, n} G(\mathbf k, i\omega_n)\, G(\mathbf k + \mathbf q, i\omega_n + i\Omega)$，对所有松原频率求和，不需要外推。
- **顶角部分**：只对顶角的频率求和，误差大致按 $1/$`NOMEGA4` 减小。在 $U/t=2$、$T/t=1/3$、半满和 $\mathbf q = (\pi,\pi)$ 处，`NOMEGA4 = 10` 给出的自旋极化率偏小 6%，电荷极化率偏大 6%。若需要精确的值，请使用几个不同的 `NOMEGA4` 并外推。

不带 `full` 的 `spin_susc` 和 `charge_susc` 仅为顶角部分，单位相同，可能为负。

## 已知限制

- 只适用于单带、顺磁相和局域相互作用 $U$。
- 频率求和对被舍去的频率没有修正。请用更大的 `NOMEGA4` 和 `NOMEGA4_BOSE` 重复计算。
- 不传递蒙特卡罗输入的统计误差。请用其他随机数种子重复 $G_4$ 计算，以了解其影响。
- 结果只在一个参数点上与最多 50 个格点的 DCA 以及原来的 OpenDF 程序比较过：正方格子，$U/t=2$、$T/t=1/3$、半满。在 $(\pi,\pi)$ 处，$\Sigma$ 与最大团簇的结果相差约 3% 以内。其他填充、温度和 $t'$ 尚未比较过。
- 极化率也只在同一点上与行列式量子蒙特卡罗的精确结果比较过。对偶费米子的值已对 `NOMEGA4` 外推：

  | 静态极化率 | 精确值 | 对偶费米子 |
  | :-- | :-- | :-- |
  | 自旋（$m$），$\mathbf q=(\pi,\pi)$ | 1.846(3) | 1.832 到 1.842 |
  | 自旋（$m$），$\mathbf q=(0,0)$ | 0.5796(9) | 0.578 到 0.579 |
  | 电荷（$n$），$\mathbf q=(\pi,\pi)$ | 0.3697(3) | 0.3720 到 0.3725 |
  | 电荷（$n$），$\mathbf q=(0,0)$ | 0.2548(2) | 0.2566 到 0.2569 |

## 在集群上运行

计算分为三个阶段，所需资源差别很大，因此请为每个阶段单独提交作业：

| 阶段 | 程序 | 资源 | 读取 | 传给后续阶段 |
| :---- | :------ | :-------- | :---- | :-------- |
| 1. 收敛 DMFT | `dca` 和 `ctaux`，不测量 $G_4$ | MPI | – | 库 `bath.h5` |
| 2. 测量 $G_4$ | 每个作业一次 `dca` 迭代，测量 $G_4$ | MPI，多个独立作业 | `bath.h5` | `four_point_<i>/sim.h5` 和 `four_point_<i>/Greens_0.h5` |
| 3. 对偶费米子 | `opendf` | 一个核，或 MPI | 阶段 2 的文件 | `df.h5` |
| 可选：单粒子计算 | 一次 `dca` 迭代，不测量 $G_4$ | MPI | `bath.h5` | `one_particle/Greens_0.h5`，用于 `ctaux_one_particle` |

Slurm 作业脚本位于 ALPS 的 `tutorials/dmft-10-opendf/cluster` 中，[DMFT-10](../../../../tutorials/dmft/dmft10#在集群上运行) 中列出了其内容。

### 并行运行

- **`ctaux`** 可在许多 MPI 进程上运行。每个进程是一次独立的模拟，因此误差按进程数平方根的倒数减小。只有热化需要在每个进程上重复。
- **`dca`** 本身在一个核上运行。只启动一次，不要用 `mpirun` 或 `srun`；它用 `solver.SOLVER` 中的命令启动求解器，例如 `srun ctaux` 或 `mpirun -np 16 ctaux`。
- **`opendf`** 可在一个核上运行，也可使用 MPI，结果完全相同：`mpirun -n 8 opendf params.ini`。ALPS 必须以 `ALPS_ENABLE_MPI=ON` 构建，此时输出中有一行 `Running on 8 MPI processes`。若 ALPS 没有 MPI 支持，`mpirun` 会启动多个互相独立的副本，并都写入同一个文件。

当 `opendf` 的串行运行超过约十秒时，才值得使用 MPI；每个物理核最多一个进程。每个进程都保存全部数据。下表是在 8 个核（AMD Ryzen 7 5800X）上、`nbosonic = 5` 时的运行时间（秒）：

| 动量数，`NOMEGA4` | 串行 | 2 个进程 | 4 | 8 | 每个进程的内存 |
| :-- | --: | --: | --: | --: | --: |
| $32\times32$, 10 | 0.84 | 0.79 | 0.63 | 0.55 | 36 MB |
| $128\times128$, 10 | 11 | 6.2 | 3.6 | 2.4 | 87 MB |
| $64\times64$, 32 | 63 | 32 | 17 | 9.2 | 71 MB |

若有许多组参数，同时运行多个串行计算能更好地利用各个核。

请设置 `OMP_NUM_THREADS=1` 和 `OPENBLAS_NUM_THREADS=1`，否则线性代数库可能在每个进程上启动许多线程。

### 作业中断之后

- **阶段 1** 从最后一次完整的迭代继续，前提是每次迭代都把库写入新的文件。
- **阶段 2：** `ctaux` 只在结束时写出结果，因此被强行终止的计算会全部丢失。请把 `MAX_TIME`（单位为秒）设得明显小于作业的时间限制；与其做一次很长的计算，不如用不同的随机数种子做几次较短的 $G_4$ 计算。
- **阶段 3：** `opendf` 也只在结束时写出结果。若它结束时没有收敛（`converged` 为 0），请用 `--resume=1` 和同一个输出文件再次运行，它会从那里继续。

{{< callout type="warning" >}}
**在阶段 2 的每个作业之前，请检查库文件是否存在。** 如果 `dca` 找不到 `dca.G0_OMEGA_INPUT`，它不会停止，而是打印一条警告，从无相互作用的库开始，并把这个库写入缺失文件的路径，下一个作业就会读到它。
{{< /callout >}}

## 故障排除

`dca` 和 `ctaux` 的消息在您重定向 `dca` 输出的文件中。求解器通常在最后一行**上方**几行处说明出错的原因。

### `dca` 和 `ctaux`

| 消息 | 含义与处理方法 |
| :------ | :--------------------- |
| `cluster library: ... could not be opened.` | `dca.LATTICE_LIBRARY` 不是 `cluster.xml` 的路径。该文件位于安装目录的 `share/alps/dca` 中。 |
| `the graph: Betts2D-1A unit cell volume is not :4` | `dca.SITES` 与 `dca.LATTICE` 不符。用于 `opendf` 时请设为 `Betts2D-1A` 和 1。 |
| `ctaux: not found`，随后 `System error code 32512` | `ctaux` 不在 `PATH` 中，或没有构建。它需要 `-DALPS_ENABLE_NFFT=ON`。 |
| `System error code 256 encountered when executing command` | 求解器停止了。原因在上方几行处，位于 `ctaux: error` 之后。 |
| `Key 'solver.INFILE_H5GF': Attempt to read uninitialized value` | `ctaux` 要求参数文件中有 `solver.INFILE_H5GF` 和 `solver.OUTFILE_H5GF`，例如 `alps_solver_in.h5gf` 和 `alps_solver_out.h5gf`。 |
| `the two-particle measurement needs NMATSUBARA >= NOMEGA4 + NOMEGA4_BOSE` | 增大 `NMATSUBARA`。 |
| `WARNING: Input file could not be found, computing initial solution.` | `dca` 没有找到 `dca.G0_OMEGA_INPUT`，于是从无相互作用的库开始。只有在新计算的第一次迭代中这才是正确的。否则请改正路径，并**删除 `dca` 刚刚写在那里的文件**。 |
| `The G0 in ... was computed for another BETA, NMATSUBARA, cluster or FLAVORS.` | 库文件属于另一个计算。请使用新的目录。`dca` 不会发现 `U` 或 `MU` 的不同。 |
| 没有消息，但某个设置不起作用 | `dca` 和 `ctaux` 会忽略它们不认识的参数。请与 `dca --help` 和 `ctaux --help` 的输出核对拼写。 |
| `Authorization required, but no authorization protocol specified` | 无害。MPI 库在寻找显示器。`export HWLOC_COMPONENTS=-gl` 可以消除它。 |

### `opendf` 的输入

| 消息 | 含义与处理方法 |
| :------ | :--------------------- |
| `Error: No file ...` | `input`、`ctaux_greens` 或 `ctaux_one_particle` 中的路径有误。 |
| `no observable G4_... in sim.h5: was ctaux run with ctaux.FOURPOINT_MEAS_TYPE = ...?` | 该计算没有测量 $G_4$。请把[最快途径](#最快得到结果的途径)中的四行加入其参数文件，重新计算。 |
| `No Greens_<iteration>.h5 of dca next to sim.h5` | 文件被移走了，或 `sc.WRITE_ITERATIONS` 已关闭。请用 `ctaux_greens` 指定它。 |
| `... are not from the same run and iteration: G differs` | `sim.h5` 属于最后一次迭代。请使用同一目录中 `n` 最大的 `Greens_<n>.h5`。如果在同一目录中启动过两次计算，可能留有旧文件：请为每次计算使用新的目录。 |
| `t of the ctaux run and of the requested lattice differ` | 去掉 `--t`，或给出 DMFT 计算的值。 |
| `tprime of the ctaux run and the next-nearest-neighbor hopping ... differ` | DMFT 计算的 `tprime` 不为 0：请使用 `--lattice=square_nnn`。 |
| `tprime of the ctaux run and tp of the requested lattice differ` | 去掉 `--tp`，或给出 DMFT 计算的值。 |
| `the second moment of the dispersion ... differ` | DMFT 计算用的是另一种格子或维数，或者库还不是来自该格子，例如从 `dca.INITIAL_G0 = ISOLATED` 开始的第一次迭代。 |
| `1/G0 of the one-particle and of the two-particle run differ by up to ...` | 两次计算的库不同。请让两者从同一个库文件开始。只有在确认结果不变之后，才可增大 `ctaux_bath_tolerance`。 |
| `mu = ... is not the chemical potential of the ctaux run, ...` | 去掉 `--mu`。 |
| `ctaux_greens needs input_format=ctaux, but the input is read in the opendf layout` | `ctaux_...` 选项只用于 `ctaux` 的 `sim.h5`。请去掉它们，或改正 `input`。 |
| `inp_section is for the opendf layout, but the input is from ctaux` | 去掉 `--inp_section`。 |
| `ctaux_bath_tolerance needs ctaux_one_particle` | 只有一个库。请去掉 `--ctaux_bath_tolerance`。 |
| `sim.h5: no average Sign. Is the run complete?` | `ctaux` 计算被中断，或仍在运行。 |
| `... have the same SEED or the same results: they are not independent` | 要取平均的各次计算需要不同的 `SEED`。 |
| `nbosonic = 9 needs the vertex at the bosonic frequencies m = -8 ... 8, but it is given for m = -4 ... 4` | 最大只能使用 `NOMEGA4_BOSE` + 1。 |
| `lattice=triangular needs the hopping tp` | 加上 `--tp=...`。 |
| `No group /dmft in ...` | 消息会说明缺少什么：请给出 `ctaux` 计算的 `sim.h5`，或用 `inp_section` 给出组名。 |
| `The following arguments are supplied, but never referenced` | 选项拼写有误。 |
| `Write --lattice=square, with = between the name and the value` | 选项必须写成 `--name=value`，不能有空格。 |
| `... must be a finite number`、`... must be at least ...`、`... must not be negative`、`... must be positive` | 改正该选项的值。 |
| `Cannot write output=...` | 消息末尾给出原因：目录不存在、没有权限、输出是一个目录，文件已存在但不是 HDF5 文件，或另一个计算仍在写入该文件。可以使用已有的 HDF5 文件：只有其中的 `/df` 组会被替换。 |
| `section must have a name`（来自 `opendf_atomic`） | 去掉 `--section`，或给出一个名称。 |

### `opendf` 的结果

| 消息 | 含义与处理方法 |
| :------ | :--------------------- |
| `Warning: the local part of the DMFT lattice Green's function differs from the impurity Green's function by up to ...` | 输入不是该格子上收敛的 DMFT 解，或噪声较大。请做更多 DMFT 迭代，检查计算是否从正确的库开始，以及 `kpts` 是否不小于 `dca.L`。若接近界限 0.001，更长的计算可能就足够了。如果输入与 DMFT 解相差很远，极化率甚至可能为负。 |
| `Warning: the vertex has 5 non-negative bosonic frequencies, but by default only W = 0 enters the self-energy.` | 加上 `--nbosonic=5`。 |
| `Warning: the dual fermion iterations did NOT converge` | 结果已保存，但请不要使用。请用 `--resume=1`、更大的 `--df_sc_iter` 或更小的 `--df_sc_mix`（例如 0.5）继续计算。 |
| `The iterations cycle. Reducing the DF mixing to ...` | `opendf` 会自行调整。只有最终的状态才重要。 |
| `Warning: in DF iteration ... the ladder series diverges or was not summed at ...` | 只出现一次。迭代会继续，之后的某次迭代可能回到不稳定点以下。若没有回到，结果最后会被拒绝。在不稳定性附近，这可能需要很多次迭代：请用 `--df_sc_iter` 加以限制。 |
| `Error: the ladder series diverges or was not summed`（退出码 2） | 体系处于或越过了 DMFT 解的不稳定性，通常是反铁磁性。请使用更高的温度或更小的 $U$。首先请确认输入已收敛且噪声不太大。`allow_bs_divergence=1` 会保存数值以供检查，但它们不是解。 |
| `Error: the self-energy is valid, but the susceptibilities ... are not`（退出码 2） | `--save_susc=0` 可以保存自能。 |
| `charge_susc` 为负 | 这只是顶角部分。请使用 `charge_susc_full`。 |

## 作者、许可证与参考文献

OpenDF 由 Andrey E. Antipov 编写，James LeBlanc、Yang Yu 和 GitHub 用户 kpwh23 参与了贡献（[CQMP/opendf](https://github.com/CQMP/opendf)）。Tobias Wolf 用 Eigen 和 FFTW 库重写了它，将它并入 ALPS，加入了对 `dca` 和 `ctaux` 输出的读取，并修正了部分数值计算。对 ALPS 的这一贡献采用 MIT 许可证。其结果与原程序略有不同；[README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md) 列出了各项改动。

发表用 `opendf` 得到的结果时，请引用[论文](../../../pubs/papers/)页面上的 ALPS 发布论文、[实现论文与算法论文](../../../pubs/refs/#opendf)页面上为 `opendf` 列出的论文，以及所用杂质求解器的论文。`opendf --citations` 会打印这些论文，`opendf --bibtex` 以 BibTeX 格式给出。

- A. N. Rubtsov, M. I. Katsnelson and A. I. Lichtenstein, Dual fermion approach to nonlocal correlations in the Hubbard model, [Phys. Rev. B 77, 033101 (2008)](https://doi.org/10.1103/PhysRevB.77.033101).
- H. Hafermann, G. Li, A. N. Rubtsov, M. I. Katsnelson, A. I. Lichtenstein and H. Monien, Efficient perturbation theory for quantum lattice models, [Phys. Rev. Lett. 102, 206401 (2009)](https://doi.org/10.1103/PhysRevLett.102.206401).
- A. E. Antipov, J. P. F. LeBlanc and E. Gull, opendf – an implementation of the dual fermion method for strongly correlated systems, [Physics Procedia 68, 43 (2015)](https://doi.org/10.1016/j.phpro.2015.07.107).
