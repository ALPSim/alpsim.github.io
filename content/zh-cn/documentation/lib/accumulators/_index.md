---
title: "累加器与 ALEA v2"
description: "来自 ALPS Core Libraries 的测量库 ALPS::accumulators 和 ALPS::aleav2：蒙特卡洛数据的平均值、分箱误差和自相关时间。"
weight: 7
---

ALPS 有三个用于收集蒙特卡洛测量并计算误差的库，3.1.0 版本和开发版中都包含这三个库。

| 库 | 头文件 | 使用者 |
| :--- | :--- | :--- |
| ALEA，`src/alps/alea` | `<alps/alea.h>` | scheduler 和 parapack 框架上的程序，如 `spinmc`、`loop`、`dirloop_sse` 和 `worm`；见 [Alea](../alea) |
| 累加器，`src/alps/accumulators` | `<alps/accumulators.hpp>` | mcbase 以及构建在它上面的程序：`hybridization`、`interaction`、`ct-hyb-segment`、`ctaux`，以及用 `pyalps` 以 Python 编写的模拟 |
| ALEA v2，`src/alps/aleav2` | `<alps/alea.hpp>` | 目前 ALPS 中尚无使用者 |

累加器和 ALEA v2 是从 [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore) 复制到 ALPS 中的。它们并不取代 ALEA；ALEA 保持不变，仍是默认的库。ALEA v2 与 ALEA 共用头文件前缀和命名空间，但没有同名文件，因此一个程序可以同时使用两者。

## 累加器

程序创建一个 `accumulator_set`，为每个观测量加入一个具名累加器，再把测量值送入其中。由它生成的 `result_set` 给出平均值、误差和自相关时间。误差的计算方式由累加器类型决定：

| 累加器 | 误差 |
| :--- | :--- |
| `MeanAccumulator` | 无，只给平均值 |
| `NoBinningAccumulator` | 假设测量值互不相关 |
| `LogBinningAccumulator` | 用大小为 1, 2, 4, … 的箱做分箱分析；也给出自相关时间 |
| `FullBinningAccumulator` | 与 `LogBinningAccumulator` 相同，并保留各个箱，因此结果的函数（如 ⟨m⁴⟩/⟨m²⟩²）可用刀切法（jackknife）得到误差 |

本例测量一个精确值已知的相关时间序列 x<sub>t</sub> = a x<sub>t−1</sub> + √(1−a²) ξ<sub>t</sub>，其中 ξ 为高斯噪声：⟨x⟩ = 0，⟨x²⟩ = 1，a = 0.8 时自相关时间 τ = a/(1−a) = 4，平均值的误差为 √((1+a)/((1−a)N)) = 3/√N。

```cpp
#include <alps/accumulators.hpp>
#include <cmath>
#include <iostream>
#include <random>

int main() {
    namespace acc = alps::accumulators;
    acc::accumulator_set measurements;
    measurements << acc::FullBinningAccumulator<double>("x")
                 << acc::FullBinningAccumulator<double>("x^2");

    // 相关时间序列：x_t = a x_{t-1} + sqrt(1-a^2) 噪声，<x> = 0，<x^2> = 1
    std::mt19937 rng(42);
    std::normal_distribution<double> noise;
    const double a = 0.8;
    double x = 0.;
    for (int t = 0; t < 1 << 20; ++t) {
        x = a * x + std::sqrt(1 - a * a) * noise(rng);
        measurements["x"] << x;
        measurements["x^2"] << x * x;
    }

    acc::result_set results(measurements);
    std::cout << "<x>   = " << results["x"].mean<double>() << " +/- " << results["x"].error<double>()
              << ", autocorrelation time " << results["x"].autocorrelation<double>() << "\n"
              << "<x^2> = " << results["x^2"].mean<double>() << " +/- " << results["x^2"].error<double>() << "\n";
}
```

```text
<x>   = 0.00242103 +/- 0.00296538, autocorrelation time 4.1177
<x^2> = 0.998406 +/- 0.00294074
```

N = 2²⁰ 时平均值的精确误差为 3/1024 = 0.00293，两个平均值都在一个误差棒以内与精确值相符。

累加器通过 `alps::hdf5::archive` 存入和读出 HDF5；在 MPI 构建中，`collective_merge` 把各进程的累加器合并起来。该库的 README 列出了已知的局限，例如 `LogBinningAccumulator` 在测量少于 256 次时报告无穷大的误差，`FullBinningAccumulator` 不能合并。

## ALEA v2

ALEA v2 提供平均值（`mean_acc`）、方差（`var_acc`）、协方差（`cov_acc`）、自相关时间（`autocorr_acc`）和批量统计（`batch_acc`）的累加器，还有误差传递和对结果的统计检验。对同一个时间序列：

```cpp
#include <alps/alea.hpp>
#include <cmath>
#include <iostream>
#include <random>

int main() {
    // 一个单分量累加器，同时测量自相关时间
    alps::alea::autocorr_acc<double> acc(1);

    // 与上面相同的相关时间序列
    std::mt19937 rng(42);
    std::normal_distribution<double> noise;
    const double a = 0.8;
    double x = 0.;
    for (int t = 0; t < 1 << 20; ++t) {
        x = a * x + std::sqrt(1 - a * a) * noise(rng);
        acc << x;
    }

    alps::alea::autocorr_result<double> result = acc.finalize();
    std::cout << "<x> = " << result.mean()[0] << " +/- " << result.stderror()[0]
              << ", tau = " << result.tau()[0] << "\n";
}
```

```text
<x> = 0.00242103 +/- 0.00291935, tau = 3.97547
```

ALEA v2 需要 [Eigen](https://eigen.tuxfamily.org) 3.3 或更新版本。ALPS 只在 CMake 找到 Eigen 时才构建它；各程序也需要 Eigen，所以完整构建的 ALPS 都包含它。

## 构建与链接

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS accumulators aleav2)
target_link_libraries(app PRIVATE ALPS::accumulators)   # 或 ALPS::aleav2
```

`ALPS::alps` 包含 `ALPS::accumulators`；`ALPS::aleav2` 是单独的组件。本页的示例就是这样针对 ALPS 开发版构建的。

## 源代码

ALPS 仓库中的 [`src/alps/accumulators`](https://github.com/ALPSim/ALPS/tree/master/src/alps/accumulators) 和 [`src/alps/aleav2`](https://github.com/ALPSim/ALPS/tree/master/src/alps/aleav2)。它们的 README 列出了对 ALPSCore 代码所做的修改和已知的局限。
