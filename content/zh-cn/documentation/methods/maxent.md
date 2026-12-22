---
title: 最大熵解析延拓
linkTitle: MaxEnt
description: "maxent 程序：用最大熵方法从虚时或松原频率数据得到实频谱函数。"
math: true
weight: 6
---

量子蒙特卡洛和 DMFT 计算给出的格林函数位于虚时 $G(\tau)$ 或松原频率 $G(i\omega_n)$ 上，而实验测量的是实轴上的谱函数 $A(\omega)$。二者的关系为

$$G(\tau) = -\int d\omega \, \frac{e^{-\tau\omega}}{1 + e^{-\beta\omega}} \, A(\omega), \qquad G(i\omega_n) = \int d\omega \, \frac{A(\omega)}{i\omega_n - \omega}.$$

求这些关系的逆是一个病态问题：核只有少数几个奇异值高于数据的噪声，因此在误差范围内与数据相符的谱有很多。最大熵方法（MaxEnt）从中选出最可能的一个。对给定的 $\alpha$，它最小化

$$Q[A] = \tfrac12 \chi^2[A] - \alpha S[A], \qquad S[A] = \int d\omega \left[ A(\omega) - D(\omega) - A(\omega) \ln \frac{A(\omega)}{D(\omega)} \right]$$

其中 $\chi^2$ 以误差棒为单位衡量与数据的偏差，熵 $S$ 衡量与默认模型 $D(\omega)$（没有数据时所预期的谱）的偏差。$A$ 保持为正，在数据不提供信息的地方趋于 $D$。$\alpha$ 大时 $A$ 接近 $D$；$\alpha$ 小时更紧密地拟合数据，也拟合其噪声。

## `maxent` 程序

`maxent` 采用 Bryan 算法：在核的奇异向量张成的空间中计算，对对数网格上的每个 $\alpha$ 最小化 $Q$，并计算每个 $\alpha$ 的后验概率 $P(\alpha \mid G)$。由此给出三个谱：

| 谱 | $\alpha$ 的选取 |
| :-- | :-- |
| `average` | 以 $P(\alpha \mid G)$ 为权重对 $\alpha$ 求平均（Bryan 方法）。通常使用这一个。 |
| `maximum` | $P(\alpha \mid G)$ 最大处的 $\alpha$（"classic" MaxEnt）。 |
| `chi` | $\chi^2$ 最接近数据点数处的 $\alpha$（"historic" MaxEnt）。 |

它可以处理虚时、松原频率或勒让德系数形式的费米子和玻色子函数，误差可以是独立误差棒，也可以是完整的协方差矩阵。`maxent` 包含在 pip 的 `pyalps` 包中，既是程序，也是 Python 函数 `pyalps.maxent.AnalyticContinuation`。其实现来自 Levy、LeBlanc 和 Gull（CQMP/Maxent），并经过修改以适配 ALPS。

## 示例

下面的脚本从一个已知的谱（位于 $\omega = \pm 2$ 的两个高斯峰）生成测试数据，加入 $10^{-4}$ 的噪声，然后进行解析延拓：

```python
import numpy as np
import pyalps.maxent

# 测试谱：位于 omega = -2 和 2 的两个高斯峰，权重各为 1/2
beta, ndat, sigma = 10.0, 101, 1e-4
omega = np.linspace(-8, 8, 4001)
A = (np.exp(-(omega + 2)**2 / 0.32) + np.exp(-(omega - 2)**2 / 0.32)) / (2 * np.sqrt(0.32 * np.pi))

# 从 0 到 beta 的 NDAT 个均匀点上的 G(tau)，加入高斯噪声
tau = np.linspace(0, beta, ndat)
K = -np.exp(-np.outer(tau, omega)) / (1 + np.exp(-beta * omega))
G = K @ A * (omega[1] - omega[0])
G += sigma * np.random.default_rng(1).standard_normal(ndat)

# 每行：索引、值、误差
np.savetxt("G_tau.dat", np.column_stack([np.arange(ndat), G, np.full(ndat, sigma)]),
           fmt=["%d", "%.12e", "%.12e"])

pyalps.maxent.AnalyticContinuation({
    "BETA": beta,
    "NDAT": ndat,
    "DATA": "G_tau.dat",
    "OMEGA_MAX": 6.0,
    "NFREQ": 400,
    "TEXT_OUTPUT": True,
    "BASENAME": "twopeaks",
})
```

