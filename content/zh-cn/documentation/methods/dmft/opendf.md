---
title: 对偶费米子（OpenDF）
linkTitle: OpenDF
description: "用 opendf_run 从一个参数文件出发，以对偶费米子方法计算 Hubbard 模型依赖于动量的自能和极化率。"
math: true
weight: 30
---

对偶费米子方法在 Hubbard 模型的单格点 DMFT 解中加入动量依赖。DMFT 给出的自能 $\Sigma(i\omega_n)$ 对所有动量都相同。ALPS 程序 `opendf` 从 DMFT 解出发，计算 $\Sigma(\mathbf k, i\omega_n)$、$G(\mathbf k, i\omega_n)$，以及自旋磁化率和电荷极化率 $\chi(\mathbf q, i\Omega_m)$。

DMFT 忽略的部分由新的（“对偶”）费米子描述。它们通过**顶角**（vertex）相互作用：顶角是 DMFT 杂质上两个电子之间的有效相互作用，由杂质的两粒子格林函数算出。`opendf` 使用梯形近似：它包含两个粒子的反复散射，自旋和电荷涨落正是这样形成的；更复杂的过程则被忽略。

**`opendf_run` 是 ALPS 附带的脚本，它根据一个参数文件替您运行 ALPS 的各个程序**，分为三步：

1. 程序 `dca` 用求解器 `ctaux` 收敛 DMFT（目录 `dmft/`）。
2. 用同样的程序再做一次较长的迭代，测量两粒子格林函数（`vertex/`）。
3. 然后，`opendf_run` 对这一结果运行 ALPS 的 `opendf` 程序（`df/`）。

脚本本身不包含任何物理计算。它把文件和参数从一个程序传给下一个程序，并保存在这三个目录中。

**适合使用对偶费米子的情形**

- 您需要 DMFT 之外的空间关联，且其范围超出 [DCA](../dca) 团簇所能容纳的大小；
- 您需要随动量平滑变化的函数，而 DCA 在每个动量小块中只给出一个值；
- DMFT 是合理的出发点。

**不适合使用的情形**

