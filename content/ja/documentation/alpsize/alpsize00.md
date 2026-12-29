
---
title: Integration-00 ユーザーコード統合
math: true
toc: true
weight: 1
---

## 既存プログラムを ALPS と統合する理由

すでに動作するシミュレーションコードをお持ちなら、単一の C や C++ ファイルであっても、書き直すことなく ALPS の恩恵を受けられます。CMake でビルドして ALPS ライブラリとリンクし、必要な機能を 1 つずつ導入してください：**Parameters** パラメータファイル形式、**Alea** 測定・誤差解析ライブラリ、**Lattice** ライブラリ、そして **Parapack** スケジューラです。

スケジューラを使うと次のことが可能になります。

- コードを追加することなくパラメータ並列化：1 つのパラメータファイルに複数のパラメータセット（例えば複数の温度）を列挙すると、スケジューラがそれらすべての実行と管理を行います。
- 同一バイナリでノート PC・クラスタ・スーパーコンピュータのいずれでも動作。
- チェックポイントとリスタート。
- 統計誤差の自動推定を含む結果の集約。
- 既に並列化されたコードの多段並列化。
- レプリカ交換法などの高度な手法向けのアダプタがすぐに利用可能。

本チュートリアルでは単純な C プログラムから出発し、ステップごとに ALPS の機能を 1 つずつ追加します。各ステップで何がどう変わり、なぜそうするのかを確認できます。

## 題材：Wolff アルゴリズムによる 2 次元 Ising モデル

題材は、周期境界条件を持つ $L \times L$ の正方格子上の 2 次元 Ising モデルで、Wolff の単一クラスターモンテカルロ法でシミュレートします。

Wolff アルゴリズムは、Metropolis 法のように 1 つずつスピンを反転させるのではなく、ランダムに選んだ種となるサイトから、向きの揃ったスピンからなる「クラスター」を成長させます。向きの揃った隣接スピンはそれぞれ確率

$$
p = 1 - e^{-2/T}
$$

（$J = k_B = 1$ とする単位系）でクラスターに追加され、最後にクラスター全体が一括で反転されます。これにより相転移付近での*臨界減速*が大幅に軽減されます。[古典モンテカルロチュートリアル](../../../start/mc)を参照してください。プログラムは磁化とその 2 次・4 次モーメントを測定し、そこから相転移の位置を特定する標準的な指標である Binder 比 $\langle m^2\rangle^2/\langle m^4\rangle$ を計算します。

物理モデルはチュートリアルを通じて変わらないため、ステップ間の違いはすべて ALPS との統合によるものです。

## はじめる前に

{{< callout type="info" >}}
本チュートリアルには ALPS C++ SDK が必要です。SDK は [ALPS をソースからビルド](../../../start/source/)すると得られます。pip パッケージには含まれていません。コマンドラインで C/C++ コードをコンパイルできることを前提としています。
{{< /callout >}}

