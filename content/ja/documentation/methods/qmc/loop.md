---
title: ループアルゴリズム
linkTitle: Loop
description: "loop プログラム：経路積分または SSE 表示による、量子スピン模型のためのマルチクラスター量子モンテカルロ法。"
math: true
weight: 3
---

`loop` は、ループ（マルチクラスター）アルゴリズムにより有限温度の量子スピン系をシミュレートします。配位は虚時間上の世界線配位で、連続虚時間（経路積分表示）または演算子列（確率的級数展開、SSE）で表されます。

各モンテカルロステップでは、相互作用に応じて世界線上にグラフ要素を置き、配位をループに分割します。各ループを反転するかどうかは独立に決めます。反転確率は、縦磁場がない場合は $1/2$、縦磁場がある場合は $(1 + \tanh(\beta w))/2$ です。ここで、$\beta$ は逆温度、$w$ はコード中の符号付きクラスター重みです。

大きなループは配位を大域的に変えるので、臨界点の近くでも自己相関時間は短く、改良推定量によってループの大きさから相関関数や感受率を小さな分散で測定できます。

`loop` は、[格子ライブラリ](../../../intro/latticehowtos/)の任意の格子上の任意のスピン $S$ をもつスピン模型を扱い、次の項を含められます。

- 2 スピン間の XXZ 交換相互作用：ハイゼンベルグ、XY、イジング結合（強磁性または反強磁性）
- $S > 1/2$ に対する一イオン異方性 $D (S^z_i)^2$
- 横磁場 $\Gamma S^x_i$
- 縦磁場 $h S^z_i$（経路積分表示のみ）

