---
title: "alps/config.h"
description: "ALPS General ライブラリ"
weight: 2
---

ヘッダー `alps/config.h` には設定オプションが含まれます。これは ALPS の構成時に、CMake が [`cmake/config/config.h.in`](https://github.com/ALPSim/ALPS/blob/master/cmake/config/config.h.in) から（`#cmakedefine` によって）生成します。あわせて、このヘッダーが `<boost/config.hpp>` からインクルードする [Boost の設定マクロ](https://www.boost.org/doc/libs/release/libs/config/doc/html/index.html)も参照してください。

このヘッダーファイルは、どの Boost ヘッダーファイルよりも*前に*インクルードする必要があります。

## マクロ

**表 2.1. `alps/config.h` で定義される（またはされない）マクロ**

| **名前** | **説明** |
| :------- | :-------------- |
| ALPS_HAVE_MPI | ALPS を `-DALPS_ENABLE_MPI=ON` で構成した場合に定義される。 |
| ALPS_HAVE_HDF5 | 常に定義される（HDF5 は必須）。 |
| ALPS_HAVE_HDF5_PARALLEL | HDF5 ライブラリが並列（MPI）入出力をサポートする場合に定義される。 |
| ALPS_HAVE_BLAS | 常に定義される（BLAS は必須）。 |
| ALPS_HAVE_LAPACK | 常に定義される（LAPACK は必須）。 |
| ALPS_ENABLE_OPENMP | ALPS を `-DALPS_ENABLE_OPENMP=ON` で構成した場合に定義される。parapack スケジューラの OpenMP ワーカーが有効になる。 |

この表はリリース 3.1.0 と現在の開発版に当てはまります。ALPS 3.0.0 ではさらに `ALPS_HAVE_UNISTD_H`、`ALPS_HAVE_SYS_SYSTEMINFO_H`、`ALPS_HAVE_SYS_TYPES_H`、`ALPS_HAVE_PTHREAD`、`ALPS_HAVE_EXPAT_PARSER`、`ALPS_HAVE_XERCES_PARSER` も定義されていましたが、これらはもう生成されません。

## 型

このヘッダーは固定幅の整数型を `alps` 名前空間に取り込みます：`int8_t`、`int16_t`、`int32_t`、`int64_t`、その符号なし版 `uint8_t` から `uint64_t`、および `int_least32_t` や `uint_fast64_t` のような `least` 型と `fast` 型です。これらは開発版では `<cstdint>` から、リリース 3.1.0 では `<boost/cstdint.hpp>` から来ますが、どちらでも同じ型です。
