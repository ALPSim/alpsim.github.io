
---
title: "乱数ライブラリ"
description: "ALPS 乱数ライブラリ"
weight: 1
---

- [多変量正規分布](#multivariate-normal-distribution)
- [実行時多態なバッファ付き生成器クラス](#runtime-polymorphic-buffered-generator-classes)
- [並列乱数生成器](#parallel-random-number-generators)
- [SPRNG 並列乱数ライブラリのラッパー](#wrappers-to-the-sprng-parallel-random-number-library)

Random ライブラリは Boost Random ライブラリに対する拡張を提供します。特に、多変量正規分布と並列乱数生成器を提供します。

## 多変量正規分布 {#multivariate-normal-distribution}

multivariate_normal_distribution クラステンプレートは、相関のある正規分布乱数を生成する多変量正規分布を実装します。

多変量正規分布に従う乱数とは、与えられた平均値 M(i) と共分散行列 Cov(i,j) に従って分布する n 個の乱数の列です。

シーケンス型を `result_type` として用いるのではなく、基底となる実数型を `result_type` のままにするという設計判断がなされました。そのため、n 個の多変量正規乱数をすべて得るには n 回の連続した呼び出しが必要です。これにより、`result_type` として特定のコンテナ型を選ぶ必要がなくなり、しかも例えば `std::generate` を用いて任意のコンテナを埋めることができます。

この分布のコンストラクタは、共分散行列 Cov = C C<sup>T</sup> のコレスキー分解 C と、平均値のベクトル M を受け取ります。用いられるアルゴリズムは、まず平均 0・分散 1 の正規分布に従う n 個の乱数からなるベクトル v を生成し、次に式 M + C * v によって多変量乱数を計算します。

## 実行時多態なバッファ付き生成器クラス {#runtime-polymorphic-buffered-generator-classes}

- [はじめに](#introduction)
- [使用例 1：バッファ付き生成器](#example-1-a-buffered-generator)
- [使用例 2：バッファ付きエンジン](#example-2-a-buffered-engine)

### はじめに {#introduction}

`Boost.Random` と TR1 の乱数ライブラリは、効率的な擬似乱数生成器を多数提供しています。これらの擬似乱数生成器は、真の乱数の代わりに使えるほど「十分に」ランダムに見える数を生成するアルゴリズム上の規則に従っています。しかし、これらの「乱数」は真にランダムではないため、高精度のモンテカルロシミュレーションで使用する際には注意が必要です。経験上、特定の用途に対する乱数生成器の品質を確かめる唯一の信頼できる検査は、複数の種類の乱数生成器を用いて計算をやり直すことです。

実行時に乱数エンジンを切り替えやすくするために、ここでは多態的な生成器クラスを提供します。仮想 `operator()` のコスト、すなわち 1 つの数ごとに仮想関数呼び出しが必要になるコストは、高性能アプリケーションでは許容できないため、buffered_generator は仮想関数 `fill_buffer` を用いて 1 つではなく一連の数を生成し、バッファが尽きるまではインライン化された `operator()` によってそのバッファから値を返します。

抽象クラステンプレート buffered_generator<ResultType> と、与えられた生成器を用いてバッファを埋める具象派生クラステンプレート basic_buffered_generator<GeneratorType,ResultType> を提供します。

生成器ごとに値域が異なりうるため、利便性のために乱数生成器クラステンプレート buffered_uniform_01<RealType>（具象派生テンプレート basic_buffered_uniform_01<Engine,RealType> を伴う）も追加で提供します。このテンプレートは `min()` と `max()` 関数を提供することで一様乱数生成器をモデル化しており、したがって `Boost.Random` の任意の分布と組み合わせて使用できます。

### 使用例 1：バッファ付き生成器 {#example-1-a-buffered-generator}

最初の例は、バッファ付き生成器を作成してシミュレーションで使用する方法を示します。

```cpp
#include <alps/random/buffered_generator.hpp>
#include <boost/random.hpp>
#include <iostream>

// 簡単なシミュレーションの例。通常はもっとずっと複雑になります
double simulate(alps::buffered_generator<double>& gen)
{
    double sum=0;
    for (int i=0;i<100000;i++)
        sum += gen();
    return sum;
}

// buffered_generator を作成する
template <class RNG>
void simulate_it()
{
    typedef boost::variate_generator<RNG&,boost::normal_distribution<> > gen_type;
    RNG engine;
    alps::basic_buffered_generator<gen_type,double> 
        gen(gen_type(engine,boost::normal_distribution<>()));

    std::cout << simulate(gen) << std::endl;
}

// 2 種類の生成器でシミュレーションを呼び出す
int main()
{
    simulate_it<boost::mt11213b>();
    simulate_it<boost::mt19937>();
}
```

### 使用例 2：バッファ付きエンジン {#example-2-a-buffered-engine}
次の例では、多態的な `buffered_uniform_01` 生成器を一様乱数生成エンジンとして用い、一様分布と正規分布という異なる分布に従う変量を生成します。buffered_generator は Generator のモデルですが UniformRandomNumberGenerator のモデルではないため、`variate_generator` のエンジンとしては使用できないことに注意してください。

```cpp
#include <alps/random/buffered_uniform_01.hpp>
#include <boost/random.hpp>
#include <iostream>

// 簡単なシミュレーションの例。通常はもっとずっと複雑になります
double simulate(alps::buffered_uniform_01<double>& gen)
{
    double sum=0;
    for (int i=0;i<100000;i++)
        sum += gen();

    typedef boost::variate_generator<alps::buffered_uniform_01<double>&,boost::normal_distribution<> > gen_type;
    gen_type gauss(gen,boost::normal_distribution<>());
    for (int i=0;i<100000;i++)
        sum += gauss();
    return sum;
}

// buffered_generator を作成する
template <class RNG>
void simulate_it()
{
    alps::basic_buffered_uniform_01<RNG> gen;
    std::cout << simulate(gen) << std::endl;
}

// 2 種類の生成器でシミュレーションを呼び出す
int main()
{
    simulate_it<boost::mt11213b>();
    simulate_it<boost::mt19937>();
}
```

## 並列乱数生成器 {#parallel-random-number-generators}

- [並列乱数生成器の概要](#introduction-to-parallel-random-number-generator)
- [並列一様乱数生成器のコンセプト](#parallel-uniform-random-number-generator-concept)
- [名前付きパラメータインターフェース](#named-parameters-interface)
- [並列シード設定関数](#parallel-seeding-functions)
- [利用可能な並列生成器](#parallel-random-number-generators-1)

### 並列乱数生成器の概要 {#introduction-to-parallel-random-number-generator}

並列計算機上の確率的シミュレーションには、単一 CPU 上のシミュレーションにはない問題がもう 1 つあります。乱数ストリームが 1 本あればよいのではなく、CPU ごとに互いに相関のない乱数ストリームが必要になるのです。65536 個の CPU を持つ超並列計算機も存在するため、これは非常に難しい課題になりえます。

[Scalable Parallel Pseudo Random Number Generators Library (SPRNG)](https://web.archive.org/web/20260213000904/http://sprng.org/) は、この課題を解決するために設計された C ライブラリです。[SPRNG の論文](https://web.archive.org/web/20260213000904/http://sprng.org/Version1.0/paper/node7.html)で詳しく説明されているように、生成器のパラメータ化やサイクル分割の手法を用いるなど、独立な並列乱数ストリームを作成する方法はいくつかあります。

独立なストリームを作成する方法は生成器の選択に依存するため、汎用的なシード設定は実装できず、シード設定の仕組みは生成器固有のものになります。しかし、共通のインターフェースは可能であり、私たちは SPRNG ライブラリの設計に従い、グローバルシードに加えて次の 2 つのパラメータを要求します。

- `stream_number`：現在のストリームの番号
- `total_streams`：必要なストリームの総数

どの並列乱数生成器も、`total_streams` と `global_seed` が同じ値で `stream_number` が異なる値で作成された生成器が、互いに独立で重なりのない乱数列を生成することを保証しなければなりません。並列アプリケーションでは、典型的にはノード番号を `stream_number` に、ノードの総数を `total_streams` に選びます。

### 並列一様乱数生成器のコンセプト {#parallel-uniform-random-number-generator-concept}

並列一様乱数生成器は UniformRandomNumberGenerator を精緻化したもので、一様乱数のストリーム（列）を 1 本だけでなく、互いに独立なものを多数提供します。

以下の表において、

- `X` はコンセプト ParallelUniformRandomNumberGenerator のモデルを表します。
- `v` は型 `X` のオブジェクトです。
- `s` は整数値です。
- `num` と `total` は `num < total` を満たす符号なし整数値です。
- `first` と `last` は値型が `unsigned int` に変換可能な入力イテレータです。`first` は非 const である必要があります。

`total` の値が同じで `num` の値が異なるようにシードされた並列一様乱数生成器は、`v` 以外のすべての引数（該当する場合は範囲 `[first, last)` の値も含む）が等価であれば、互いに独立で重なりのない乱数列を生成しなければなりません。

**表 3.1. ParallelUniformRandomNumberGenerator の要件**

| **式** | **戻り値の型** | **備考** |
| :------------- | :-------------- | :------- |
| `seed(v,num,total)` | `void` | `v` のデフォルトの並列シード設定 |
| `seed(v,num,total,s)` | `void` | シード `s` による `v` の並列シード設定 |
| `seed(v,num,total,first,last)` | `void` | 2 つのイテレータによる `v` の並列シード設定。意味論は、イテレータの組による UniformRandomNumberGenerator のシード設定と同一ですが、唯一の違いとして、範囲 `[first, last)` の要素が同一で total の値も同一だが `num` の値が異なる場合、生成器は互いに独立で重なりのない乱数列を生成します。 |

### 名前付きパラメータインターフェース {#named-parameters-interface}

並列乱数生成器のシード設定を簡単にするため、このライブラリで提供される生成器は名前付きパラメータインターフェースを実装しています。

**表 3.2. ParallelUniformRandomNumberGenerator の名前付きパラメータインターフェース**

| **式** | **戻り値の型** | **備考** |
| :------------- | :-------------- | :------- |
| `X::max_streams` | `int` | `X` が提供する独立なストリームの最大数 |
| `X(...)` | `X` | 下表に示す名前付きパラメータ引数を用いて型 `X` のオブジェクトを作成します |
| `v.seed(...)` | `void` | 下表に示す名前付きパラメータ引数を用いて `v` をシードします |
| `v.seed(first,last,...)` | `void` | `[first, last)` で与えられる値の範囲と、下表に示す名前付きパラメータ引数を用いて `v` をシードします |


使用するパラメータは次のとおりです。

**表 3.3. ParallelUniformRandomNumberGenerator のシード設定のための名前付きパラメータ**

| **パラメータ名** | **デフォルト** | **有効な値** |
| :----------------- | :---------- | :--------------- |
| `total_streams` | 1 | `0 <= total_streams < X::max_streams` |
| `stream_number` | 0 | `0 <= stream_number < total_streams` |
| `global_seed` | 0 |  |

`total_streams` と `global_seed` が同じ値で `stream_number` が異なる値で作成された並列一様乱数生成器は、互いに独立で重なりのない乱数列を生成します。

### 並列シード設定関数 {#parallel-seeding-functions}

ヘッダー [`alps/random/parallel/seed.hpp`](https://github.com/ALPSim/ALPS/blob/master/src/alps/random/include/alps/random/parallel/seed.hpp) と [`alps/random/parallel/mpi.hpp`](https://github.com/ALPSim/ALPS/blob/master/src/alps/random/include/alps/random/parallel/mpi.hpp) は、ParallelUniformRandomNumberGenerator コンセプトが要求する並列シード設定関数のデフォルト実装と、追加の便利な関数を提供します。

### 利用可能な並列生成器 {#parallel-random-number-generators-1}

ALPS Random ライブラリには、64 ビット線形合同法生成器と WELL 生成器が、ヘッダー [`alps/random/parallel/lcg64.hpp`](https://github.com/ALPSim/ALPS/blob/master/src/alps/random/include/alps/random/parallel/lcg64.hpp) と [`alps/random/parallel/well.hpp`](https://github.com/ALPSim/ALPS/blob/master/src/alps/random/include/alps/random/parallel/well.hpp) に含まれています。

64 ビット線形合同法生成器テンプレート `alps::random::parallel::lcg64` には、十分に検証された 3 通りの乗数を用いる 3 つの定義済みインスタンス化 `lcg64a`、`lcg64b`、`lcg64c` が用意されています。他の線形合同法生成器と同様に、漸化式 x(n+1) := (a * x(n) + c) mod m が用いられます。この実装では m=2^64 であり、テンプレート引数として与えられる乗数 a は 3 つの生成器でそれぞれ異なります。素数の加算定数 c はストリーム番号に応じて選ばれるため、各ストリームに対して独立な列が得られます。

クラステンプレート `alps::random::parallel::well` の 2 つのインスタンス化 `well512a` と `well1024a` によって提供される WELL 生成器は、並列一様擬似乱数生成器をモデル化しており、そのアルゴリズムは [Improved Long-Period Generators Based on Linear Recurrences Modulo 2, F. Panneton, P. L'Ecuyer and M. Matsumoto, submitted to ACM TOMS](https://doi.org/10.1145/1132973.1132974) に記述されています。並列シード設定は確率的サイクル分割に基づいています。

- 単一シード方式では、擬似乱数生成器（デフォルト：`alps::lcg64a`）を呼び出し、`total_streams` 個の WELL 生成器のための乱数シードを得ます。
- イテレータ方式では、`total_streams` 個すべての WELL 生成器の状態ベクトルをバッファから埋めます。

## SPRNG 並列乱数ライブラリのラッパー {#wrappers-to-the-sprng-parallel-random-number-library}

- [ラッパーの概要](#introduction-to-wrappers)
- [SPRNG ラッパー](#sprng-wrappers)
- [SPRNG のビルド](#building-sprng)

### ラッパーの概要 {#introduction-to-wrappers}

[Scalable Parallel Pseudo Random Number Generators Library (SPRNG)](https://web.archive.org/web/20260213000904/http://sprng.org/) は、並列乱数生成器のための C ライブラリとして最も広く使われ、移植性の高いものです。このヘッダーは、SPRNG ライブラリの生成器に対する Boost.Random および TR1 準拠のラッパーを提供します。

### SPRNG ラッパー {#sprng-wrappers}

並列乱数生成器に要求されるメンバーに加えて、SPRNG ラッパーは以下を提供します。ここで X は SPRNG 生成器の型、v はその型のオブジェクトです。


| **式** | **備考** |
| :------------- | :-------- |
| `X::sprng_type` | SPRNG 乱数生成器の種類を表す整数 |
| `X::max_param` | この生成器で許されるパラメータ値の種類数 |

名前付きパラメータは並列乱数生成器の規約に従いますが、名前付きパラメータが 1 つ追加されています。

| **パラメータ名** | **デフォルト** | **有効な値** |
| :----------------- | :---------- | :--------------- |
| parameter | 0 | `0 <= parameter < X::max_param` |

このパラメータは、例えば線形合同法生成器で異なる乗数を選ぶといった形で生成器をパラメータ化します。シードが同一でパラメータが異なる生成器は、互いに独立な乱数列を与えることが保証されます。`max_param` の値は通常小さいため、この追加パラメータの用途は限られており、一般には `stream_number` パラメータに異なる値を用いて独立な列を得るほうがよいでしょう。

次の表に、各種 SPRNG 生成器の定数の具体的な値を示します。


| **SPRNG 生成器** | **sprng_type** | **max_streams** | **max_param** |
| :------------------ | :------------- | :-------------- | :------------ |
| `alps::random::sprng::lfg` | 0 | 2^31-1 | 11 |
| `alps::random::sprng::lcg` | 1 | 2^19 | 7 |
| `alps::random::sprng::lcg64` | 2 | 146138719 | 3 |
| `alps::random::sprng::cmrg` | 3 | 146138719 | 3 |
| `alps::random::sprng::mlfg` | 4 | 2^31-1 | 11 |
| `alps::random::sprng::pmlcg` | 5 | 2^30 | 1 |

クラスのメンバーとその意味論は、並列乱数生成器のコンセプトで定義されたものと同じです。

### SPRNG のビルド {#building-sprng}

SPRNG ラッパーはヘッダーオンリーのライブラリですが、実行ファイルは SPRNG ライブラリとリンクする必要があります。SPRNG ライブラリは [SPRNG のウェブページ](https://web.archive.org/web/20260213000904/http://sprng.org/)からソース形式でダウンロードできます。

ALPS は CMake でビルドされ、SPRNG をビルドしたり検索したりはしません。インストールされるのは `alps/random/sprng/` にあるラッパーヘッダーのみです。これらを使用するには、SPRNG を自分でビルドし、そのインクルードディレクトリとライブラリを自分のプロジェクトのビルドに追加してください（例えば CMake の `target_include_directories` と `target_link_libraries` を使用します）。

PMLCG 生成器にはさらに [GMP](https://gmplib.org/) ライブラリが必要であり、その場合はこれもリンクする必要があります。