其余部分由默认值完成：虚时数据（`DATASPACE = time`）、费米子核、平坦的默认模型，以及从 `-OMEGA_MAX` 到 `OMEGA_MAX` 的 `NFREQ` 个频率组成的线性网格。`maxent` 打印核的奇异值，并对每个 $\alpha$ 打印 $Q$ 的值和 $A$ 的归一化。结果写入 `twopeaks.out.h5`，设置 `TEXT_OUTPUT` 时也写入文本文件。求平均谱的峰：

```python
import numpy as np

omega, A, default = np.loadtxt("twopeaks.avspec.dat", unpack=True)
for side in (omega < 0, omega > 0):
    i = np.argmax(np.where(side, A, 0))
    print(f"peak at omega = {omega[i]:.2f}, A = {A[i]:.3f}")
print(f"weight: {np.sum(A) * (omega[1] - omega[0]):.4f}")
```

```text
peak at omega = -1.97, A = 0.514
peak at omega = 1.97, A = 0.506
weight: 1.0001
```

精确的峰位于 $\pm 2$，高度为 $0.499$。误差棒越大，得到的峰越宽越低：MaxEnt 不会分辨数据不支持的结构。

### 从命令行运行

`maxent` 程序从 HDF5 文件的 `/parameters` 组读取参数。使用 `h5py`：

```python
import h5py
import numpy as np

parms = {"BETA": 10.0, "NDAT": 101, "DATA": "G_tau.dat",
         "OMEGA_MAX": 6.0, "NFREQ": 400, "TEXT_OUTPUT": 1, "BASENAME": "twopeaks"}
with h5py.File("twopeaks.in.h5", "w") as f:
    for name, value in parms.items():
        # 与 ALPS 一样，整数以 32 位存储
        f["/parameters/" + name] = np.int32(value) if isinstance(value, int) else value
```

```ShellSession
maxent twopeaks.in.h5
```

结果与 Python 函数相同。请设置 `BASENAME`：输出写入 `BASENAME.out.h5`。`maxent --citations` 列出应引用的论文。

## 输入数据

`NDAT` 个数据点以下列三种方式之一读入：

- **文本文件**（`DATA = 文件`）：每点一行，`索引 值 误差`，索引为 0 到 `NDAT - 1` 的整数。各行顺序任意。如有协方差矩阵，放在由 `COVARIANCE_MATRIX` 指定的另一个文件中，每行为 `i j 值`。
- **HDF5 文件**（`DATA = 文件`，`DATA_IN_HDF5 = true`）：值在数据集 `/Data` 中，误差在 `/Error` 中。若给出 `COVARIANCE_MATRIX`（取任意值），则改为从 `/Covariance` 读取协方差矩阵，按行优先顺序存放 `NDAT`×`NDAT` 个值。
- **参数**（无 `DATA`）：`X_0`、`X_1`、... 和 `SIGMA_0`、`SIGMA_1`、...。ALPS 3.1.0 会把 $i \ge 1$ 的 `X_i` 和 `SIGMA_i` 列为 "never referenced"（从未被引用）的参数，但实际上用到了它们。

`DATASPACE`、`KERNEL` 和 `PARTICLE_HOLE_SYMMETRY` 说明数据的类型：

| `DATASPACE` | `KERNEL` | 数据点 `i` |
| :-- | :-- | :-- |
| `time` | `fermionic` | $G(\tau_i)$，其中 $G(\tau) = -\int d\omega\, e^{-\tau\omega} A(\omega) / (1 + e^{-\beta\omega})$，因此 $G(0) + G(\beta) = -1$。 |
| `time` | `bosonic` | $\chi(\tau_i) = \int d\omega\, \frac{\omega}{2} \frac{e^{-\tau\omega} + e^{-(\beta-\tau)\omega}}{1 - e^{-\beta\omega}} A(\omega)$，其中 $A(\omega) = \mathrm{Im}\,\chi(\omega)/(\pi\omega)$。 |
| `time` | `tzero` | 零温下的 $G(\tau_i)$，核为 $-e^{-\tau\omega}$；与 `OMEGA_MIN = 0` 一起使用。 |
| `frequency` | `fermionic` | `PARTICLE_HOLE_SYMMETRY = true` 时为 $\mathrm{Im}\, G(i\omega_i)$，$\omega_i = (2i+1)\pi/\beta$。否则第 $2n$ 和 $2n+1$ 行为 $\mathrm{Re}$ 和 $\mathrm{Im}\, G(i\omega_n)$，`NDAT` 为频率数的两倍。 |
| `frequency` | `bosonic` | 对 $-\chi(i\Omega_n)$ 同上，$\Omega_n = 2n\pi/\beta$，但 `PARTICLE_HOLE_SYMMETRY = true` 时数据为实部；注意符号。频率网格不能包含 $\omega = 0$：请在线性网格上使用偶数的 `NFREQ`。 |
| `frequency` | `anomalous` | 对反常（南部表示中的非对角）格林函数同上，但 `PARTICLE_HOLE_SYMMETRY = true` 时数据为实部。 |
| `legendre` | `fermionic` | 勒让德系数 $G_l = \sqrt{2l+1} \int_0^\beta d\tau\, P_l(2\tau/\beta - 1)\, G(\tau)$，$l = i$。 |

