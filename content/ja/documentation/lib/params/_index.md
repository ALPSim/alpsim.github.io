---
title: "ALPS/Params ライブラリ"
description: "ALPS Core Libraries 由来のパラメータクラス ALPS::params：型と説明をもつプログラムパラメータを、パラメータファイル、INI ファイル、コマンドライン、XML、HDF5、Python から読み込みます。"
weight: 9
---

`ALPS::params` は [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore) のパラメータクラス `alps::params`（`<alps/params.hpp>`）を収めたライブラリです。ALPSCore から ALPS にコピーされたもので、リリース 3.1.0 に含まれています。mcbase 上に作られたプログラムはこのクラスでパラメータを読みます。不純物ソルバー `hybridization`、`interaction`、`ct-hyb-segment`、`ctaux` のほか、`dca`、`maxent`、そして `pyalps` を使って Python で書いたシミュレーションです。

`spinmc`、`loop`、`dirloop_sse`、`fulldiag`、`dmrg` などの古いプログラムは、代わりに `src/alps/legacy_parameters` の `alps::Parameters` を使います（[General](../general/intro) を参照）。格子ライブラリと模型ライブラリも `alps::Parameters` を読みます。`dmft` は `alps::Parameters` を読み、使われないパラメータを報告するためだけに `alps::params` に変換します。

## パラメータの定義と読み込み

プログラムは読み込むパラメータをすべて、型、説明、そして必要ならデフォルト値とともに定義します。次に、デフォルト値のないパラメータがすべて与えられているかを確認します。

```cpp
#include <alps/params.hpp>
#include <alps/ngs/make_parameters_from_file.hpp>
#include <cstdlib>
#include <iostream>

int main() {
    // ALPS のパラメータファイルを読む
    alps::params parameters = alps::make_parameters_from_file("param.txt");
    // プログラムが読むパラメータをすべて定義する：型、デフォルト値（省略可）、説明
    parameters.define<int>("L", "number of sites")
              .define<double>("J", 1.0, "coupling")
              .define<double>("T", "temperature");
    if (parameters.has_missing(std::cerr))
        return EXIT_FAILURE;
    parameters.has_unused(std::cerr);   // どこでも定義されていないパラメータを警告する
    std::cout << "L = " << parameters["L"].as<int>()
              << ", J = " << parameters["J"].as<double>()
              << ", T = " << parameters["T"].as<double>() << "\n";
}
```

次のパラメータファイル `param.txt` を与えると、

```text
LATTICE="chain lattice"
L=16
J=2
T=J/4
```

プログラムは次のように出力します。

```text
The following arguments are supplied, but never referenced:
LATTICE = chain lattice
L = 16, J = 2, T = 0.5
```

パラメータファイルは古いプログラムと同じ方法で読まれるので、`T=J/4` は 0.5 と評価されます。`LATTICE` は与えられていますが定義されていないため、`has_unused` が一覧に出します。ソルバーも同じ警告を出力します。定義されていないパラメータを読むと例外が投げられます。

mcbase 上のモンテカルロシミュレーションは、定義を static 関数 `define_parameters()` にまとめ、その中で基底クラスの同じ関数を呼びます。`alps::mcbase::define_parameters()` は `SEED`（デフォルト 42）を定義し、MPI アダプタは `Tmin` と `Tmax`（完了率を確認する間隔の下限と上限、秒単位）を加えます。

## 値の読み込み元

| 読み込み元 | 読み込み方法 |
| :--- | :--- |
| INI ファイル、コマンドライン | `alps::params(filename)`、`alps::params(argc, argv)` |
| ALPS のパラメータファイル（`L=10; T=2.25;`） | `alps::make_parameters_from_file(path)`（`<alps/ngs/make_parameters_from_file.hpp>`）。`{ }` ブロックは 1 つまで |
| XML ジョブファイル（`<PARAMETERS>`） | `alps::make_parameters_from_xml(path)`（`<alps/ngs/make_parameters_from_xml.hpp>`） |
| `alps::Parameters` | `alps::make_parameters_from_deprecated(parameters)`（`<alps/ngs/make_parameters_from_deprecated.hpp>`） |
| HDF5 のグループ | `archive["/parameters"] >> parameters` |
| Python の dict | `pyalps.ngs.params(dict)` とソルバーのバインディング |

`alps::make_deprecated_parameters(parameters)` は逆向きに、格子・模型ライブラリが読む `alps::Parameters` に変換します。これら 4 つの変換関数は ALPS 独自の追加で、`src/alps/params/adapters` にあり、`ALPS::alps` にコンパイルされます。

## ビルドとリンク

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS params)
target_link_libraries(app PRIVATE ALPS::params)
```

上の変換関数を使うプログラムは、代わりに `ALPS::params` を含む `ALPS::alps` をリンクします。このページの例は、この方法で ALPS の開発版に対してビルドしました。

## ソース

ALPS リポジトリの [`src/alps/params`](https://github.com/ALPSim/ALPS/tree/master/src/alps/params)。その README に、読み込み元の間で値がどう変換されるか、Python インターフェース、ALPSCore のコードに加えた変更が書かれています。
