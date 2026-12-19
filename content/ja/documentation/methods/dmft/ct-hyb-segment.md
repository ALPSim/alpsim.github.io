---
title: CT-HYB セグメントソルバー
linkTitle: CT-HYB-SEGMENT
description: "ct-hyb-segment プログラム：セグメント表示による連続時間混成展開の不純物ソルバー。"
math: true
weight: 20
---

`ct-hyb-segment` は、不純物と熱浴の間の混成 $\Delta$ について展開する連続時間量子モンテカルロ法により、量子不純物問題を解きます。不純物は `FLAVORS` 個のスピン軌道をもち、密度-密度相互作用

$$H_\text{loc} = -\sum_i \mu_i n_i + \frac12 \sum_{i \ne j} U_{ij} n_i n_j$$

をもちます。各フレーバーは熱浴を表す自身の混成関数 $\Delta_i(\tau)$ をもちます。$H_\text{loc}$ はすべての $n_i$ と可換なので、配位は軌道が占有されている虚時間の区間（セグメント）の集合で表され、局所部分の重みはセグメントの長さと重なりから計算されます。このためソルバーは高速で、展開次数が小さく保たれる強結合・低温で効率的です。

ソルバーはグリーン関数 $G(\tau)$ を測定し、既定では改良推定量を用いて $G(i\omega_n)$ と自己エネルギー $\Sigma(i\omega_n)$ も測定します。ルジャンドル係数、密度-密度相関関数、セクター統計、2 粒子グリーン関数も測定でき、遅延（振動数依存）相互作用も扱えます。

密度-密度型以外の相互作用（スピンフリップやペアホッピング）や非対角の混成関数は扱えません。`ct-hyb-segment` は Hafermann、Werner、Gull が記述した実装であり、[`dmft`](../dmft) プログラムの `hybridization` ソルバーと同じコードから派生しています。

## 例

$\varepsilon = \pm 1$ にある 2 つの熱浴準位がそれぞれ $V = 0.5$ で結合したアンダーソン不純物では、

$$\Delta(\tau) = -\sum_k V_k^2 \frac{e^{-\varepsilon_k \tau}}{1 + e^{-\beta\varepsilon_k}}$$

です。次のスクリプトは両スピンの $\Delta(\tau)$ を表にし、$U = 2$、$\beta = 10$、半充填から少しずれた条件でソルバーを 30 秒間実行します。

```python
import numpy as np
import pyalps.cthyb_segment

# -1 と 1 にある 2 つの熱浴準位、それぞれ V = 0.5 で結合
beta, N = 10.0, 1000
eps, V = np.array([-1.0, 1.0]), np.array([0.5, 0.5])

# N+1 点上の Delta(tau) = -sum_k V_k^2 exp(-eps_k tau) / (1 + exp(-beta eps_k))
tau = np.linspace(0, beta, N + 1)
delta = -(V**2 * np.exp(-np.outer(tau, eps)) / (1 + np.exp(-beta * eps))).sum(axis=1)

# 各行：インデックス、フレーバー 0（上向きスピン）の Delta、フレーバー 1（下向きスピン）の Delta
np.savetxt("delta.dat", np.column_stack([np.arange(N + 1), delta, delta]),
           fmt=["%d", "%.15e", "%.15e"])

pyalps.cthyb_segment.solve({
    "BETA": beta,
    "U": 2.0,
    "MU": 0.5,                    # 半充填からの相対値：準位は -(MU + U/2) にある
    "FLAVORS": 2,
    "N": N,
    "NMATSUBARA": 50,
    "MAX_TIME": 30,
    "cthyb.DELTA": "delta.dat",
    "cthyb.N_MEAS": 10,
    "cthyb.SWEEPS": 10**9,        # MAX_TIME で停止させる
    "cthyb.THERMALIZATION": 10000,
    "cthyb.TEXT_OUTPUT": True,
    "BASENAME": "anderson",
})
```

ソルバーは使用する相互作用行列と化学ポテンシャル、読み込んだ混成関数、パラメータを表示します。結果は `anderson.out.h5` と、作業ディレクトリのテキストファイルに書き出されます。密度と、自己エネルギーの最低松原振動数での値を表示するには：

```python
import numpy as np

print(open("observables.dat").read().strip())
w, *S = np.loadtxt("Sw.dat")[0]
print(f"Sigma(i omega_0) = {S[0]:.3f} {S[1]:+.3f}i")
```

