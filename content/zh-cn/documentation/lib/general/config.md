---
title: "alps/config.h"
description: "ALPS General 库"
weight: 2
---

头文件 `alps/config.h` 包含配置选项。配置 ALPS 时，CMake 由 [`cmake/config/config.h.in`](https://github.com/ALPSim/ALPS/blob/master/cmake/config/config.h.in)（通过 `#cmakedefine`）生成它。另请参阅该头文件从 `<boost/config.hpp>` 引入的 [Boost 配置宏](https://www.boost.org/doc/libs/release/libs/config/doc/html/index.html)。

注意，这个头文件应在任何 Boost 头文件*之前*包含。

## 宏

**表 2.1. `alps/config.h` 中定义（或未定义）的宏**

| **名称** | **说明** |
| :------- | :-------------- |
| ALPS_HAVE_MPI | 若用 `-DALPS_ENABLE_MPI=ON` 配置 ALPS，则定义。 |
| ALPS_HAVE_HDF5 | 总是定义：HDF5 是必需的。 |
| ALPS_HAVE_HDF5_PARALLEL | 若 HDF5 库支持并行（MPI）输入输出，则定义。 |
| ALPS_HAVE_BLAS | 总是定义：BLAS 是必需的。 |
| ALPS_HAVE_LAPACK | 总是定义：LAPACK 是必需的。 |
| ALPS_ENABLE_OPENMP | 若用 `-DALPS_ENABLE_OPENMP=ON` 配置 ALPS，则定义；这会启用 parapack 调度器中的 OpenMP 工作线程。 |

此表适用于 3.1.0 版本和当前的开发版。ALPS 3.0.0 还定义了 `ALPS_HAVE_UNISTD_H`、`ALPS_HAVE_SYS_SYSTEMINFO_H`、`ALPS_HAVE_SYS_TYPES_H`、`ALPS_HAVE_PTHREAD`、`ALPS_HAVE_EXPAT_PARSER` 和 `ALPS_HAVE_XERCES_PARSER`，这些宏现在已不再生成。

## 类型

该头文件把定宽整数类型引入 `alps` 命名空间：`int8_t`、`int16_t`、`int32_t` 和 `int64_t`，它们的无符号版本 `uint8_t` 到 `uint64_t`，以及 `least` 和 `fast` 变体，如 `int_least32_t` 和 `uint_fast64_t`。在开发版中它们来自 `<cstdint>`，在 3.1.0 版本中来自 `<boost/cstdint.hpp>`，两者是相同的类型。
