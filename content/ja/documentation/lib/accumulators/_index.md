---
title: "アキュムレータと ALEA v2"
description: "ALPS Core Libraries 由来の測定ライブラリ ALPS::accumulators と ALPS::aleav2：モンテカルロデータの平均、ビニング誤差、自己相関時間。"
weight: 7
---

ALPS には、モンテカルロ測定を集めてその誤差を計算するライブラリが 3 つあります。3 つともリリース 3.1.0 と開発版の両方に含まれています。

| ライブラリ | ヘッダー | 使っているもの |
| :--- | :--- | :--- |
| ALEA、`src/alps/alea` | `<alps/alea.h>` | scheduler と parapack フレームワーク上のプログラム（`spinmc`、`loop`、`dirloop_sse`、`worm` など）。[Alea](../alea) を参照 |
| アキュムレータ、`src/alps/accumulators` | `<alps/accumulators.hpp>` | mcbase とその上に作られたプログラム：`hybridization`、`interaction`、`ct-hyb-segment`、`ctaux`、および `pyalps` を使って Python で書いたシミュレーション |
| ALEA v2、`src/alps/aleav2` | `<alps/alea.hpp>` | ALPS ではまだ使われていない |

アキュムレータと ALEA v2 は [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore) から ALPS にコピーされたものです。ALEA を置き換えるものではなく、ALEA は変更されずにデフォルトのままです。ALEA v2 は ALEA とインクルードのプレフィックスと名前空間を共有しますが、同じ名前のファイルはないので、1 つのプログラムで両方を使えます。

## アキュムレータ

プログラムは `accumulator_set` を作り、観測量ごとに名前付きのアキュムレータを 1 つずつ加え、測定値を流し込みます。そこから作った `result_set` が平均、誤差、自己相関時間を与えます。誤差の計算方法はアキュムレータの型で決まります。

| アキュムレータ | 誤差 |
| :--- | :--- |
| `MeanAccumulator` | なし（平均のみ） |
| `NoBinningAccumulator` | 測定値が無相関であると仮定する |
| `LogBinningAccumulator` | サイズ 1, 2, 4, … のビンによるビニング解析。自己相関時間も与える |
| `FullBinningAccumulator` | `LogBinningAccumulator` と同じで、さらにビンを保持するので、⟨m⁴⟩/⟨m²⟩² のような結果の関数の誤差がジャックナイフで求まる |

この例では、正確な値がわかっている相関のある時系列 x<sub>t</sub> = a x<sub>t−1</sub> + √(1−a²) ξ<sub>t</sub>（ξ はガウス雑音）を測定します。⟨x⟩ = 0、⟨x²⟩ = 1、a = 0.8 のとき自己相関時間 τ = a/(1−a) = 4、平均の誤差は √((1+a)/((1−a)N)) = 3/√N です。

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

    // 相関のある時系列：x_t = a x_{t-1} + sqrt(1-a^2) 雑音。<x> = 0、<x^2> = 1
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

N = 2²⁰ のとき平均の正確な誤差は 3/1024 = 0.00293 で、どちらの平均も誤差棒 1 本分以内で正確な値と一致します。

アキュムレータは `alps::hdf5::archive` を通じて HDF5 に保存・読み込みでき、MPI ビルドでは `collective_merge` でプロセス間をまとめます。既知の制限はライブラリの README に一覧があります。たとえば `LogBinningAccumulator` は測定数が 256 未満だと誤差を無限大と報告し、`FullBinningAccumulator` はマージできません。

## ALEA v2

ALEA v2 には、平均（`mean_acc`）、分散（`var_acc`）、共分散（`cov_acc`）、自己相関時間（`autocorr_acc`）、バッチ統計（`batch_acc`）のアキュムレータがあり、誤差伝播と結果の統計的検定も備えています。上と同じ時系列の場合：

```cpp
#include <alps/alea.hpp>
#include <cmath>
#include <iostream>
#include <random>

int main() {
    // 自己相関時間も測る 1 成分のアキュムレータ
    alps::alea::autocorr_acc<double> acc(1);

    // 上と同じ相関のある時系列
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

ALEA v2 には [Eigen](https://eigen.tuxfamily.org) 3.3 以降が必要です。ALPS は CMake が Eigen を見つけたときだけこれをビルドします。プログラムも Eigen を必要とするので、ALPS のフルビルドには必ず含まれます。

## ビルドとリンク

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS accumulators aleav2)
target_link_libraries(app PRIVATE ALPS::accumulators)   # または ALPS::aleav2
```

`ALPS::alps` は `ALPS::accumulators` を含みます。`ALPS::aleav2` は別のコンポーネントです。このページの例は、この方法で ALPS の開発版に対してビルドしました。

## ソース

ALPS リポジトリの [`src/alps/accumulators`](https://github.com/ALPSim/ALPS/tree/master/src/alps/accumulators) と [`src/alps/aleav2`](https://github.com/ALPSim/ALPS/tree/master/src/alps/aleav2)。それぞれの README に、ALPSCore のコードに加えた変更と既知の制限が書かれています。