イジング的（容易軸）異方性をもつ模型は、アルゴリズムが世界線の対を凍結できるため効率よくシミュレートできます。フラストレートした模型も実行できますが負符号問題があり、`loop` は `WARNING: model is classically frustrated` または `WARNING: model has negative signs` と表示します。ボソンや、`loop` が扱えない項をもつスピン模型には [`dirloop_sse`](../sse/#dirloop_sse) または [`worm`](../worm/) を使ってください。`loop` は Todo と Kato による ALPS/looper のコードで、pip の `pyalps` とともにインストールされます。

## 例

次のスクリプトは、10 サイトのスピン 1/2 ハイゼンベルグ鎖を $T = 0.5$ で各表示について 1 回ずつ実行し、サイトあたりのエネルギーと一様感受率を表示します。

```python
import pyalps

# T = 0.5 での 10 サイトのスピン 1/2 ハイゼンベルグ鎖を、両方の表示で
parms = []
for algorithm in ["loop", "loop; sse"]:
    parms.append({
        "LATTICE": "chain lattice",
        "L": 10,
        "MODEL": "spin",
        "local_S": 0.5,
        "J": 1,
        "T": 0.5,
        "ALGORITHM": algorithm,
        "SWEEPS": 200000,
        "THERMALIZATION": 10000,
    })

input_file = pyalps.writeInputFiles("chain", parms)
pyalps.runApplication("loop", input_file)

data = pyalps.loadMeasurements(pyalps.getResultFiles(prefix="chain"),
                               ["Energy Density", "Susceptibility"])
for task in data:
    for d in task:
        v = d.y[0]
        print(f"{d.props['ALGORITHM']:10s} {d.props['observable']:15s} {v.mean:.5f} +/- {v.error:.5f}")
```

スケジューラの進行状況のメッセージの後に、次が表示されます。

```text
loop; sse  Energy Density  -0.34226 +/- 0.00067
loop; sse  Susceptibility  0.14366 +/- 0.00024
loop       Energy Density  -0.34173 +/- 0.00080
loop       Susceptibility  0.14398 +/- 0.00026
```

同じ鎖の厳密対角化では $-0.34177$ と $0.14387$ です。モンテカルロの値は誤差棒の範囲で実行ごとに変わります。

### コマンドラインから

同じシミュレーションをパラメータファイル `parm` から行うには：

```ini
LATTICE = "chain lattice"
L = 10
MODEL = "spin"
local_S = 1/2
J = 1
T = 0.5
SWEEPS = 200000
THERMALIZATION = 10000
{ ALGORITHM = "loop" }
{ ALGORITHM = "loop; sse" }
```

```ShellSession
parameter2xml parm
loop parm.in.xml
```

各 `{ }` ブロックが 1 つのタスクです。結果は `parm.task1.out.h5`、`parm.task2.out.h5`、... にあり、上と同様に `pyalps.loadMeasurements` で読めます。`loop --help` で `--time-limit` や `--mpi` などスケジューラのオプションが、`loop --citations` で引用すべき論文が表示されます。チュートリアル [MC-02](../../../../tutorials/mcs/mc02/) と [MC-08](../../../../tutorials/mcs/mc08/) は `loop` を使っています。

## アルゴリズム

`ALGORITHM` で表示と、必要ならレプリカ交換を選びます。

| `ALGORITHM` | 表示 |
| :-- | :-- |
| `loop` または `loop; path integral` | 連続虚時間の経路積分（既定）。 |
| `loop; sse` | 確率的級数展開。縦磁場には対応しない。 |
| `loop; exchange`, `loop; path integral; exchange`, `loop; sse; exchange` | 上と同じで、温度間のレプリカ交換を行う。 |

2 つの表示は同じ分布をサンプルし、誤差棒の範囲で同じ結果を与えます。効率は模型によります。`loop; sse` は [SSE 表示](../sse/)でループクラスター更新を行います。[`dirloop_sse`](../sse/#dirloop_sse) プログラムは同じ表示で有向ループを用い、ボソンも扱えます。

### レプリカ交換

`exchange` を指定すると、`loop` は温度ごとに 1 つのレプリカを走らせ、隣り合う温度の間で配位を交換します。`T` の代わりに温度の組を与えます。

| **名前** | **説明** |
| :------- | :------- |
| T_MIN, T_MAX, NUM_REPLICAS | $T$ について等間隔な `NUM_REPLICAS` 個の温度。 |
| BETA_MIN, BETA_MAX, NUM_REPLICAS | $\beta$ について等間隔な温度。 |
| TEMPERATURE_SET, INVERSE_TEMPERATURE_SET | 空白で区切った明示的なリスト：`"0.5 1 1.5 2"`。カンマや括弧は正しく読まれない。 |
| EXCHANGE_INTERVAL | 交換を試みる間のスイープ数（既定値 1）。 |
| OPTIMIZE_TEMPERATURE | 熱平衡化の間に温度の組を最適化する（既定値 false）。 |

各温度の結果は別々のファイル `*.replica1.h5`、`*.replica2.h5`、... に書き出され、下の観測量に加えて `EXMC: Temperature` と `EXMC: Acceptance Rate`（次の温度との交換の採択率）を含みます。

## パラメータ

格子、模型とそのパラメータ（[共通パラメータ](../../../intro/parameters/)を参照）に加えて：

| **名前** | **既定値** | **説明** |
| :------- | :--------- | :------- |
| T | | 温度。代わりに `BETA` を与えてもよい。 |
| ALGORITHM | `loop` | [アルゴリズム](#アルゴリズム)を参照。 |
| SWEEPS | 65536 | 熱平衡化後のモンテカルロステップ数。 |
| THERMALIZATION | SWEEPS/8 | 熱平衡化のモンテカルロステップ数。 |
| MEASURE[Correlations] | false | スピン相関 $\langle S^z_i S^z_j \rangle$ を測定する。 |
| INITIAL_SITE | | `MEASURE[Correlations]` のとき、このサイトとの相関だけを測定する。指定しなければすべての組。 |
| MEASURE[Structure Factor] | false | 格子のすべての運動量で静的構造因子 $S(k)$ を測定する。 |
| T_START_n, T_DURATION_n | | 熱平衡化中の温度アニーリング：ブロック `n`（0 から）では、温度が `T_DURATION_n` ステップかけて `T_START_n` から次のブロックの開始温度へ（最後のブロックでは `T` へ）線形に変わる。期間の合計は `THERMALIZATION` 以下でなければならない。 |
| DISABLE_IMPROVED_ESTIMATOR | false | 通常の推定量を使う。縦磁場があるときは自動的にそうなる。 |
| FORCE_SCATTER | 0 | 散乱グラフの最小確率。フラストレートした模型のエルゴード性を助けることがある。 |
| USE_SITE_INDICES_AS_TYPES, USE_BOND_INDICES_AS_TYPES | false | すべてのサイト（ボンド）に固有の型を与え、模型の中で結合をサイト（ボンド）ごとに設定できるようにする。 |
| LOOPER_DEBUG[MODEL OUTPUT] | | シミュレーションの前に結合定数を表示する。標準出力へ、値が `cerr` なら標準エラーへ。 |

`loop` にはグリーン関数の測定はありません。`MEASURE[Green Function] = true` とするとエラーで停止します。グリーン関数には [`dirloop_sse`](../sse/#dirloop_sse) を使ってください。

## 測定

| **観測量** | **説明** |
| :--------- | :------- |
| Energy, Energy Density, Energy^2 | 全エネルギー、サイトあたりのエネルギー、その 2 乗。 |
| Specific Heat | サイトあたりの比熱。 |
| Magnetization, Magnetization Density, ^2, ^4 | 一様磁化 $M = \sum_i S^z_i$、サイトあたりの値、そのモーメント。 |
| Susceptibility | サイトあたりの一様感受率 $\beta \langle \bar{M}^2 \rangle / N$。ここで $\bar{M} = \beta^{-1} \int_0^\beta M(\tau) d\tau$ は磁化の虚時間平均。 |
| Binder Ratio of Magnetization | $\langle M^2 \rangle^2 / \langle M^4 \rangle$。 |
| Staggered Magnetization, ..., Staggered Susceptibility | 交替磁化について同様。2 部格子のみ。 |
| Generalized ... | 一般化磁化について同様（下を参照）。改良推定量のときのみ。 |
| Stiffness | 巻き付き数から求めたスピン剛性。 |
| Spin Correlations, Staggered Spin Correlations | サイトの組でラベル付けした $\langle S^z_i S^z_j \rangle$。`MEASURE[Correlations]` のとき。 |
| Spin Structure Factor | $k$ でラベル付けした $S(k) = \frac1N \sum_{ij} e^{ik(r_i - r_j)} \langle S^z_i S^z_j \rangle$。`MEASURE[Structure Factor]` のとき。 |
| Sign | 模型に負の重みがあるときの平均符号。 |
| Number of Clusters | ステップあたりのループの平均数。 |

`Susceptibility` は $\beta \langle \bar{M} \rangle^2 / N$ を差し引きません。縦磁場がある場合、連結感受率は `Susceptibility` $- \beta N \langle m \rangle^2$ です。ここで $\langle m \rangle = \langle \bar{M} \rangle / N$ は `Magnetization Density` です。

一般化された観測量はループの大きさから測定され、分散が小さくなります。「一般化」磁化は模型が好む秩序に、「一般化交替」磁化はその反対の秩序に対応するので、反強磁性体では名前が入れ替わります。

| 模型 | Generalized Susceptibility | Generalized Staggered Susceptibility |
| :-- | :-- | :-- |
| 強磁性、イジングまたはハイゼンベルグ | 一様 $zz$ | 交替 $zz$ |
| 強磁性、XY | 一様 $xx$ | 交替 $xx$ |
| 反強磁性、イジングまたはハイゼンベルグ | 交替 $zz$ | 一様 $zz$ |
| 反強磁性、XY | 交替 $xx$ | 一様 $xx$ |

ハイゼンベルグ点では $zz$ と $xx$ は等しくなります。一般化磁化と一般化相関についても同様です。

## 参考文献

`loop` で得た結果を発表するときは、[論文](../../../pubs/papers/)のページにある ALPS のリリース論文と、[実装論文とアルゴリズム論文](../../../pubs/refs/#looper)のページで `loop` に挙げられている論文を引用してください。

- [F. Alet et al., The ALPS project release 3.0: open source software for strongly correlated systems, arXiv:2610.03884 (2026).](../../../pubs/papers/)
- [S. Todo and K. Kato, Cluster algorithms for general-S quantum spin systems, Phys. Rev. Lett. 87, 047203 (2001).](../../../pubs/refs/#ref-todo2001)
- [H. G. Evertz, G. Lana and M. Marcu, Cluster algorithm for vertex models, Phys. Rev. Lett. 70, 875 (1993).](../../../pubs/refs/#ref-evertz1993)
- [B. B. Beard and U.-J. Wiese, Simulations of discrete quantum systems in continuous Euclidean time, Phys. Rev. Lett. 77, 5130 (1996).](../../../pubs/refs/#ref-beard1996)
- [H. G. Evertz, The loop algorithm, Adv. Phys. 52, 1 (2003).](../../../pubs/refs/#ref-evertz2003)

SSE 表示とレプリカ交換については次を参照してください。

- [A. W. Sandvik, Stochastic series expansion method with operator-loop update, Phys. Rev. B 59, R14157 (1999).](../../../pubs/refs/#ref-sandvik1999)
- K. Hukushima and K. Nemoto, Exchange Monte Carlo method and application to spin glass simulations, J. Phys. Soc. Jpn. 65, 1604 (1996).