- 体系有序：这里只处理顺磁相；
- 体系接近有序：涨落很强时该方法失效，`opendf` 会[拒绝](#结果可信吗)这样的结果；
- 您需要[可控的误差](#已知限制与准确性)。

{{< callout type="info" >}}
ALPS 3.1.0 和 `pyalps` 包都不包含这些程序。请[从源码构建 `master` 分支](../../../../start/source)，需要 Eigen、FFTW 和 NFFT 库以及 CMake 选项 `-DALPS_ENABLE_NFFT=ON`。并行运行需要 `-DALPS_ENABLE_MPI=ON`。
{{< /callout >}}

## 运行计算

在空目录中写一个参数文件 `params.ini`。只有前三行是必需的：

```ini
lattice = square
U = 2
BETA = 3

MAX_TIME = 20
processes = 4
```

其余几行使它成为一次初步的试算，在四个核上约需九分钟。用下面的命令启动：

```ShellSession
opendf_run params.ini
```

它会打印：

```text
square lattice, U = 2, t = 1, BETA = 3, MU = 0

DMFT: 10 iterations of 20 s on each of 4 processes, in dmft/
  iteration   Im Sigma(iw0)   change of the bath        sweeps
          1        -0.10109                           ~1019760
          2        -0.10418              0.01863      ~1041488
          3        -0.10201              0.00049      ~1029696
        ...
          9        -0.10293              0.00020      ~1073760
         10        -0.10365              0.00015      ~1017136
  Settled: in each of the last two iterations the bath (1/G0 at the ten lowest frequencies)
  changed by less than 0.02 t, and Sigma(iw0) by less than 5 % or 0.005 t.

Four-point measurement: one iteration of 240 s (12 x MAX_TIME) on each of 4 processes from the last bath, in vertex/
  done in 240 s, ~309744 sweeps

OpenDF: runs the ALPS code opendf, in df/
  done in 102 s

  Dual fermion iterations: converged after 11, residual 6.46973e-08
  Ladder: converges, largest leading eigenvalue 0.362321
  Bosonic frequencies in the self-energy: 9 of the 9 non-negative ones of the vertex
  Self-energy at the lowest Matsubara frequency, mu = 0:
    k = (0.500 pi, 0.500 pi): Re 0, Im -0.105853
    k = (1.000 pi, 0.000 pi): Re 0, Im -0.119621
  Largest static susceptibility, with the lattice bubble:
    spin_susc_full 0.452879 at q = (1.000 pi, 1.000 pi)
    charge_susc_full 0.187865 at q = (1.000 pi, 1.000 pi)
    (the susceptibility of n_up - n_dn is 4 times that of spin)
```

请检查四点：

- **`Settled`**：在最后两次迭代中，热库和 $\Sigma$ 变化很小。在 Mott 转变附近，或迭代时间很短时，这也可能是偶然，所以还要看上面的表：最后几个数值既不应持续漂移，也不应有明显的起伏。
- **`Dual fermion iterations: converged`。**
- **`Ladder: converges`**：反复散射的各项贡献之和是有限的。这一点必须满足，否则数值没有意义。该行中的本征值必须小于 1。
- 没有含 `Warning` 的行。只有一种例外：关于早期迭代中梯形级数的警告[可能是无害的](#结果可信吗)。

结果在 `df/df.h5` 中。教程 [DMFT-10](../../../../tutorials/dmft/dmft10) 完整讲解一个带图的例子。

## 参数

`opendf_run --help` 列出全部参数。通常需要改动的是以下这些：

| **名称** | **默认值** | **说明** |
| :------- | :---------- | :-------------- |
| lattice | 必需 | `square`、`square_nnn`（两条对角线上都有 $t'$）或 `cubic1d`。 |
| U | 必需 | 在位相互作用。 |
| BETA | 必需 | 逆温度。 |
| MU | 0 | 化学势。$t'=0$ 时，0 对应半满。 |
| t, tprime | 1, 无 | 最近邻跃迁 $t$，以及 `square_nnn` 的 $t'$；符号约定与 [`dca`](../dca#dca-程序) 相同。 |
| kpts | 32 | 每个方向上的动量数，见[下文](#频率与动量)。 |
| MAX_IT | 10 | DMFT 迭代次数。 |
| MAX_TIME | 300 | 每次 DMFT 迭代的秒数。 |
| SWEEPS | 无 | 每次 DMFT 迭代中每个 MPI 进程的蒙特卡洛扫描数，见[下文](#时间与扫描数)。 |
| vertex_factor | 12 | 第 2 步（为得到顶角所做的测量）的长度，以一次 DMFT 迭代为单位。 |
| NOMEGA4 | 64 | 顶角的正费米子频率数，见[下文](#频率与动量)。 |
| NOMEGA4_BOSE | 8 | 顶角的正玻色子频率数。 |
| df_sc_mix | 0.5 | 对偶费米子迭代开始时的混合系数：每次迭代中新格林函数所占的比例，大于 0 且不超过 1。 |
| update_df_mixing | true | 若迭代周期性振荡而不收敛，`opendf` 会自行减小这一混合系数。设为 `false` 则保持不变。 |
| SEED | 1 | 随机数种子。 |
| processes | 1 | MPI 进程数：传给 `mpirun -n`，用于 `ctaux` 和 `opendf` 的 DF 循环。需要在构建 ALPS 时启用 MPI。 |

与程序 `dmft`、`dca` 和 `ctaux` 同名的参数含义相同，也可以使用带前缀的写法 `sc.MAX_IT`、`ctaux.SWEEPS`、`ctaux.NOMEGA4`、`ctaux.NOMEGA4_BOSE` 和 `dca.L`（= `kpts`）。单独运行 `opendf` 时，$t'$ 称为 `tp`。

使用默认值时，一次计算需要将近两个小时。用 `nohup opendf_run params.ini &` 启动，则在您退出登录后仍会继续运行。

- 如果 DMFT 表中的数值仍朝一个方向漂移，就需要**更大的 `MAX_IT`**；如果数值上下起伏，则需要**更长的 `MAX_TIME`**。
- 如果对偶费米子的结果随 `SEED` 有明显变化，就需要**更大的 `vertex_factor`**。低温下需要更多频率，每次扫描也就更耗时。若只需重复第 2 步和第 3 步，请先重命名 `vertex` 和 `df` 后再次启动，例如 `opendf_run params.ini --vertex_factor=30`。
- **固定密度**，而不固定 `MU`：设置 `sc.ADJUST_MU = true` 和 `sc.TARGET_DENSITY`（例如 `0.9`）。此时循环需要更多次迭代。最后的摘要会给出所得的 $\mu$。
- 也可以给出 `dca`、`ctaux` 和 `opendf` 的**其他参数**，例如对偶费米子迭代的最大次数 `df_sc_iter`。`opendf_run` 设置 `ctaux.FOURPOINT_BINNING = false`，使第 2 步更快；但这样得到的两粒子格林函数误差棒不可靠。`opendf` 并不使用这些误差棒。如果您需要误差棒，请把该参数设为 `true`。
- **混合**：在 `params.ini` 中或在命令行上设置 `df_sc_mix`。在低温下，对偶费米子迭代在收敛之前可能周期性振荡，或经过梯形级数发散的阶段。这时 `opendf` 会自行减小混合系数。如果仍然很慢，请尝试 `df_sc_mix = 0.2`。在高温下，`df_sc_mix = 1` 更快，结果相同。若只需重复这一步，请先重命名 `df`，再运行 `opendf_run params.ini --stage=df --df_sc_mix=0.2`。

任何参数都可以在命令行上改写，例如 `opendf_run params.ini --U=3`。

### 时间与扫描数

通常设置时间 `MAX_TIME`；进程越多，完成的扫描就越多。如果同时给出 `SWEEPS`，则先达到哪个上限，迭代就在哪里结束。如果只给出 `SWEEPS`，文件中没有 `MAX_TIME`，结果可以重现；有时间上限时，各次运行的结果会在统计误差范围内有所不同。对第 2 步，`vertex_factor` 同时乘在这两个上限上；`vertex_time` 和 `vertex_sweeps` 则直接设定它们。

输出给出所有进程合计完成的扫描数（`~` 表示估计值）。速度取决于 `BETA` 和 `U`。在 $U/t=2$、`BETA = 3` 时，一个核（Ryzen 7 5800X）在第 1 步中每秒约完成 12,700 次扫描。在第 2 步中，`NOMEGA4 = 10`、`NOMEGA4_BOSE = 4` 时每秒为 9,000 到 10,000 次，而使用默认值 64 和 8 时只有约 340 次：**这时每次扫描的耗时约为第 1 步的 35 倍，因此第 2 步需要由 `vertex_factor` 设定的更长时间。**

### 频率与动量

| 网格 | 默认值 | 覆盖范围，`BETA = 3` 时 | `BETA = 10` 时 |
| :--- | :------ | :-------------------- | :------------- |
| `NOMEGA4 = 64` | 128 个费米子频率，$n=-64\ldots63$ | $\lvert\omega_n\rvert \le 133\,t$ | $40\,t$ |
| `NOMEGA4_BOSE = 8` | 17 个玻色子频率，$m=-8\ldots8$ | $\lvert\Omega_m\rvert \le 17\,t$ | $5\,t$ |
| `kpts = 32` | $32\times32$ 个动量，DMFT 与 `opendf` 相同 | | |

- **低温下需要更多频率**，因为固定数目的频率所覆盖的能量范围随温度降低而缩小。`NOMEGA4_BOSE` 主要影响 $\mathrm{Re}\,\Sigma$。
- **代价**：`NOMEGA4` 加倍时，在扫描数相同的情况下，第 2 步的耗时约为原来的 4 倍；在一次测试中，`opendf` 的耗时为原来的 6.5 倍。`NOMEGA4_BOSE` 从 3 增加到 8，第 2 步的耗时几乎加倍。
- 在磁有序附近和低温下，请**增大 `kpts`**：正方格子至少取 $5\,\beta t$，一维链至少取 $8\,\beta t$。低于此值时，`dca` 和 `opendf` 的结果可能不一致，因为两者对 $\mathbf k$ 求和的方式不同；`opendf_run` 会建议一个更大的值。`kpts` 必须是偶数；取 4 的倍数时，$(\pi/2,\pi/2)$ 位于网格上。在 $U/t=2$、$\beta t=14$、半满时，$(\pi/2,\pi/2)$ 处的 $\mathrm{Im}\,\Sigma(i\omega_0)$ 在 `kpts = 32` 时为 $-0.061\,t$，取 80 时为 $-0.052\,t$。网格过粗甚至会使金属性的自能看起来像绝缘体的自能。
- DMFT 的网格 `N` 和 `NMATSUBARA` 由 `BETA`、`U` 和 `t` 自动设定。

## 分阶段运行、重新启动与集群

**每次只运行一个阶段**。`--stage=dmft`、`--stage=vertex` 和 `--stage=df` 分别只运行第 1、2、3 步。结果在同名的目录中。`--dry-run` 显示将要执行的操作。

**中断之后**，再次运行同一条命令即可。已完成的阶段和 DMFT 迭代会保留；被中断的那一个会从头开始，因为求解器只在结束时保存结果。

**每组参数请使用一个新目录**。如果某个目录是用其他参数计算的，`opendf_run` 会停止并指出差别。若只需重复最后几步，请先重命名相应的目录。下面的命令只保留静态涨落，再次运行 `opendf`：

```ShellSession
mv df df_all
opendf_run params.ini --stage=df --nbosonic=1
```

同样，重命名 `vertex` 和 `df` 之后，可以用更大的 `MAX_IT` 继续 DMFT 循环。

### 在集群上运行

构建 ALPS 时必须启用 MPI。只调用一次 `opendf_run`，不要加 `mpirun` 或 `srun`；它会自行启动并行程序：

```ShellSession
opendf_run params.ini --processes="$SLURM_NTASKS" --launcher=srun
```

Slurm 脚本 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/job.sh" data-filename="job.sh" target="_blank" rel="noopener">`job.sh`</a> 可以在一个作业中运行全部步骤，也可以每个阶段提交一个作业。它是用 `srun` 的替代程序测试的，尚未在 Slurm 下运行过。作业的时间限制必须大于 (`MAX_IT` + `vertex_factor`) × `MAX_TIME`。

**`opendf` 如何使用各个进程**。它把玻色子频率与动量 $\mathbf q$ 的各个组合分配给各进程，其中由对称性联系的动量只算一次：在正方格子上，$32\times32$ 网格有 153 个不等价的动量。因此进程数可以多于玻色子频率数，而更大的 `NOMEGA4_BOSE` 会增加可以有效并行的工作量。启动和文件读写不能并行，每个进程的内存中都有全部数据。在 $64\times64$ 个动量、`NOMEGA4 = 32`、`NOMEGA4_BOSE = 4` 时，`opendf` 在一个核上用了 63 s，四个核上 17 s，八个核上 9.2 s（以 `df_sc_mix = 1` 测得；在这一温度下，默认值 0.5 需要更多次迭代）。

## 结果

所有结果都在 `df/df.h5` 的 `/df` 组中。最常用的是：

| **路径** | **内容** |
| :------- | :---------- |
| `status/` | 哪些结果有效，见[下文](#结果可信吗) |
| `sigma_lat`, `glat` | $\Sigma(\mathbf k, i\omega_n)$ 和 $G(\mathbf k, i\omega_n)$ |
| `sigma_dmft` | DMFT 的 $\Sigma(i\omega_n)$ |
| `spin_susc_full_W<Ω>_k`, `charge_susc_full_W<Ω>_k` | 作为 $\mathbf q$ 的函数的极化率；静态极化率的名称中为 `W0.000000` |
| `spin_eigenvalue_W<Ω>_k`, `charge_eigenvalue_W<Ω>_k` | 体系有多接近波矢为 $\mathbf q$ 的有序态；等于 1 时失稳 |

其余各项列在 [README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md#output) 中。不要使用不带 `full` 的 `spin_susc` 和 `charge_susc`：它们只是极化率的一部分，可能为负。

每个函数都有 `data` 和 `grids/<i>/values`：前者的最后一维为实部和虚部，后者是第 `i` 维的频率或动量。动量从 0 到 $2\pi$：

```python
import h5py

with h5py.File("df/df.h5", "r") as f:
    status = {name: value[()] for name, value in f["df/status"].items()}
    sigma = f["df/sigma_lat/data"][()]  # (frequency, kx, ky, re/im)
    chi = f["df/spin_susc_full_W0.000000_k/data"][()]  # (qx, qy, re/im)

assert status["converged"] and status["ladder_valid"] and status["susc_valid"]
w0 = sigma.shape[0] // 2    # the first positive frequency
pi = sigma.shape[1] // 2    # the index of k = pi
print("Im Sigma at (pi, 0):", sigma[w0, pi, 0, 1])
print("spin susceptibility of n_up - n_dn at (pi, pi):", 4 * chi[pi, pi, 0])
```

### 极化率的归一化

- `spin_susc_full` 是 $\int_0^\beta d\tau\, \langle S_z(\tau) S_z\rangle$。**乘以 4** 即得 $m = n_\uparrow - n_\downarrow = 2S_z$ 的极化率。
- `charge_susc_full` 是 $\frac12 \int_0^\beta d\tau\, \langle \delta n(\tau)\, \delta n\rangle$。**乘以 2** 即得 $n = n_\uparrow + n_\downarrow$ 的极化率。

### 结果可信吗？

| `/df/status` 中的条目 | 正常值 | 含义 |
| :---- | :--------- | :------ |
| `converged` | 1 | 对偶费米子迭代已收敛。若未收敛，即使结果已保存并附有警告，也不要使用。 |
| `ladder_valid` | 1 | 梯形级数收敛：自能的级数和有限且有意义。 |
| `susc_valid` | 1 | 同上，但针对极化率。 |
| `max_eigenvalue` | 小于 1 | 达到 1 时，梯形级数不再收敛。接近 1 时，所有误差都会被放大。 |
| `dmft_mismatch` | 小于 1e-3 | 输入与收敛的 DMFT 解相差多少。统计噪声和过小的 [`kpts`](#频率与动量) 都会使它增大。 |

这些条目并不说明结果有多准确，见[下文](#已知限制与准确性)。

**如果梯形级数不收敛**，`opendf_run` 以退出码 2 停止（其他所有错误均为 1），并且只把状态保存在 `df.partial/df.h5` 中。这通常说明 DMFT 解对反铁磁序不稳定：请使用更高的温度或更小的 $U$。运行时间过短也可能是原因。

**关于早期迭代中梯形级数发散的警告**，只要最终结果有效（`ladder_valid` 为 1），就是无害的。`opendf` 在迭代过程中发现发散时，会改用迭代 100 次后截断的梯形级数继续计算，这样通常能使迭代回到梯形级数收敛的解。如果结果仍依赖于截断的级数，就会被拒绝；计算在收敛之前停止时也是如此。若要保存这样的结果，请设置 `allow_bs_divergence = 1`。

出现这种警告后，请用另一个 `df_sc_mix` 重复计算。它应当给出相同的解：`ladder_valid` 既不检查解是否唯一，也不检查解是否满足因果性。如果在某个 $\omega > 0$ 处 $\mathrm{Im}\,G(\mathbf k, i\omega) > 0$，`opendf` 会给出警告。

## 已知限制与准确性

- 只适用于单带、顺磁相和局域相互作用。
- 只包含 `NOMEGA4` 和 `NOMEGA4_BOSE` 给定的频率，对其余频率不作修正。

**对偶费米子结果的准确性没有可靠的估计方法**，`opendf` 也不给出误差棒。请改变参数和 DMFT 输入的质量，每次计算使用各自的目录，并检查结果是否保持不变：

- **频率与动量**：`NOMEGA4`、`NOMEGA4_BOSE`、`kpts`；
- **DMFT 输入**：`MAX_TIME`、`MAX_IT`、`vertex_factor`，以及用于了解统计误差的 `SEED`。

结果稳定并不能说明对偶费米子近似本身有多好。

## 各程序如何协作

三个程序以及它们之间交换的文件：

| 程序 | 任务 | 读取 | 写出 |
| :------ | :--- | :---- | :----- |
| [`dca`](../dca) | DMFT 循环（单格点的 DCA）；每次迭代中启动 `ctaux` | 上一次迭代的 `G0_next.h5` | 供下一次迭代使用的热库 `G0_next.h5`；`Greens_0.h5` 中的 $G$、$\mathcal G_0$ 和 $\Sigma$ |
| `ctaux` | 用蒙特卡洛方法求解杂质问题；在第 2 步中还测量两粒子格林函数 $G_4$ | 来自 `dca` 的 $\mathcal G_0$ | `sim.h5` |
| `opendf` | 由 $G$ 和 $G_4$ 计算顶角，再计算对偶费米子的结果 | `vertex/sim.h5`, `vertex/Greens_0.h5` | `df/df.h5` |

收敛 DMFT 时不测量 $G_4$，因为测量它会使每个蒙特卡洛样本的耗时增加到数倍。

**手动继续计算**。每个目录都保存着参数文件（`dca.ini` 或 `opendf.ini`）、命令（`command.sh`）和日志。把这些文件复制到与原目录并列的新目录中，加以修改，然后在那里运行 `sh command.sh`。下面的例子用另一个随机数种子再次测量 $G_4$，并对两次计算取平均：

```ShellSession
mkdir vertex2
cp vertex/dca.ini vertex/command.sh vertex2/
sed -i 's/^SEED = .*/SEED = 101/' vertex2/dca.ini
(cd vertex2 && sh command.sh)
opendf --lattice=square --kpts=32 --input=vertex/sim.h5,vertex2/sim.h5 --output=df2.h5
```

`opendf_run` 从同一次计算中取 $G$、$\Sigma$ 和 $G_4$，这对极化率最有利。手动运行时，$G$ 和 $\Sigma$ 可以来自另一次计算。`opendf` 还能读取由其他杂质求解器提供的输入数据，此时可用的格子更多：三角格子，以及三维和四维立方格子。见 [README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md)。

## 参考文献

OpenDF 由 Andrey E. Antipov 编写，James LeBlanc、Yang Yu 和 GitHub 用户 kpwh23 参与了贡献（[CQMP/opendf](https://github.com/CQMP/opendf)）。Tobias Wolf 将它并入 ALPS，并修正了部分数值计算，因此其结果与原程序略有不同。

发表用 `opendf_run` 得到的结果时，请引用[论文](../../../pubs/papers/)页面上的 ALPS 发布论文，以及 `vertex/dca.log` 和 `df/opendf.log` 开头列出的论文。

- A. N. Rubtsov, M. I. Katsnelson and A. I. Lichtenstein, Dual fermion approach to nonlocal correlations in the Hubbard model, [Phys. Rev. B 77, 033101 (2008)](https://doi.org/10.1103/PhysRevB.77.033101).
- H. Hafermann, G. Li, A. N. Rubtsov, M. I. Katsnelson, A. I. Lichtenstein and H. Monien, Efficient perturbation theory for quantum lattice models, [Phys. Rev. Lett. 102, 206401 (2009)](https://doi.org/10.1103/PhysRevLett.102.206401).
- A. E. Antipov, J. P. F. LeBlanc and E. Gull, opendf – an implementation of the dual fermion method for strongly correlated systems, [Physics Procedia 68, 43 (2015)](https://doi.org/10.1016/j.phpro.2015.07.107).
