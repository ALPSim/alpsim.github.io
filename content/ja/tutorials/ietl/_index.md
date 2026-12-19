---
title: C++による固有値ソルバー (IETL)
description: "Tutorials for ALPS"
toc: true
weight: 7
math: true
---

物理の多くの問題では、格納できないほど大きな行列の固有値が数個だけ必要になります。量子ハミルトニアンの基底状態、転送行列の最大固有値、確率過程の最も遅いモードなどです。反復固有値ソルバーは、行列とベクトルの積だけを使ってこれらを求めます。ALPS の一部である IETL（Iterative Eigensolver Template Library）は、このようなソルバーを C++ テンプレートとして提供します。`sparsediag`（[ED チュートリアル](../ed)）は IETL の Lanczos ソルバーを使っています。

このチュートリアルは、自分の固有値問題を C++ で解きたい読者を対象としています。各回では、物理模型を扱う短いプログラムを通して1つのソルバーを紹介し、厳密な結果が知られている場合はそれと比較します。どのプログラムも数秒で終わります。

## はじめに

- [IETL-01 べき乗法](ietl01) — 行列を IETL につなぐ方法。転送行列から求める2次元イジング模型の自由エネルギーと中心電荷。
- [IETL-02 Lanczos](ietl02) — 最大20サイトのハイゼンベルク鎖の基底状態エネルギーとスピンギャップ。

## Lanczos 法の実際

- [IETL-03 ゴーストと縮退準位](ietl03) — 収束した準位が再び現れる理由、IETL がそのコピーを取り除く方法、バンド Lanczos 法で縮退した状態を見つける方法。
- [IETL-04 固有ベクトル](ietl04) — 基底状態ベクトル、スピン相関、構造因子。
- [IETL-05 複素行列](ietl05) — 磁場中の量子ドット内の電子を格子上で解く。

## その他のソルバー

- [IETL-06 逆反復法](ietl06) — 指定したエネルギーの準位。アンダーソン模型の局在状態。
- [IETL-07 Jacobi-Davidson](ietl07) — 前処理とスペクトル内部の準位。Bose-Hubbard 鎖の Mott ギャップと Hubbard バンド。
- [IETL-08 Arnoldi](ietl08) — 非対称行列。排他過程の緩和。

## どのソルバーを使うか

| 問題 | ソルバー |
| :------ | :----- |
| エルミート行列の最低または最高の準位 | `ietl::lanczos` |
| 同上、縮退がある場合 | `ietl::bandlanczos` |
| 指定したエネルギー付近の準位で、$(H-\sigma)y=v$ が容易に解ける場合 | `ietl::inverse`、`ietl::rayleigh` |
| 良い前処理があるエルミート行列の準位、またはスペクトル内部の準位 | `ietl::jd` |
| 非エルミート行列の実部が最大の固有値 | `ietl::simple_arnoldi` |
| 支配的な固有値が1つ、最も簡単なコード | `ietl::power` |

## プログラムのビルド

プログラムは ALPS ソースの <a href="https://github.com/ALPSim/ALPS/tree/master/tutorials/ietl" target="_blank" rel="noopener">`tutorials/ietl`</a> にあります。インストール済みの ALPS SDK が必要です。

```sh
cd tutorials/ietl
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=/path/to/alps
cmake --build build
export OPENBLAS_NUM_THREADS=1
build/ising_strip
```

OpenBLAS を使う場合は `OPENBLAS_NUM_THREADS=1` を設定してください。ソルバーは毎ステップ小さな行列を対角化するため、マルチスレッドではかえって大幅に遅くなることがあります。Python スクリプト `plot.py` はプログラムを実行して図を描きます。

{{< callout type="info" >}}
このチュートリアルには 3.1.0 より後の ALPS が必要です。それ以前のバージョンではいくつかのソルバーに誤りがあります。詳しくは ALPS の変更履歴を参照してください。
{{< /callout >}}
