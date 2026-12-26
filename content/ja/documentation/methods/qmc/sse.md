---
title: 確率級数展開 (SSE)
description: "確率級数展開と dirloop_sse プログラム：スピン模型とボソン模型のための有向ループ量子モンテカルロ法。"
math: true
weight: 4
aliases:
  - /documentation/methods/qmc/sse_old/
---

確率級数展開 (SSE) 法は、量子系の分配関数 $Z$ をハミルトニアンのべき級数に展開する有限温度の QMC 手法です。もともとはハイゼンベルクモデルに適用されました [^Sandvik99] が、ボース・ハバードモデルなど他の量子モデルにも容易に拡張できます。

量子モデルの分配関数は次で与えられます。

$$
Z = \text{Tr}(e^{-\beta \mathcal{H}}),
$$

ここで $\beta = 1/(k_B T)$ は逆温度、$\mathcal{H}$ はハミルトニアンです。SSE の鍵となるアイデアは、指数演算子 $e^{-\beta \mathcal{H}}$ をテイラー級数として表すことです。

$$
e^{-\beta \mathcal{H}} = \sum_{n=0}^\infty \frac{(-\beta)^n}{n!} \mathcal{H}^n.
$$

基底状態の完全系 $\{|\alpha\rangle\}$ を挿入すると、分配関数は次のように書き直せます。

$$
Z = \sum_{\alpha} \sum_{n=0}^\infty \frac{(-\beta)^n}{n!} \langle \alpha | \mathcal{H}^n | \alpha \rangle.
$$

温度に応じて、シミュレーション中の SSE の展開次数はある有限の次数 $N$ を超えることはありません。そこで SSE 法では、この展開級数を次数 $N$ で打ち切り、各項を確率的にサンプリングします。ハミルトニアン $\mathcal{H}$ は通常、ハイゼンベルクモデルのボンド演算子のような、基本的な相互作用項 $H_{i,j}$ の和に分解されます。

$$
\mathcal{H} = -\sum_{i,j} H_{i,j}.
$$

各項 $H_{i,j}$ はサイトの対に作用し、適切な基底で表現できます。SSE アルゴリズムは、これらの演算子の列からなる配置をサンプリングします。

ハイゼンベルクモデルの場合、ボンド演算子 $H_{i,j}$ は次のように表せます。

$$
H_{i,j} = J \left( S_i^z S_j^z + \frac{1}{2} (S_i^+ S_j^- + S_i^- S_j^+) \right),
$$

ここで $S_i^z$ はスピン演算子の $z$ 成分、$S_i^+$ と $S_i^-$ はそれぞれスピンの上昇演算子と下降演算子です。第 1 項 $S_i^z S_j^z$ は相互作用の**対角部分**を、第 2 項 $\frac{1}{2} (S_i^+ S_j^- + S_i^- S_j^+)$ は**非対角部分**を表します。

### 対角行列要素と非対角行列要素

#### ハイゼンベルクモデル
SSE の枠組みでは、ハイゼンベルクハミルトニアンは対角演算子と非対角演算子で表されます。ある基底状態 $|\alpha\rangle$ に対して、ボンド演算子 $H_{i,j}$ の行列要素は次のようになります。

1. **対角行列要素**：
   これらは $S_i^z S_j^z$ 項に対応し、次で与えられます。
   $$
   \langle \alpha | S_i^z S_j^z | \alpha \rangle = S_i^z S_j^z,
   $$
   ここで $S_i^z$ と $S_j^z$ は状態 $|\alpha\rangle$ におけるスピンの $z$ 成分です。

