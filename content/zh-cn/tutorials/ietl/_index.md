---
title: C++ 本征值求解器 (IETL)
description: "Tutorials for ALPS"
toc: true
weight: 7
math: true
---

物理中的许多问题只需要一个大矩阵的少数几个本征值，而这个矩阵大到无法存储：量子哈密顿量的基态、转移矩阵的最大本征值、随机过程中最慢的模式。迭代本征值求解器仅通过矩阵与向量的乘积就能求出它们。作为 ALPS 一部分的迭代本征值求解器模板库（Iterative Eigensolver Template Library，IETL）以 C++ 模板的形式提供这类求解器；`sparsediag`（[ED 教程](../ed)）使用的就是其中的 Lanczos 求解器。

这些教程面向希望用 C++ 求解自己的本征值问题的读者。每个教程用一个针对物理模型的短程序介绍一种求解器，并在精确结果已知时与之比较。所有程序都能在数秒内运行完毕。

## 入门

- [IETL-01 幂法](ietl01) — 如何将矩阵接入 IETL；由转移矩阵计算二维伊辛模型的自由能和中心荷。
- [IETL-02 Lanczos](ietl02) — 最多 20 个格点的海森堡链的基态能量和自旋能隙。

## Lanczos 实践

- [IETL-03 鬼能级与简并能级](ietl03) — 已收敛的能级为何会重复出现，IETL 如何剔除这些副本，以及带状 Lanczos 如何找到简并态。
- [IETL-04 本征向量](ietl04) — 基态向量、自旋关联与结构因子。
- [IETL-05 复矩阵](ietl05) — 格点化的磁场中量子点内的电子。

## 其他求解器

- [IETL-06 反迭代](ietl06) — 给定能量处的能级；Anderson 模型的局域态。
- [IETL-07 Jacobi-Davidson](ietl07) — 预条件与谱内部的能级；玻色-哈伯德链的 Mott 能隙与 Hubbard 带。
- [IETL-08 Arnoldi](ietl08) — 非对称矩阵；排斥过程的弛豫。

## 选择哪种求解器？

| 问题 | 求解器 |
| :------ | :----- |
| 厄米矩阵的最低或最高能级 | `ietl::lanczos` |
| 同上，且存在简并 | `ietl::bandlanczos` |
| 给定能量附近的能级，且 $(H-\sigma)y=v$ 容易求解 | `ietl::inverse`、`ietl::rayleigh` |
| 有良好预条件子的厄米矩阵的能级，或谱内部的能级 | `ietl::jd` |
| 非厄米矩阵实部最大的本征值 | `ietl::simple_arnoldi` |
| 单个占优的本征值，代码最简单 | `ietl::power` |

## 编译程序

程序位于 ALPS 源代码的 <a href="https://github.com/ALPSim/ALPS/tree/master/tutorials/ietl" target="_blank" rel="noopener">`tutorials/ietl`</a> 目录，需要已安装的 ALPS SDK：

```sh
cd tutorials/ietl
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=/path/to/alps
cmake --build build
export OPENBLAS_NUM_THREADS=1
build/ising_strip
```

使用 OpenBLAS 时请设置 `OPENBLAS_NUM_THREADS=1`：求解器在每一步都要对角化小矩阵，多线程可能使其慢得多。Python 脚本 `plot.py` 运行这些程序并绘制图形。

{{< callout type="info" >}}
这些教程需要 3.1.0 之后的 ALPS 版本。更早的版本中有若干求解器存在错误，详见 ALPS 的更新日志。
{{< /callout >}}