虚时点是均匀的，$\tau_i = i\beta/(N_\text{dat} - 1)$，除非以参数 `TAU_0`、`TAU_1`、... 给出。对玻色子核和反常核，`maxent` 还输出 $\pi\omega A(\omega)$，对玻色子函数而言即 $\mathrm{Im}\,\chi(\omega)$。

数据会除以 `NORM`，谱的积分等于 `NORM`。格林函数的归一化为 1；对于自能，先减去其常数部分 $\Sigma_\infty$，设置 `SELF = true`，并把 `NORM` 设为高频系数，$\Sigma(i\omega_n) - \Sigma_\infty \approx \Sigma_1 / i\omega_n$；此时 `maxent` 还会输出 $\mathrm{Im}\,\Sigma(\omega)$。

## 参数

### 数据

| **名称** | **默认值** | **说明** |
| :------- | :--------- | :------- |
| BETA | | 逆温度。也可以给出 `T`。 |
| NDAT | | 数据点数（至少 4）。 |
| DATA | | 数据文件。没有时从 `X_i` 和 `SIGMA_i` 读取数据。 |
| DATA_IN_HDF5 | false | 数据文件为 HDF5 格式。 |
| COVARIANCE_MATRIX | | 协方差矩阵文件；对 HDF5 数据，给出任意值以读取 `/Covariance`。 |
| CM_EIGENVALUE_CUTOFF | 1e-10 | 舍弃协方差矩阵中本征值小于此值的方向。 |
| DATASPACE | time | `time`、`frequency` 或 `legendre`。 |
| KERNEL | fermionic | `fermionic`、`bosonic`、`anomalous`（仅频率）或 `tzero`（仅虚时）。 |
| PARTICLE_HOLE_SYMMETRY | false | 频率数据只有一部分：`fermionic` 为虚部，`bosonic` 和 `anomalous` 为实部。 |
| NORM | 1 | 谱的归一化。 |
| SELF | false | 数据为自能。 |
| ENFORCE_NORMALIZATION, SIGMA_NORMALIZATION | false | 用归一化条件替换最后一个数据点，误差取给定值。 |

### 实频网格与默认模型

| **名称** | **默认值** | **说明** |
| :------- | :--------- | :------- |
| OMEGA_MAX | 10 | 频率范围的上端。 |
| OMEGA_MIN | -OMEGA_MAX | 频率范围的下端。 |
| NFREQ | 1000 | 实频率的个数。 |
| FREQUENCY_GRID | linear | `linear`、`lorentzian` 或 `half lorentzian`（在 0 附近较密，使用 `CUT`，默认 0.01）、`quadratic`（使用 `SPREAD`，默认 4）或 `log`（使用 `LOG_MIN`，默认 $10^{-4}$）。 |
| DEFAULT_MODEL | flat | 见下表。 |

| `DEFAULT_MODEL` | $D(\omega)$ | 参数 |
| :-- | :-- | :-- |
| `flat` | 常数 | |
| `gaussian` | 以 0 为中心的高斯函数 | `SIGMA` |
| `shifted gaussian` | 以 `SHIFT` 为中心的高斯函数 | `SIGMA`, `SHIFT` |
| `double gaussian` | 位于 $\pm$`SHIFT` 的高斯函数 | `SIGMA`, `SHIFT` |
| `two gaussians` | 权重为 `NORM1` 和 1 − `NORM1` 的高斯函数 | `SIGMA1`, `SIGMA2`, `SHIFT1`, `SHIFT2`, `NORM1` |
| `lorentzian`, `shifted lorentzian`, `double lorentzian` | 与高斯函数的情形相同 | `GAMMA`, `SHIFT` |
| `two lorentzians` | 两个等权重的洛伦兹函数 | `GAMMA1`, `GAMMA2`, `SHIFT1`, `SHIFT2` |
| `linear rise exp decay`, `quadratic rise exp decay` | 在 $\omega \ge 0$ 上为 $\omega e^{-\lambda\omega}$、$\omega^2 e^{-\lambda\omega}$ | `LAMBDA` |
| 文件名 | 列表给出：`omega 值` 的行，线性插值 | |

