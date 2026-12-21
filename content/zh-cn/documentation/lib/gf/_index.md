---
title: "ALPS/GF 库"
description: "来自 ALPS Core Libraries 的格林函数库 ALPS::gf：定义在松原、虚时、勒让德和指标网格上的格林函数，以及高频尾部、傅里叶变换和 HDF5 存储。"
weight: 13
---

`ALPS::gf` 是 [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore) 的格林函数库，已复制到 ALPS 中，包含在 3.1.0 版本里。格林函数是一个多维数组，它的每个指标都在一个“网格”（mesh）上取值：

| 网格 | 指标 |
| :--- | :--- |
| `matsubara_mesh`、`matsubara_positive_mesh` | 松原频率 (2n+1)π/β（玻色子为 2nπ/β） |
| `itime_mesh` | 从 0 到 β 的虚时 τ |
| `legendre_mesh`、`chebyshev_mesh` | 勒让德或切比雪夫系数 |
| `real_frequency_mesh`、`numerical_mesh` | 实频率以及用户给定的其他格点 |
| `index_mesh`、`momentum_index_mesh`、`real_space_index_mesh` | 自旋和轨道指标、动量、格点 |

`itime_gf`、`omega_gf`、`omega_k_sigma_gf` 等类型为常用的组合命名。该库还提供高频尾部、网格之间的傅里叶变换、分段多项式、连同网格一起保存的 HDF5 存储，以及 MPI 广播。

在 ALPS 中，`ct-hyb-segment`、`ctaux` 和 `dca` 用它存储格林函数；没有它，这些程序不会被构建。（`ctaux` 是在 3.1.0 版本之后加入的。）

## 示例

能量为 ε 的单个费米子能级的格林函数为 G(τ) = −e<sup>−ετ</sup>/(1 + e<sup>−βε</sup>)，因此 G(0) + G(β) = −1。下面的程序把它填入一个 `itime_gf`，写入 HDF5 后再读回：

```cpp
#include <alps/gf/gf.hpp>
#include <alps/hdf5.hpp>
#include <cmath>
#include <iostream>

int main() {
    namespace g = alps::gf;
    const double beta = 10., eps = 0.5;   // 逆温度、能级的能量
    const int ntau = 101;

    // 单个费米子能级的 G(tau) = -exp(-eps tau) / (1 + exp(-beta eps))
    g::itime_gf gtau(g::itime_mesh(beta, ntau));
    for (g::itime_index i(0); i < ntau; ++i) {
        const double tau = gtau.mesh1().points()[i()];
        gtau(i) = -std::exp(-eps * tau) / (1 + std::exp(-beta * eps));
    }

    // 连同网格写入 HDF5，再读回
    {
        alps::hdf5::archive ar("gf_example.h5", "w");
        gtau.save(ar, "/G_tau");
    }
    g::itime_gf loaded;
    {
        alps::hdf5::archive ar("gf_example.h5", "r");
        loaded.load(ar, "/G_tau");
    }
    std::cout << "G(0) = " << loaded(g::itime_index(0))
              << ", G(beta) = " << loaded(g::itime_index(ntau - 1))
              << ", G(0) + G(beta) = " << loaded(g::itime_index(0)) + loaded(g::itime_index(ntau - 1)) << "\n";
}
```

```text
G(0) = -0.993307, G(beta) = -0.00669285, G(0) + G(beta) = -1
```

## 构建与链接

GF 需要 [Eigen](https://eigen.tuxfamily.org) 3.3 或更新版本。ALPS 只在 CMake 找到 Eigen 时才构建它。

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS gf)
target_link_libraries(app PRIVATE ALPS::gf)
target_compile_definitions(app PRIVATE BOOST_DISABLE_ASSERTS)
```

除非定义了 `BOOST_DISABLE_ASSERTS` 和 `NDEBUG`，或者在调试构建中定义了 `ALPS_GF_DEBUG`（它会打开额外的检查），`<alps/gf/mesh.hpp>` 会给出警告。本页的示例就是这样针对 ALPS 开发版构建的。

## 源代码

ALPS 仓库中的 [`src/alps/gf`](https://github.com/ALPSim/ALPS/tree/master/src/alps/gf)。其 README 列出了对 ALPSCore 代码所做的修改。
