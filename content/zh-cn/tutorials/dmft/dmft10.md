---
title: DMFT-10 对偶费米子
math: true
toc: true
---

## 用 OpenDF 计算 DMFT 之外的空间关联

正方格子上半满的 Hubbard 模型在低温下有很强的反铁磁涨落，波矢为 $\mathbf Q = (\pi,\pi)$。这些涨落散射电子，散射强度依赖于动量：在费米面上，反节点 $(\pi,0)$ 处的自能变得比节点 $(\pi/2,\pi/2)$ 处更大。单格点 DMFT 无法给出这一点，因为它的自能对所有动量都相同。

在本教程中，我们用对偶费米子方法（[Rubtsov *et al.* (2008)](https://doi.org/10.1103/PhysRevB.77.033101)，[Hafermann *et al.* (2009)](https://doi.org/10.1103/PhysRevLett.102.206401)）把这些涨落加入 DMFT 解。结果是自能 $\Sigma(\mathbf k, i\omega_0)$ 和静态自旋磁化率 $\chi(\mathbf q)$。全部计算在一个核上约需四分钟。

{{< callout type="info" >}}
ALPS 3.1.0 不包含这些程序。请[从源码构建 `master` 分支](../../../start/source)，并加上 CMake 选项 `-DALPS_ENABLE_NFFT=ON` 以及 FFTW 和 NFFT 库（在 Ubuntu 上为 `libfftw3-dev` 和 `libnfft3-dev`）。教程文件用 `cmake --install <build directory> --component tutorials` 安装。分析结果需要 Python 以及 `numpy`、`h5py` 和 `matplotlib`。
{{< /callout >}}

### 模型

我们研究正方格子上的 Hubbard 模型，

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

其色散关系为 $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y)$，参数为 $U/t=2$、$T/t=1/3$。相互作用写成这种形式时，$\mu=0$ 即为半满。[Schäfer *et al.* (2021)](https://doi.org/10.1103/PhysRevX.11.011058) 在这一 $U$ 值下比较了许多方法，其中包括对偶费米子。

DMFT 用处于热库中的一个相互作用格点代替整个格子，热库由杂化函数 $\Delta(i\omega_n)$ 描述。对偶费米子方法从这个解出发，把它忽略的部分，即差 $\varepsilon_{\mathbf k} - \Delta(i\omega_n)$，作为微扰处理。这一展开中的相互作用是**顶角**（vertex）：DMFT 杂质上两个电子之间的有效相互作用，由杂质的两粒子格林函数算出。我们使用梯形近似：它包含两个粒子的反复散射，自旋和电荷涨落正是这样形成的；更复杂的过程则被忽略。

### `opendf_run` 做什么

`opendf_run` 是 ALPS 附带的脚本。它根据一个参数文件替您运行 ALPS 的各个程序，分为三步：

1. 程序 `dca` 用求解器 `ctaux` 收敛 DMFT（目录 `dmft/`）。
2. 用同样的程序再做一次较长的迭代，测量两粒子格林函数（`vertex/`）。
3. 然后，`opendf_run` 对这一结果运行 ALPS 的 `opendf` 程序（`df/`）。

脚本本身不包含任何物理计算。它把文件和参数从一个程序传给下一个程序，并保存在这三个目录中。

### 参数文件

文件 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/params.ini" data-filename="params.ini" target="_blank" rel="noopener">`params.ini`</a> 描述整个计算：

```ini
lattice = square
U = 2
t = 1
BETA = 3
MU = 0                   # half filling
kpts = 32

MAX_IT = 6               # DMFT iterations
MAX_TIME = 18            # seconds per DMFT iteration
vertex_factor = 8        # the four-point run is 8 times as long: 144 seconds
NOMEGA4 = 10             # fermionic frequencies of the vertex
NOMEGA4_BOSE = 4         # bosonic frequencies of the vertex
SEED = 21

# MPI processes: passed to mpirun -n for ctaux, and for the DF loop of opendf; needs ALPS built with MPI
processes = 1
```

`NOMEGA4` 和 `NOMEGA4_BOSE` 决定第 2 步在多少个频率上测量：这里是 20 个费米子频率（$n=-10\ldots9$）和 9 个玻色子频率（$m=-4\ldots4$）。在这一步中，每次蒙特卡洛扫描的代价随 `NOMEGA4` 迅速增长：为了缩短计算时间，我们取 10，而不是默认值 64。

`MAX_TIME` 固定的是时间而不是扫描数，因此您得到的数值会与下面的略有不同。用 `SWEEPS` 代替 `MAX_TIME` 时，结果可以重现（[详细说明](../../../documentation/methods/dmft/opendf#时间与扫描数)）。

### 运行模拟

在空目录中开始：

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dmft10 && cd dmft10
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/* .
opendf_run params.ini
```

在最后一行末尾加上 `--processes=4`，程序就在四个核上运行。

第 1 步收敛 DMFT：

```text
square lattice, U = 2, t = 1, BETA = 3, MU = 0

DMFT: 6 iterations of 18 s, in dmft/
  iteration   Im Sigma(iw0)   change of the bath        sweeps
          1        -0.10065                             236800
          2        -0.10466              0.01924        237384
          3        -0.10627              0.00084        233192
          4        -0.10499              0.00063        236796
          5        -0.10503              0.00040        231208
          6        -0.10407              0.00025        239192
  Settled: in each of the last two iterations the bath (1/G0 at the ten lowest frequencies)
  changed by less than 0.02 t, and Sigma(iw0) by less than 5 % or 0.005 t.
```

`change of the bath` 一列必须不断减小，直到只剩下统计噪声。这里需要两到三次迭代，温度更低或 $U$ 更大时则需要更多。`Settled` 也可能偶然出现，所以一定要同时查看上面的表。第 2 步测量两粒子格林函数，第 3 步运行 `opendf`：

```text
Four-point measurement: one iteration of 144 s (8 x MAX_TIME) from the last bath, in vertex/
  done in 144 s, 1452376 sweeps

OpenDF: runs the ALPS code opendf, in df/
  done in 1 s

  Dual fermion iterations: converged after 14, residual 5.57588e-08
  Ladder: converges, largest leading eigenvalue 0.364616
  Bosonic frequencies in the self-energy: 5 of the 5 non-negative ones of the vertex
  Self-energy at the lowest Matsubara frequency, mu = 0:
    k = (0.500 pi, 0.500 pi): Re 0, Im -0.107879
    k = (1.000 pi, 0.000 pi): Re 0, Im -0.121824
  Largest static susceptibility, with the lattice bubble:
    spin_susc_full 0.432304 at q = (1.000 pi, 1.000 pi)
    charge_susc_full 0.197075 at q = (1.000 pi, 1.000 pi)
    (the susceptibility of n_up - n_dn is 4 times that of spin)
```

请确认对偶费米子迭代已收敛，且没有警告。`Ladder: converges` 表示反复散射的各项贡献之和是有限的。这一点必须满足，否则数值没有意义。该行中的本征值表明体系离磁有序有多近：它必须小于 1。结果在 `df/df.h5` 中。

如果中断了运行，再次运行同一条命令即可继续。在集群上，请使用作业脚本 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/job.sh" data-filename="job.sh" target="_blank" rel="noopener">`job.sh`</a>（[详细说明](../../../documentation/methods/dmft/opendf#在集群上运行)）。

### 输出数据与绘图

脚本 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a> 检查结果的状态，打印几个动量处的数值，并写出图 `opendf.png`：

```bash
python3 analyze.py
```

```text
Status of opendf, df/df.h5
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.365  dmft_mismatch = 3.49e-05

Self-energy at the lowest Matsubara frequency, and static spin susceptibility
                                      df/df.h5
  k or q         Re Sigma  Im Sigma   chi_spin
  (0,0)            -0.0333   -0.0913     0.5448
  (pi,0)            0.0000   -0.1218     0.5085
  (pi,pi)           0.0333   -0.0913     1.7292
  (pi/2,pi/2)       0.0000   -0.1079     0.6982
  DMFT              0.0000   -0.1044           
```

`chi_spin` 是 $n_\uparrow - n_\downarrow$ 的极化率，为所保存的 $S_z$ 极化率的四倍。

![沿路径 (0,0)、(pi,0)、(pi,pi)、(0,0)，最低松原频率处自能的实部和虚部，以及静态自旋磁化率](/figs/dmft10_dual_fermions.png)

点线为 DMFT 的结果，曲线为对偶费米子的结果。

- **自能**。DMFT 对所有动量给出同一个值。用对偶费米子方法得到的 $\lvert\mathrm{Im}\,\Sigma\rvert$ 在反节点 $(\pi,0)$ 处比在节点 $(\pi/2,\pi/2)$ 处大 13%。在远离费米面的地方，它比 DMFT 的值小。实部与 $\varepsilon_{\mathbf k}$ 同号，因此使能带变宽。
- **自旋磁化率**。$\mathbf Q=(\pi,\pi)$ 处的尖锐极大值反映了反铁磁涨落。

### 小结与展望

对偶费米子方法从 DMFT 解得到依赖于动量的自能。要继续练习，请为每次计算使用一个新目录，并用 `python3 analyze.py A/df/df.h5 B/df/df.h5` 比较结果。

1. 用 `--BETA=4` 把温度降到 $T/t=0.25$。`Ladder` 一行中的本征值，以及 $(\pi,0)$ 与 $(\pi/2,\pi/2)$ 之间的差别如何变化？
2. 用另外三个 `--SEED` 值重复计算。$\Sigma(\pi,0)$ 和 $\chi(\pi,\pi)$ 的统计误差有多大？`opendf` 并不计算这些误差。
3. 把 `--NOMEGA4` 分别设为 6、8 和 10，画出 $\chi(\pi,\pi)$ 对 $1/$`NOMEGA4` 的关系。它还有多大变化？外推到 $1/$`NOMEGA4`$\,=0$ 会得到什么？
4. 只保留静态涨落：重命名 `df`，然后运行 `opendf_run params.ini --stage=df --nbosonic=1`。$\Sigma$ 的实部和虚部，哪一个变化更大？
5. 用 `--lattice=square_nnn --tprime=-0.25` 加入次近邻跃迁。现在 $\lvert\mathrm{Im}\,\Sigma\rvert$ 在哪里最大？此时 `MU = 0` 不再是半满。

[参考页面](../../../documentation/methods/dmft/opendf)介绍参数、输出和限制。
