---
title: "ALPS/GF ライブラリ"
description: "ALPS Core Libraries 由来のグリーン関数ライブラリ ALPS::gf：松原・虚時間・ルジャンドル・インデックスのメッシュ上のグリーン関数と、テール、フーリエ変換、HDF5 への保存。"
weight: 13
---

`ALPS::gf` は [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore) のグリーン関数ライブラリで、ALPS にコピーされ、リリース 3.1.0 に含まれています。グリーン関数は多次元配列で、各インデックスが 1 つの「メッシュ」の上を動きます。

| メッシュ | インデックス |
| :--- | :--- |
| `matsubara_mesh`、`matsubara_positive_mesh` | 松原振動数 (2n+1)π/β（ボソンでは 2nπ/β） |
| `itime_mesh` | 0 から β までの虚時間 τ |
| `legendre_mesh`、`chebyshev_mesh` | ルジャンドル係数またはチェビシェフ係数 |
| `real_frequency_mesh`、`numerical_mesh` | 実振動数、およびユーザーが与えるその他の格子 |
| `index_mesh`、`momentum_index_mesh`、`real_space_index_mesh` | スピンと軌道のインデックス、運動量、サイト |

`itime_gf`、`omega_gf`、`omega_k_sigma_gf` などの型が、よく使う組み合わせに名前をつけています。このライブラリには、高周波テール、メッシュ間のフーリエ変換、区分多項式、メッシュごと保存する HDF5 入出力、MPI ブロードキャストもあります。

ALPS では `ct-hyb-segment`、`ctaux`、`dca` がグリーン関数をこのライブラリに格納しており、これがないとビルドされません（`ctaux` はリリース 3.1.0 より後に追加されました）。

## 例

エネルギー ε の 1 つのフェルミオン準位のグリーン関数は G(τ) = −e<sup>−ετ</sup>/(1 + e<sup>−βε</sup>) なので、G(0) + G(β) = −1 です。このプログラムはこれを `itime_gf` に入れ、HDF5 に書き出し、読み戻します。

```cpp
#include <alps/gf/gf.hpp>
#include <alps/hdf5.hpp>
#include <cmath>
#include <iostream>

int main() {
    namespace g = alps::gf;
    const double beta = 10., eps = 0.5;   // 逆温度、準位のエネルギー
    const int ntau = 101;

    // 1 つのフェルミオン準位の G(tau) = -exp(-eps tau) / (1 + exp(-beta eps))
    g::itime_gf gtau(g::itime_mesh(beta, ntau));
    for (g::itime_index i(0); i < ntau; ++i) {
        const double tau = gtau.mesh1().points()[i()];
        gtau(i) = -std::exp(-eps * tau) / (1 + std::exp(-beta * eps));
    }

    // メッシュとともに HDF5 に書き出し、読み戻す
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

## ビルドとリンク

GF には [Eigen](https://eigen.tuxfamily.org) 3.3 以降が必要です。ALPS は CMake が Eigen を見つけたときだけこれをビルドします。

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS gf)
target_link_libraries(app PRIVATE ALPS::gf)
target_compile_definitions(app PRIVATE BOOST_DISABLE_ASSERTS)
```

`<alps/gf/mesh.hpp>` は、`BOOST_DISABLE_ASSERTS` と `NDEBUG` が定義されているか、デバッグビルド用に `ALPS_GF_DEBUG`（追加のチェックを有効にする）が定義されていないと警告を出します。このページの例は、この方法で ALPS の開発版に対してビルドしました。

## ソース

ALPS リポジトリの [`src/alps/gf`](https://github.com/ALPSim/ALPS/tree/master/src/alps/gf)。その README に、ALPSCore のコードに加えた変更が書かれています。