```text
n0=0.549044;
n1=0.547448;
Sigma(i omega_0) = 1.646 -0.561i
```

この模型は 6 軌道（不純物と 2 つの熱浴準位、それぞれ 2 スピン）なので厳密にも解けて、$\langle n \rangle = 0.5484$、$\Sigma(i\omega_0) = 1.646 - 0.558i$ です。モンテカルロの値は統計誤差の範囲で実行ごとに異なります。

### コマンドラインから

`ct-hyb-segment` は INI 形式のパラメータファイルを読み、コマンドライン上のパラメータがそれを上書きします。

```ini
BETA = 10
U = 2
MU = 0.5
FLAVORS = 2
N = 1000
NMATSUBARA = 50
MAX_TIME = 30
cthyb.DELTA = "delta.dat"
cthyb.N_MEAS = 10
cthyb.SWEEPS = 1000000000
cthyb.THERMALIZATION = 10000
```

```ShellSession
ct-hyb-segment parm.ini
ct-hyb-segment parm.ini MU=0
```

結果は `sim.h5` に書き出されます。`ct-hyb-segment --help` で全パラメータが、`ct-hyb-segment --citations` で引用すべき論文が表示されます。もう一つの形式 `ct-hyb-segment input.h5 output.h5` は `input.h5` の `/parameters` からパラメータを読みます。`dmft` プログラムはこの形式で呼び出します。ALPS を MPI 付きでビルドした場合、各プロセスが独自のマルコフ連鎖を走らせ、結果がまとめられます。

### DMFT 計算での使用

[`dmft`](../dmft) プログラムでは `SOLVER = ct-hyb-segment` でこのソルバーを使います。パラメータは `hybridization` ソルバーの場合と同様に（`SWEEPS`、`THERMALIZATION`、`N_MEAS`、`MU` など）与えてください。`dmft` は `MU` とスイープの意味の違いも含めてそれらを変換し、ループの相互作用行列と軌道エネルギーをソルバーに渡します。Python では、`pyalps.cthyb_segment_compat.solve` が `pyalps.cthyb` 用に書かれたパラメータを同様に変換します。また環境変数 `ALPS_CTHYB_SOLVER=ct-hyb-segment` を設定すると、`hybridization` と `dmft` のチュートリアルはこのソルバーで実行されます。

## 入力

### 混成関数

`cthyb.DELTA` は、$N + 1$ 点 $\tau_n = n\beta/N$（$n = 0, \ldots, N$）上の各フレーバーの $\Delta_i(\tau)$ を含むファイルを指定します。テキストファイルでは、各行にラベル（インデックスまたは $\tau$。使われません）とフレーバーごとの値を 1 つずつ書きます。`cthyb.DELTA_IN_HDF5 = true` のときファイルは HDF5 形式で、フレーバー順に並べた `FLAVORS`$\times(N+1)$ 個の値からなる 1 つの配列 `/Delta`、またはフレーバーごとの配列 `/Delta_i` を置きます。

$\Delta(\tau)$ はいたるところで負でなければならず、そうでなければソルバーは停止します。軌道エネルギーや二重計上項は $\Delta$ に含めず、`MU` または `MU_VECTOR` で与えてください。深い絶縁相や完全に占有された軌道などで $\Delta(\tau)$ が計算機精度程度に小さくなると、結果は雑音が大きくなります。

### 相互作用

`U_MATRIX` がない場合、ソルバーは `U`、`Uprime`、`cthyb.J` から $U_{ij}$ を作ります。フレーバーは $1\!\uparrow, 1\!\downarrow, 2\!\uparrow, 2\!\downarrow, \ldots$ の順に並べます（したがって `FLAVORS` は偶数でなければなりません）。

| フレーバーの組 | $U_{ij}$ |
| :-- | :-- |
| 同じ軌道、逆向きスピン | `U` |
| 異なる軌道、逆向きスピン | `Uprime` |
| 異なる軌道、同じ向きのスピン | `Uprime` − `cthyb.J` |

`Uprime` と `cthyb.J` の既定値は 0 です。例えば `U = 4`、`Uprime = 3.6`、`cthyb.J = 0.2`、`FLAVORS = 4` では次のようになります。

```text
0 4 3.4 3.6
4 0 3.6 3.4
3.4 3.6 0 4
3.6 3.4 4 0
```