2. **非対角行列要素**：
   これらはスピン反転項 $S_i^+ S_j^-$ と $S_i^- S_j^+$ に対応します。状態 $|\alpha\rangle$ に対して、非対角行列要素は
   $$
   \langle \alpha | S_i^+ S_j^- | \alpha^{\prime} \rangle = \frac{1}{2} \delta_{\alpha, \alpha^{\prime} \text{ with } S_i^+ S_j^-},
   $$
   および
   $$
   \langle \alpha | S_i^- S_j^+ | \alpha^{\prime} \rangle = \frac{1}{2} \delta_{\alpha, \alpha' \text{ with } S_i^- S_j^+},
   $$
   となります。ここで $\alpha^{\prime}$ は、$\alpha$ においてサイト $i$ と $j$ のスピンを反転して得られる状態です。
   
#### ボース・ハバードモデル
ボース・ハバードモデルは、オンサイト相互作用と最近接ホッピングを持つ格子上のボソンを記述します。ハミルトニアンは次で与えられます。

$$
H = -t \sum_{\langle i,j \rangle} (b_i^\dagger b_j + \text{h.c.}) + \frac{U}{2} \sum_i n_i (n_i - 1) - \mu \sum_i n_i,
$$

ここで、
- $t$ はホッピング振幅、
- $U$ はオンサイト相互作用の強さ、
- $\mu$ は化学ポテンシャル、
- $b_i^\dagger$ と $b_i$ はサイト $i$ におけるボソンの生成・消滅演算子、
- $n_i = b_i^\dagger b_i$ は数演算子、
- $\langle i,j \rangle$ は最近接対を表します。

ボース・ハバードハミルトニアン $\mathcal{H}$ は、ボンド演算子 $H_{i,j}$（ホッピング）と $H_i$（オンサイト相互作用）の集合に分解されます。
$$
H = -\sum_b H_b,
$$
ここで $b$ はボンドまたはサイトのラベルです。ボース・ハバードモデルの場合は次のようになります。
- ホッピング項：$H_{i,j} = t (b_i^\dagger b_j + b_j^\dagger b_i)$、
- オンサイト項：$H_i = \frac{U}{2} n_i (n_i - 1) - \mu n_i$。

### 基底状態の挿入

SSE 法では、分配関数は基底状態 $|\alpha\rangle$ と演算子列によって展開されます。SSE 展開における典型的な配置は次のもので構成されます。

1. 基底状態 $|\alpha_0\rangle$（初期状態）。
2. その状態に作用する演算子 $H_{i,j}$ の列。

すると分配関数は次のように書けます。

$$
Z = \sum_{\alpha_0} \sum_{n=0}^N \frac{(-\beta)^n}{n!} \sum_{\{H_{i,j}\}} \langle \alpha_0 | H_{i_1,j_1} H_{i_2,j_2} \cdots H_{i_n,j_n} | \alpha_0 \rangle,
$$

ここで $N$ は展開次数のカットオフ、$\{H_{i,j}\}$ は $n$ 個の演算子の列を表します。演算子の行列要素は基底状態で評価され、演算子列は最終状態が初期状態 $|\alpha_0\rangle$ に一致するという条件を満たさなければなりません。

### SSE アルゴリズムの手順

1. **初期化**：初期状態 $|\alpha\rangle$ と空の演算子列から始めます。
2. **演算子の挿入**：対角演算子 $H_{i,j}$ を列に挿入または列から削除することを提案し、それに応じて状態 $|\alpha\rangle$ を更新します。
3. **対角更新**：演算子列がハミルトニアンおよび基底状態と整合していることを保証します。
4. **ループ更新**：サンプリング効率を向上させるために非局所的な更新を行います。多くの場合、スピンやその他のボソンモデルに合わせたクラスターアルゴリズムやループアルゴリズムが用いられます [^Syljuasen02] [^pollet04] [^Alet05]。
5. **測定**：サンプリングした配置について平均をとることで、エネルギー、磁化、相関関数などの物理量を計算します。

SSE 法は、特定の幾何構造（例えば二部格子）では符号問題を回避でき、低温領域と高温領域の両方で効率的なサンプリングが可能なため、ハイゼンベルクモデルに対して特に有利です。量子相転移、スピンダイナミクス、ボソン系など、幅広い現象の研究に適用され、成功を収めてきました。


## `dirloop_sse` プログラム {#dirloop_sse}

`dirloop_sse` は、有向ループ更新 [^Syljuasen02] を Alet、Wessel、Troyer による一般化された形 [^Alet05] で用いた SSE の実装で、格子ライブラリの任意の格子上の次の模型を扱います。

- 任意のスピン $S$ をもつ量子スピン模型。交換異方性、一イオン異方性、縦磁場を含められます。
- ボース・ハバード模型などのソフトコアボソン模型。占有数には上限 `Nmax` を設けます。

横磁場のような非対角のサイト項（"Offdiagonal site terms are not implemented in this SSE code" と表示して停止します）や、ペアホッピングのように量子数を 2 以上変えるボンド項は扱えません。それらや、SSE 表示でのループクラスター更新には、`ALGORITHM = "loop; sse"` として [`loop`](../loop/) を使ってください。フラストレートした磁性体など負符号問題のある模型も実行できますが、低温では結果が信頼できなくなります。

### 例

$T = 0.5$ での 6 サイトのボース・ハバード鎖：

```python
import pyalps

parms = [{
    "LATTICE": "chain lattice",
    "L": 6,
    "MODEL": "boson Hubbard",
    "Nmax": 2,
    "t": 1,
    "U": 4,
    "mu": 1,
    "T": 0.5,
    "SWEEPS": 100000,
    "THERMALIZATION": 5000,
}]

input_file = pyalps.writeInputFiles("bh", parms)
pyalps.runApplication("dirloop_sse", input_file)

data = pyalps.loadMeasurements(pyalps.getResultFiles(prefix="bh"),
                               ["Energy Density", "Density"])
for d in data[0]:
    v = d.y[0]
    print(f"{d.props['observable']:15s} {v.mean:.5f} +/- {v.error:.5f}")
```

```text
Energy Density  -1.82453 +/- 0.00239
Density         0.97249 +/- 0.00049
```

同じ模型の厳密対角化では $-1.82433$ と $0.97347$ です。モンテカルロの値は誤差棒の範囲で実行ごとに変わります。コマンドラインからは、パラメータをファイルに書き、`parameter2xml` で変換して、他の QMC プログラムと同様に `.in.xml` ファイルに対して `dirloop_sse` を実行します。`dirloop_sse --citations` で引用すべき論文が表示されます。

### パラメータ

格子、模型とそのパラメータ（[共通パラメータ](../../../intro/parameters/)を参照）に加えて：

| **名前** | **既定値** | **説明** |
| :------- | :--------- | :------- |
| T | | 温度。代わりに `BETA` を与えてもよい。 |
| SWEEPS | | 熱平衡化後のモンテカルロスイープ数。 |
| THERMALIZATION | SWEEPS/10 | 熱平衡化のスイープ数。 |
| SKIP | 1 | 測定間のスイープ数。 |
| NUMBER_OF_WORMS_PER_SWEEP | 自動調整 | スイープあたりの有向ループの数。既定では熱平衡化中に決めて表示する。値を与えると固定される。 |
| EPSILON | 0 | すべての相互作用の対角エネルギーに加える定数。小さな正の値（例えばスピン $S$ に対して $S/2$）は、実行時間と引き換えに跳ね返り確率を下げる。フラストレートした模型では、値によってはアルゴリズムが非エルゴード的になる。 |
| WHICH_LOOP_TYPE | `minbounce` | 頂点での散乱確率：`minbounce`（Alet、Wessel、Troyer）、`heatbath`（Sandvik）、`locopt`（Pollet ら）。 |
| NO_WORMWEIGHT | false | ワームの行列要素を、現在の配位での値の代わりに 1 とする。 |
| INITIAL_CUTOFF | 10 | 演算子列の初期長。展開次数がこれに近づくと、熱平衡化中でもその後でも伸びる。 |
| WORM_ABORT | 0 | 0 でなければ、演算子列の長さの `WORM_ABORT` 倍より長いループは破棄される。グリーン関数の測定は無効になる。 |
| RESTRICT_MEASUREMENTS[N], RESTRICT_MEASUREMENTS[Sz] | | この粒子数または磁化をもつ配位でのみ測定する。シミュレーションは大正準のままなので、それらがサンプルされるよう `mu` や `h` を調整する。 |
| MEASURE[Green Function] | false | ループから等時刻グリーン関数 $\langle b^\dagger_i b_j \rangle$（または $\langle S^+_i S^-_j \rangle$）を、すべての距離について、または `INITIAL_SITE` を与えればそこから測定する。 |
| MEASURE[Correlations], MEASURE[Structure Factor], MEASURE[Local Density], ... | false | ALPS の QMC プログラムに共通のその他の測定と、[カスタム測定](../../../intro/measuredef/)。 |

### 測定

| **観測量** | **説明** |
| :--------- | :------- |
| Energy, Energy Density | 全エネルギーとサイトあたりのエネルギー。 |
| Kinetic Energy, Kinetic Energy Density | エネルギーの非対角部分。 |
| Stiffness | 巻き付き数から求めた剛性（ボソンでは超流動密度）。 |
| n, n^2, n^3 | 展開の演算子数のモーメント。 |
| Magnetization, Magnetization Density, \|Magnetization\|, ^2, ^4 | スピン模型：一様磁化の $z$ 成分とそのモーメント。 |
| Susceptibility | スピン模型：サイトあたりの一様感受率 $\beta \langle M^2 \rangle / N$。`loop` と同様、$\langle M \rangle^2$ は差し引かない。 |
| Staggered Magnetization, ... | 2 部格子上のスピン模型：交替磁化について同様。 |
| Density, Density^2 | ボソン模型：粒子密度とその 2 乗。 |
| Checkerboard Charge Order, ^2, ^4 | 2 部格子上のボソン模型：交替密度。 |
| Green's Function | `MEASURE[Green Function]` のとき。 |

## 参考文献

`dirloop_sse` で得た結果を発表するときは、[論文](../../../pubs/papers/)のページにある ALPS のリリース論文と、[実装論文とアルゴリズム論文](../../../pubs/refs/#dirloop_sse)のページで `dirloop_sse` に挙げられている論文を引用してください。本文で引用した論文は次のとおりです。

[^Sandvik99]: Sandvik, A. W., "Stochastic Series Expansion Method with Operator-Loop Update", *Physical Review B*, 59, R14157-R14160 (1999).
[^Syljuasen02]: Syljuåsen, O. F. and Sandvik, A. W., "Quantum Monte Carlo with Directed Loops", *Physical Review E*, 66, 046701 (2002).
[^pollet04]: Pollet, L., et al., "Optimal Monte Carlo Updating", *Physical Review E*, 70, 056705 (2004).
[^Alet05]: Alet, F., et al., "Generalized Directed Loop Method for Quantum Monte Carlo Simulations", *Physical Review E*, 71, 036706 (2005).