各ステップのソースファイルは [ALPS リポジトリ](https://github.com/ALPSim/ALPS)の `tutorials/alpsize-00-make` から `tutorials/alpsize-09-scheduler` までのディレクトリにあります。各ディレクトリは単独でビルドできます。ステップのコマンドを実行する前に、そのディレクトリに `cd` してください。ほとんどのディレクトリには期待される出力を収めた `.op` ファイルが付属しているので、比較できます。

## チュートリアル：純粋な C から完全に統合された ALPS プログラムまでの 10 ステップ

ステップを順番に進めてください。各ステップは前のステップのコードを出発点とし、次の概念に必要な部分だけを変更します。

### ステップ 0 — 素の Makefile でコンパイルする

ディレクトリ：`tutorials/alpsize-00-make`

このステップでは手書きの Makefile で `hello.C` をビルドします。まだ ALPS は使わず、コンパイラが動作することを確認するだけです。Makefile のルールは次のとおりです。

```make
hello: hello.C
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $(LDFLAGS) -o $@ $< $(LDLIBS)
```

```bash
make
./hello
```

```text
hello, world
```

### ステップ 1 — CMake によるパッケージング

ディレクトリ：`tutorials/alpsize-01-cmake`

このステップでは同じ `hello.C` を、ALPS を検出してリンクする `CMakeLists.txt` を経由してビルドします。このファイルは [Integration-01：CMake によるパッケージング](../alpsize01)で 1 行ずつ説明しています。

CMake が ALPS を見つけられるよう、`ALPS_DIR` に ALPS インストール先の `share/alps` ディレクトリを設定してからビルドします。

```bash
export ALPS_DIR=/path/to/alps/share/alps
cmake .
make
./hello
```

```text
hello, world
```

以降のステップもすべて同じ方法（`cmake .` の後に `make`）でビルドするため、ここから先は実行コマンドだけを示します。

### ステップ 2 — 純粋な C による Wolff アルゴリズムの実装

ディレクトリ：`tutorials/alpsize-02-original-c`

物理計算コードの出発点は `wolff.c` です。ALPS や C++ の機能を一切使わない、自己完結した Wolff アルゴリズムの C 実装です。格子サイズ（`L = 32`）、温度（`T = 2.2`）、モンテカルロスイープ数はハードコードされた `#define` 定数で、近傍リスト・クラスタースタック・スピン配置は普通の C 配列です。多くの研究コードはこのような形から始まります。

```bash
./wolff
```

```text
Magnetization = -0.002925
Magnetization^2 = 0.625430
Magnetization^4 = 0.408379
Binder Ratio of Magnetization = 0.957841
```

これらの値は C ライブラリの `rand()` に由来するため、プラットフォームによって異なります。ステップ 3 と 4 も同じ値を出力します。ステップ 5 では別の乱数生成器に切り替えるため、値がわずかに変わります。

### ステップ 3 — 慣用的な C++ への移行

ディレクトリ：`tutorials/alpsize-03-basic-cpp`

ステップ 2 の C コードを、動作を変えずに C++ に変換します。

- `<math.h>` を `<cmath>` に置き換える（他の C ヘッダも同様に C++ 版に変更）
- `std` 名前空間の使用
- `printf`/`fprintf` を `std::cout`/`std::cerr` に置き換える
- C++ スタイルのコメントに変更

```bash
./wolff
```

### ステップ 4 — C++ 標準テンプレートライブラリの使用

ディレクトリ：`tutorials/alpsize-04-stl`

生の C 配列と手動の管理が、自分でメモリを管理する標準コンテナに置き換えられます。

- `std::vector<>` が固定サイズの近傍リストとスピン配列を置き換える
- `std::stack<>` が手書きのクラスタースタックを置き換える

```bash
./wolff
```

### ステップ 5 — Boost C++ ライブラリの使用

ディレクトリ：`tutorials/alpsize-05-boost`

2 つの Boost コンポーネントが手書きのコードを置き換えます。

- `<boost/array.hpp>`：固定長配列。4 要素の近傍構造体を置き換える
- `<boost/random.hpp>`：メルセンヌ・ツイスタ乱数生成器。C 標準ライブラリの `rand()` を置き換える

```bash
./wolff
```

```text
Magnetization = -0.000368834
Magnetization^2 = 0.626016
Magnetization^4 = 0.408456
Binder Ratio of Magnetization = 0.959457
```

この数値を覚えておいてください。物理モデルと乱数シードは変わらないため、ステップ 6 と 7 で同じ中心値が再び現れます。

### ステップ 6 — ALPS/parameters によるパラメータ読み込み

ディレクトリ：`tutorials/alpsize-06-parameters`

ハードコードされていた定数（`L`、`T`、スイープ数、熱化ステップ数、乱数シード）を、`alps::Parameters` を通じて ALPS パラメータファイルから読み込むようにします。

```cpp
alps::Parameters params(std::cin);
const int L = params.value_or_default("L", 32);
const double T = params.value_or_default("T", 2.2);
```

`value_or_default` は、パラメータが指定されていない場合に以前のハードコードされた値を使います。パラメータファイル `wolff.ip` は単なるテキストです。

```
L = 32
T = 2.2
```

```bash
./wolff <wolff.ip
```

```text
Magnetization = -0.000368834
Magnetization^2 = 0.626016
Magnetization^4 = 0.408456
Binder Ratio of Magnetization = 0.959457
```

`wolff.ip` は以前と同じ `L` と `T` を指定するので、結果はステップ 5 と完全に一致します。

### ステップ 7 — ALPS/alea による可観測量の測定

ディレクトリ：`tutorials/alpsize-07-alea`

磁化とそのモーメントの手書きの積算を `alps::ObservableSet` に置き換えます。これは測定値を積算し、その統計誤差を推定します。

```cpp
alps::ObservableSet measurements;
measurements << alps::RealObservable("Magnetization");
measurements << alps::RealObservable("Magnetization^2");
measurements << alps::RealObservable("Magnetization^4");
...
measurements["Magnetization"] << dsz;
```

Binder 比のような派生量は `alps::RealObsevaluator` オブジェクトに対する通常の算術演算で計算でき、Alea が統計誤差を伝播させます。

```cpp
alps::RealObsevaluator m2 = measurements["Magnetization^2"];
alps::RealObsevaluator m4 = measurements["Magnetization^4"];
alps::RealObsevaluator binder("Binder Ratio of Magnetization");
binder = m2 * m2 / m4;
```

```bash
./wolff <wolff.ip
```

```text
Binder Ratio of Magnetization: 0.959454 +/- 0.000919
Magnetization: -0.000368834 +/- 0.00213; tau = -0.381
    bin #1   : 32768    entries: error = 0.004371
    bin #2   : 16384    entries: error = 0.0027974
    ...
```

中心値はステップ 5 と一致し、さらに Alea は自動的なビニング解析による誤差棒と自己相関時間の推定値（`tau`）も報告します。

### ステップ 8 — ALPS/lattice による格子の記述

ディレクトリ：`tutorials/alpsize-08-lattice`

手書きの最近接近傍表を、`LATTICE` パラメータから格子を構築する `alps::graph_helper<>` に置き換えます。

```cpp
alps::graph_helper<> graph(params);
const int N = graph.num_sites();
...
for (alps::graph_helper<>::site_descriptor const& sn : boost::make_iterator_range(graph.neighbors(sc))) { ... }
```

格子はコードではなくパラメータになったので、パラメータファイルを編集するだけで別の格子に切り替えられます。組み込みの格子については [ALPS 格子ライブラリ](../../intro/latticehowtos)を参照してください。

このステップには、`lattice.ip` から読み込んだ幾何構造を表示する小さなデモプログラム `lattice.C` も含まれています。

```
LATTICE = "square lattice"
L = 4
```

```bash
./lattice <lattice.ip
```

```text
lattice name = square lattice
number of sites = 16
number of bonds = 32
...
```

```bash
./wolff <wolff.ip
```

```text
Binder Ratio of Magnetization: 0.958369 +/- 0.0011
...
```

期待どおり、$4\times4$ の周期的な正方格子には 16 個のサイトと $16 \times 4 / 2 = 32$ 本のボンドがあります。Binder 比はステップ 7 とわずかに異なりますが、誤差の範囲内で一致します。

### ステップ 9 — ALPS/Parapack スケジューラとの完全な統合

ディレクトリ：`tutorials/alpsize-09-scheduler`

最後のステップでは Parapack スケジューラが制御を引き継ぎます。`main` はスケジューラを起動するだけです。

```cpp
#include <alps/parapack/parapack.h>
int main(int argc, char** argv) { return alps::parapack::start(argc, argv); }
```

シミュレーションは `Worker` クラス（`wolff_worker.h`）に移り、スケジューラが必要に応じてそのメソッドを呼び出します。

- コンストラクタと `init_observables` がシミュレーションのセットアップと可観測量の登録を行う
- `run` が 1 単位のモンテカルロ処理（ここでは 1 回のクラスター更新）を実行する
- `is_thermalized` と `progress` が、熱化が終わったか、実行がどこまで進んだかをスケジューラに伝える
- `save` と `load` がチェックポイントデータの書き込みと読み込みを行い、これによってプログラムはリスタートに対応する

```cpp
class wolff_worker : public alps::parapack::lattice_mc_worker<> {
  ...
  void run(alps::ObservableSet& obs) { ... }
  bool is_thermalized() const { return mcs >= MCTHRM; }
  double progress() const { return 1.0 * mcs / (MCTHRM + MCSTEP); }
  void save(alps::ODump& dp) const { dp << mcs << spin << sz; }
  void load(alps::IDump& dp) { dp >> mcs >> spin >> sz; }
};
```

Worker は格子へのアクセス（`neighbors`、`num_sites`）と乱数（`random_01`）を `lattice_mc_worker` から継承します。実行後には evaluator クラスが Binder 比を計算します。どちらも、`ALGORITHM` パラメータで選択される名前でスケジューラに登録されます。

```cpp
PARAPACK_REGISTER_WORKER(wolff_worker, "wolff");
PARAPACK_REGISTER_EVALUATOR(wolff_evaluator, "wolff");
```

パラメータファイル `wolff.ip` には 3 つのパラメータセットが列挙されており、スケジューラはそのすべてを実行します。

```
ALGORITHM = "wolff"
SEED = 93812
LATTICE = "square lattice"
L = 32
{ T = 2.2 }
{ T = 2.4 }
{ T = 2.6 }
```

```bash
./wolff <wolff.ip
```

```text
...
T = 2.2;
...
Binder Ratio of Magnetization: 0.95905 +/- 0.001
...
```

このディレクトリには、`SEED` を外して `NUM_CLONES = 16` を追加し、各温度につき 16 個の独立なレプリカ（「クローン」）を実行する `wolff_params` と、最小限の `hello` Worker（`./hello <hello.ip`）も含まれています。本番の計算では、まずパラメータファイルを XML に変換してください。こうするとスケジューラが結果ファイルとチェックポイントファイルを書き出し、中断した実行を再開できます。

```bash
parameter2xml wolff_params
./wolff wolff_params.in.xml
```

## 次のステップ

- Fortran のコード：[Integration-02：Fortran 入門](../alpsize02)と[Integration-03：Fortran アプリケーション開発](../alpsize03)。
- CMake の設定の詳細：[Integration-01：CMake によるパッケージング](../alpsize01)。