その他の密度-密度相互作用は行列全体で与えられます。`U_MATRIX` で `FLAVORS`$\times$`FLAVORS` 行列を行ごとに書いたテキストファイルを指定するか、`UMATRIX_IN_HDF5 = true` として配列 `/Umatrix` をもつ HDF5 ファイルを指定します。

### 化学ポテンシャル

`MU` は 1 軌道の半充填から測ります。ソルバーはすべてのフレーバーに $\mu_i = $ `MU` $+ U/2$ を用いるので、2 スピンの 1 軌道では `MU = 0` が半充填です。複数軌道では半充填は $\mu_i = \frac12 \sum_j U_{ij}$ にあり、上の行列では 5.5 なので、その場合は `MU = 3.5` です。`MU` には `U` が必要です。

`MU_VECTOR` は軌道エネルギー $\mu_i$ をずらさずにそのまま与えます。フレーバーごとに 1 つの値を書いたテキストファイル、または `MU_IN_HDF5 = true` として配列 `/MUvector` をもつ HDF5 ファイルです。`U_MATRIX` と組み合わせる場合や、結晶場、二重計上項に使います。

### 遅延相互作用

`cthyb.RET_INT_K` は、2 回積分した遅延相互作用 $K(\tau)$ とその導関数 $K'(\tau)$ を $N + 1$ 点上に与えるファイルを指定します。ラベル、$K$、$K'$ の 3 列、または `cthyb.K_IN_HDF5 = true` として配列 `/Ret_int_K` と `/Ret_int_Kp` です。$K$ はすべてのフレーバーで共通で、正であり、$\tau = 0$ と $\beta$ でゼロです。ソルバーは $i \ne j$ について $U_{ij} \to U_{ij} - 2K'(0^+)$、$\mu_i \to \mu_i + K'(0^+)$ とずらし、有効な値を表示します。手法は Werner と Millis によって記述されています。

## パラメータ

### 必須