`maxent` 在频率范围上对默认模型归一化，因此列表给出的模型不必归一化。

### 拟合与输出

| **名称** | **默认值** | **说明** |
| :------- | :--------- | :------- |
| ALPHA_MIN, ALPHA_MAX | 0.01, 20 | $\alpha$ 的范围。 |
| N_ALPHA | 60 | 对数网格上 $\alpha$ 的个数。 |
| MAX_IT | 1000 | 每个 $\alpha$ 的最小化的最大迭代次数。 |
| BASENAME | | 输出名；结果写入 `BASENAME.out.h5`。Python 函数在未给出时使用 `results`。 |
| TEXT_OUTPUT | false | 同时写出文本文件。 |
| BACKCONTINUE | false | 把谱变换回输入空间，以便与数据比较。不能与协方差矩阵同时使用。 |
| GENERATE_ERR, SEED | false, 42 | 用自助法估计谱的误差，写入 `BASENAME.booterr.dat`。 |
| VERBOSE | false | 打印每一步的更多信息。 |

## 输出

`BASENAME.out.h5` 包含

| **路径** | **内容** |
| :------- | :------- |
| `/spectrum/omega` | 实频率。 |
| `/spectrum/average`, `/spectrum/maximum`, `/spectrum/chi` | 三个谱 $A(\omega)$。 |
| `/spectrum/variance` | $A(\omega)$ 对 $\alpha$ 的方差。 |
| `/alpha/values`, `/alpha/probability` | $\alpha$ 网格和 $P(\alpha \mid G)$。 |
| `/spectrum/bosonic/...`, `/spectrum/anomalous/...` | 玻色子核和反常核的 $\pi\omega A(\omega)$。 |

设置 `TEXT_OUTPUT = true` 时，`BASENAME.avspec.dat`、`.maxspec.dat` 和 `.chispec.dat` 包含 $\omega$、$A(\omega)$ 和 $D(\omega)$；`.prob.dat` 和 `.chi2.dat` 包含 $P(\alpha \mid G)$ 和 $\chi^2$ 随 $\alpha$ 的变化；`.spex.dat` 包含每个 $\alpha$ 的谱；`.fits.dat` 并列给出拟合与数据，二者都除以误差棒。设置 `SELF = true` 时，即使没有 `TEXT_OUTPUT`，`maxent` 也会把 $\mathrm{Im}\,\Sigma(\omega) = -\pi A(\omega)$ 写入 `.avspec_self.dat`、`.maxspec_self.dat` 和 `.chispec_self.dat`。

谱是频率区间中心处的密度。`maxent` 总会把区间宽度写入工作目录中的 `deltaOmega.dat`，每行为 `索引 宽度 权重`，权重是默认模型乘以宽度，并归一化使其和为 1；要在非线性网格上对谱积分，把 $A$ 乘以这些宽度再求和。

## 得到可靠的谱

- **误差棒很重要。** $\chi^2$ 以误差棒为单位，误差棒太小会产生虚假的峰，太大则会抹去真实的结构。不同 $\tau$ 的蒙特卡洛数据是相关的；请传入由分箱或刀切法得到的协方差矩阵，而不只是对角误差。
- **检查 $P(\alpha \mid G)$。** 其最大值应位于 `ALPHA_MIN` 到 `ALPHA_MAX` 范围的内部。如果在边界上，请扩大范围。
- **改变默认模型。** 在平坦和高斯默认模型下都不变的结构是数据所支持的；会改变的则不是。
- **覆盖整个谱。** `OMEGA_MAX` 必须远大于带宽；范围外的谱权重会被挤进范围内。

## 参考文献

发表用 `maxent` 得到的结果时，请引用[论文](../../pubs/papers/)页面上的 ALPS 发布论文，以及[实现论文与算法论文](../../pubs/refs/#maxent)页面上为 `maxent` 列出的论文。

- R. K. Bryan, Maximum entropy analysis of oversampled data problems, Eur. Biophys. J. 18, 165 (1990).
- M. Jarrell and J. E. Gubernatis, Bayesian inference and the analytic continuation of imaginary-time quantum Monte Carlo data, Phys. Rep. 269, 133 (1996).
- R. Levy, J. P. F. LeBlanc and E. Gull, Implementation of the maximum entropy method for analytic continuation, Comput. Phys. Commun. 215, 149 (2017).