| **名前** | **説明** |
| :------- | :------- |
| BETA | 逆温度。 |
| FLAVORS | スピン軌道の数。 |
| N | 虚時間の区間の数。$\Delta$、$K$、$G(\tau)$ は $N + 1$ 点をもつ。 |
| U または U_MATRIX | 相互作用（[相互作用](#相互作用)を参照）。 |
| MU または MU_VECTOR | 化学ポテンシャル（[化学ポテンシャル](#化学ポテンシャル)を参照）。 |
| cthyb.DELTA | 混成関数のファイル。 |
| cthyb.SWEEPS | 熱平衡化後の更新回数。通常は非常に大きくして `MAX_TIME` で停止させる。 |
| cthyb.THERMALIZATION | 熱平衡化の更新回数。 |
| cthyb.N_MEAS | 測定間の更新回数。 |
| MAX_TIME | 実行時間（秒）。 |

ここでの 1 スイープは 1 回の更新です。1 スイープが `N_MEAS` 回の更新である `hybridization` ソルバーとは異なります。

### 模型と入力ファイル

| **名前** | **既定値** | **説明** |
| :------- | :--------- | :------- |
| Uprime | 0 | 異なる軌道間の相互作用。 |
| cthyb.J | 0 | 密度-密度相互作用のフント結合。 |
| UMATRIX_IN_HDF5, MU_IN_HDF5 | false | `U_MATRIX` または `MU_VECTOR` が HDF5 ファイル。 |
| cthyb.DELTA_IN_HDF5 | false | `cthyb.DELTA` が HDF5 ファイル。 |
| cthyb.RET_INT_K, cthyb.K_IN_HDF5 | | 遅延相互作用のファイルと、それが HDF5 かどうか。 |
| SEED | 42 | 乱数のシード。 |

### 測定

| **名前** | **既定値** | **説明** |
| :------- | :--------- | :------- |
| NMATSUBARA | 40 | $G(i\omega_n)$ と $\Sigma(i\omega_n)$ の松原振動数の数。 |
| cthyb.MEASURE_freq | true | $G(i\omega_n)$、$F(i\omega_n)$、$\Sigma = F/G$ を測定する。 |
| cthyb.MEASURE_legendre, cthyb.N_LEGENDRE | false, 0 | $G$ をルジャンドル係数で測定する。雑音が除かれる。 |
| cthyb.MEASURE_nn | false | 等時刻の密度-密度相関 $\langle n_i n_j \rangle$。 |
| cthyb.MEASURE_nnt, cthyb.N_nn | false, 0 | `cthyb.N_nn` + 1 点上の $\langle n_i(\tau) n_j(0) \rangle$。 |
| cthyb.MEASURE_nnw, cthyb.N_W | false, 0 | 同じものをボソン松原振動数で。 |
| cthyb.MEASURE_sector_statistics | false | 不純物の占有状態の確率。 |
| cthyb.MEASURE_g2w, cthyb.MEASURE_h2w, cthyb.N_w2, cthyb.N_W | false | フェルミオンとボソンの振動数での 2 粒子グリーン関数。 |
| cthyb.COMPUTE_VERTEX | false | 2 粒子関数からバーテックスを計算する。 |
| cthyb.N_HISTOGRAM_ORDERS | 200 | 展開次数のヒストグラムの長さ。 |
| cthyb.TEXT_OUTPUT | false | テキストファイルにも書き出す。 |
| VERBOSE | false | より多くを表示する。 |

## 出力

HDF5 出力ファイル（Python からは `BASENAME.out.h5`、コマンドラインからは `sim.h5` または指定したファイル）には次が含まれます。

| **パス** | **内容** |
| :------- | :------- |
| `/G_tau/i/mean/value` | $N + 1$ 点上の $G_i(\tau)$。端点は $-(1 - n_i)$ と $-n_i$。 |
| `/G_omega/i/mean/value`, `/S_omega/i/mean/value`, `/F_omega/i/mean/value` | $G_i(i\omega_n)$、$\Sigma_i(i\omega_n)$、$F_i(i\omega_n)$ の実部と虚部。 |
| `/G_l_tau`, `/G_l_omega`, `/S_l_omega`, ... | `cthyb.MEASURE_legendre` のとき、ルジャンドル係数から求めた同じ量。 |
| `/simulation/results/` | 誤差棒付きのモンテカルロ観測量：`density_i`、`order_i`、`Sign`、`g_i` など。 |

`cthyb.MEASURE_freq`（既定）のとき、テキストファイル `Gw.dat`、`Fw.dat`、`Sw.dat` が常に書き出されます。各行は 1 つの振動数に対応し、$\omega_n$ に続いて各フレーバーの実部と虚部が並びます。`cthyb.TEXT_OUTPUT` のとき、ソルバーはさらに `Gt.dat`（$G(\tau)$）、`observables.dat`（密度）、`orders.dat`（展開次数のヒストグラム）、`simulation.dat`（符号、フレーバーごとの平均展開次数、採択率）と、その他の測定のテキストファイルを書き出します。

## 確認事項

- **符号**（結果の `Sign`、`simulation.dat` の "average sign"）は、対角の混成関数と密度-密度相互作用では 1 です。
- **展開次数**が計算コストを決めます。$\beta$ と混成とともに増え、$U$ とともに減ります。`N_HISTOGRAM_ORDERS` は現れる最大の次数より大きくなければなりません。
- **$\Sigma(i\omega_n)$ は高振動数で雑音が大きくなります。** 改良推定量を使っても同様です。DMFT ループでは、その裾を高振動数展開で置き換えるか、ルジャンドル測定を使ってください。
- **誤差棒。** `/simulation/results` の `density_i` と $G(\tau)$ の誤差棒が、調べる効果に比べて小さくなるまで十分長く実行してください。

## 引用

混成展開については Werner らの論文を、レビューとして Gull らの論文を、実装については Hafermann、Werner、Gull の論文を引用してください。`ct-hyb-segment --citations` で全一覧が表示されます。一覧は[引用のページ](../../../pubs/refs/)にもあります。

## 参考文献

- P. Werner, A. Comanac, L. de' Medici, M. Troyer and A. J. Millis, Continuous-time solver for quantum impurity models, Phys. Rev. Lett. 97, 076405 (2006).
- P. Werner and A. J. Millis, Hybridization expansion impurity solver: General formulation and application to Kondo lattice and two-orbital models, Phys. Rev. B 74, 155107 (2006).
- P. Werner and A. J. Millis, Dynamical screening in correlated electron materials, Phys. Rev. Lett. 104, 146401 (2010).
- E. Gull, A. J. Millis, A. I. Lichtenstein, A. N. Rubtsov, M. Troyer and P. Werner, Continuous-time Monte Carlo methods for quantum impurity models, Rev. Mod. Phys. 83, 349 (2011).
- H. Hafermann, P. Werner and E. Gull, Efficient implementation of the continuous-time hybridization expansion quantum impurity solver, Comput. Phys. Commun. 184, 1280 (2013).
