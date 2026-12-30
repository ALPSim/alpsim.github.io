---
title: 最大エントロピー法による解析接続
linkTitle: MaxEnt
description: "maxent プログラム：最大エントロピー法により、虚時間または松原振動数のデータから実振動数のスペクトルを求める。"
math: true
weight: 6
---

量子モンテカルロ計算や DMFT 計算で得られるグリーン関数は、虚時間 $G(\tau)$ または松原振動数 $G(i\omega_n)$ 上のものです。実験で測定されるのは実軸上のスペクトル関数 $A(\omega)$ です。両者は次の関係で結ばれています。

$$G(\tau) = -\int d\omega \, \frac{e^{-\tau\omega}}{1 + e^{-\beta\omega}} \, A(\omega), \qquad G(i\omega_n) = \int d\omega \, \frac{A(\omega)}{i\omega_n - \omega}.$$

この関係の逆変換は不良設定問題です。核の特異値のうちデータの雑音を上回るものはわずかしかなく、誤差棒の範囲内でデータに合うスペクトルが多数存在します。最大エントロピー法（MaxEnt）はその中で最も確からしいものを選びます。与えられた $\alpha$ に対して、次を最小化します。

$$Q[A] = \tfrac12 \chi^2[A] - \alpha S[A], \qquad S[A] = \int d\omega \left[ A(\omega) - D(\omega) - A(\omega) \ln \frac{A(\omega)}{D(\omega)} \right]$$

ここで $\chi^2$ はデータとのずれを誤差棒を単位として測り、エントロピー $S$ はデフォルトモデル $D(\omega)$（データがない場合に期待されるスペクトル）からのずれを測ります。$A$ は正に保たれ、データが何も語らないところでは $D$ に近づきます。$\alpha$ が大きいと $A$ は $D$ に近くなり、$\alpha$ が小さいとデータに、そしてその雑音にも、より密に合わせます。

## `maxent` プログラム

`maxent` は Bryan のアルゴリズムに従います。核の特異ベクトルが張る空間で計算し、対数グリッド上の各 $\alpha$ について $Q$ を最小化し、各 $\alpha$ の事後確率 $P(\alpha \mid G)$ を求めます。これらから 3 つのスペクトルを出力します。

| スペクトル | $\alpha$ の選び方 |
| :-- | :-- |
| `average` | $P(\alpha \mid G)$ で重み付けした $\alpha$ についての平均（Bryan の方法）。通常はこれを使います。 |
| `maximum` | $P(\alpha \mid G)$ が最大となる $\alpha$（"classic" MaxEnt）。 |
| `chi` | $\chi^2$ がデータ点数に最も近くなる $\alpha$（"historic" MaxEnt）。 |

虚時間、松原振動数、ルジャンドル係数のいずれで与えられたフェルミオンおよびボソンの関数も扱え、独立な誤差棒でも完全な共分散行列でも受け付けます。`maxent` は pip の `pyalps` パッケージに、プログラムとして、また Python 関数 `pyalps.maxent.AnalyticContinuation` として含まれています。実装は Levy、LeBlanc、Gull によるもの（CQMP/Maxent）を ALPS に適合させたものです。

## 例

次のスクリプトは、既知のスペクトル（$\omega = \pm 2$ にある 2 つのガウス型ピーク）からテストデータを作り、$10^{-4}$ の雑音を加えて解析接続します。

```python
import numpy as np
import pyalps.maxent

# テスト用スペクトル：omega = -2 と 2 にある重み 1/2 ずつの 2 つのガウス型ピーク
beta, ndat, sigma = 10.0, 101, 1e-4
omega = np.linspace(-8, 8, 4001)
A = (np.exp(-(omega + 2)**2 / 0.32) + np.exp(-(omega - 2)**2 / 0.32)) / (2 * np.sqrt(0.32 * np.pi))

# 0 から beta までの NDAT 点の一様グリッド上の G(tau) に、ガウス雑音を加える
tau = np.linspace(0, beta, ndat)
K = -np.exp(-np.outer(tau, omega)) / (1 + np.exp(-beta * omega))
G = K @ A * (omega[1] - omega[0])
G += sigma * np.random.default_rng(1).standard_normal(ndat)

# 各行：インデックス、値、誤差
np.savetxt("G_tau.dat", np.column_stack([np.arange(ndat), G, np.full(ndat, sigma)]),
           fmt=["%d", "%.12e", "%.12e"])

pyalps.maxent.AnalyticContinuation({
    "BETA": beta,
    "NDAT": ndat,
    "DATA": "G_tau.dat",
    "OMEGA_MAX": 6.0,
    "NFREQ": 400,
    "TEXT_OUTPUT": True,
    "BASENAME": "twopeaks",
})
```

残りは既定値が受け持ちます：虚時間のデータ（`DATASPACE = time`）、フェルミオンの核、平坦なデフォルトモデル、そして `-OMEGA_MAX` から `OMEGA_MAX` までの `NFREQ` 個の振動数からなる線形グリッドです。`maxent` は核の特異値を表示し、各 $\alpha$ について $Q$ の値と $A$ のノルムを表示します。結果は `twopeaks.out.h5` に、`TEXT_OUTPUT` を指定するとテキストファイルにも書き出されます。平均スペクトルのピークを求めるには：

```python
import numpy as np

omega, A, default = np.loadtxt("twopeaks.avspec.dat", unpack=True)
for side in (omega < 0, omega > 0):
    i = np.argmax(np.where(side, A, 0))
    print(f"peak at omega = {omega[i]:.2f}, A = {A[i]:.3f}")
print(f"weight: {np.sum(A) * (omega[1] - omega[0]):.4f}")
```

```text
peak at omega = -1.97, A = 0.514
peak at omega = 1.97, A = 0.506
weight: 1.0001
```

厳密なピークは $\pm 2$ にあり、高さは $0.499$ です。誤差棒が大きいほどピークは広く低くなります。MaxEnt はデータが裏付けない構造を分解しません。

### コマンドラインから

`maxent` プログラムは HDF5 ファイルのグループ `/parameters` からパラメータを読みます。`h5py` を使うと：

```python
import h5py
import numpy as np

parms = {"BETA": 10.0, "NDAT": 101, "DATA": "G_tau.dat",
         "OMEGA_MAX": 6.0, "NFREQ": 400, "TEXT_OUTPUT": 1, "BASENAME": "twopeaks"}
with h5py.File("twopeaks.in.h5", "w") as f:
    for name, value in parms.items():
        # ALPS と同じく整数は 32 ビットで保存する
        f["/parameters/" + name] = np.int32(value) if isinstance(value, int) else value
```

```ShellSession
maxent twopeaks.in.h5
```

Python 関数と同じ結果が得られます。`BASENAME` を指定してください。出力は `BASENAME.out.h5` に書き出されます。`maxent --citations` で引用すべき論文が表示されます。

## 入力データ

`NDAT` 個のデータ点は、次の 3 つのいずれかの方法で読み込まれます。

- **テキストファイル**（`DATA = ファイル`）：1 点につき 1 行、`インデックス 値 誤差`。インデックスは 0 から `NDAT - 1` までの整数です。行の順序は任意です。共分散行列がある場合は、`COVARIANCE_MATRIX` で指定する別のファイルに `i j 値` の行で書きます。
- **HDF5 ファイル**（`DATA = ファイル`、`DATA_IN_HDF5 = true`）：値はデータセット `/Data`、誤差は `/Error` に置きます。`COVARIANCE_MATRIX` を（値は何でもよいので）指定すると、代わりに共分散行列を `/Covariance` から、行優先の `NDAT`×`NDAT` 個の値として読みます。
- **パラメータ**（`DATA` なし）：`X_0`、`X_1`、... と `SIGMA_0`、`SIGMA_1`、...。ALPS 3.1.0 は $i \ge 1$ の `X_i` と `SIGMA_i` を "never referenced"（一度も参照されない）パラメータとして表示しますが、実際には使っています。

`DATASPACE`、`KERNEL`、`PARTICLE_HOLE_SYMMETRY` でデータの種類を指定します。

| `DATASPACE` | `KERNEL` | データ点 `i` |
| :-- | :-- | :-- |
| `time` | `fermionic` | $G(\tau_i)$。$G(\tau) = -\int d\omega\, e^{-\tau\omega} A(\omega) / (1 + e^{-\beta\omega})$ なので $G(0) + G(\beta) = -1$。 |
| `time` | `bosonic` | $\chi(\tau_i) = \int d\omega\, \frac{\omega}{2} \frac{e^{-\tau\omega} + e^{-(\beta-\tau)\omega}}{1 - e^{-\beta\omega}} A(\omega)$。ここで $A(\omega) = \mathrm{Im}\,\chi(\omega)/(\pi\omega)$。 |
| `time` | `tzero` | 絶対零度の $G(\tau_i)$。核は $-e^{-\tau\omega}$。`OMEGA_MIN = 0` とともに使います。 |
| `frequency` | `fermionic` | `PARTICLE_HOLE_SYMMETRY = true` のとき $\mathrm{Im}\, G(i\omega_i)$、$\omega_i = (2i+1)\pi/\beta$。それ以外では行 $2n$ と $2n+1$ が $\mathrm{Re}$ と $\mathrm{Im}\, G(i\omega_n)$ で、`NDAT` は振動数の数の 2 倍です。 |
| `frequency` | `bosonic` | $-\chi(i\Omega_n)$、$\Omega_n = 2n\pi/\beta$ について同様です。ただし `PARTICLE_HOLE_SYMMETRY = true` のときデータは実部です。符号に注意してください。振動数グリッドが $\omega = 0$ を含んではいけません。線形グリッドで偶数の `NFREQ` を使ってください。 |
| `frequency` | `anomalous` | 異常（南部表示の非対角）グリーン関数について同様です。ただし `PARTICLE_HOLE_SYMMETRY = true` のときデータは実部です。 |
| `legendre` | `fermionic` | ルジャンドル係数 $G_l = \sqrt{2l+1} \int_0^\beta d\tau\, P_l(2\tau/\beta - 1)\, G(\tau)$、$l = i$。 |

虚時間の点は、パラメータ `TAU_0`、`TAU_1`、... で与えない限り一様で、$\tau_i = i\beta/(N_\text{dat} - 1)$ です。ボソンと異常の核では、`maxent` は $\pi\omega A(\omega)$ も出力します。ボソンの関数ではこれは $\mathrm{Im}\,\chi(\omega)$ です。

データは `NORM` で割られ、スペクトルの積分は `NORM` になります。グリーン関数ではノルムは 1 です。自己エネルギーの場合は、定数部分 $\Sigma_\infty$ を差し引き、`SELF = true` とし、`NORM` を高振動数の係数 $\Sigma(i\omega_n) - \Sigma_\infty \approx \Sigma_1 / i\omega_n$ に設定します。このとき `maxent` は $\mathrm{Im}\,\Sigma(\omega)$ も出力します。

## パラメータ

### データ

| **名前** | **既定値** | **説明** |
| :------- | :--------- | :------- |
| BETA | | 逆温度。代わりに `T` を与えてもよい。 |
| NDAT | | データ点の数（4 以上）。 |
| DATA | | データファイル。ない場合は `X_i` と `SIGMA_i` からデータを読む。 |
| DATA_IN_HDF5 | false | データファイルが HDF5 形式。 |
| COVARIANCE_MATRIX | | 共分散行列のファイル。HDF5 データの場合は、`/Covariance` を読むために任意の値を与える。 |
| CM_EIGENVALUE_CUTOFF | 1e-10 | これより小さい固有値をもつ共分散行列の方向は捨てる。 |
| DATASPACE | time | `time`、`frequency` または `legendre`。 |
| KERNEL | fermionic | `fermionic`、`bosonic`、`anomalous`（振動数のみ）または `tzero`（時間のみ）。 |
| PARTICLE_HOLE_SYMMETRY | false | 振動数データが一方の部分のみ。`fermionic` では虚部、`bosonic` と `anomalous` では実部。 |
| NORM | 1 | スペクトルの規格化。 |
| SELF | false | データが自己エネルギー。 |
| ENFORCE_NORMALIZATION, SIGMA_NORMALIZATION | false | 最後のデータ点を、与えた誤差をもつ規格化条件で置き換える。 |

### 実振動数グリッドとデフォルトモデル

| **名前** | **既定値** | **説明** |
| :------- | :--------- | :------- |
| OMEGA_MAX | 10 | 振動数範囲の上端。 |
| OMEGA_MIN | -OMEGA_MAX | 振動数範囲の下端。 |
| NFREQ | 1000 | 実振動数の数。 |
| FREQUENCY_GRID | linear | `linear`、`lorentzian` または `half lorentzian`（0 付近で密、`CUT` を使用、既定値 0.01）、`quadratic`（`SPREAD` を使用、既定値 4）または `log`（`LOG_MIN` を使用、既定値 $10^{-4}$）。 |
| DEFAULT_MODEL | flat | 下の表を参照。 |

| `DEFAULT_MODEL` | $D(\omega)$ | パラメータ |
| :-- | :-- | :-- |
| `flat` | 定数 | |
| `gaussian` | 0 を中心とするガウス関数 | `SIGMA` |
| `shifted gaussian` | `SHIFT` を中心とするガウス関数 | `SIGMA`, `SHIFT` |
| `double gaussian` | $\pm$`SHIFT` にあるガウス関数 | `SIGMA`, `SHIFT` |
| `two gaussians` | 重み `NORM1` と 1 − `NORM1` のガウス関数 | `SIGMA1`, `SIGMA2`, `SHIFT1`, `SHIFT2`, `NORM1` |
| `lorentzian`, `shifted lorentzian`, `double lorentzian` | ガウス関数の場合と同様 | `GAMMA`, `SHIFT` |
| `two lorentzians` | 等しい重みの 2 つのローレンツ関数 | `GAMMA1`, `GAMMA2`, `SHIFT1`, `SHIFT2` |
| `linear rise exp decay`, `quadratic rise exp decay` | $\omega \ge 0$ で $\omega e^{-\lambda\omega}$、$\omega^2 e^{-\lambda\omega}$ | `LAMBDA` |
| ファイル名 | 表で与える：`omega 値` の行を線形補間 | |

`maxent` はデフォルトモデルを振動数範囲上で規格化するので、表で与えるモデルは規格化されていなくてもかまいません。

### フィットと出力

| **名前** | **既定値** | **説明** |
| :------- | :--------- | :------- |
| ALPHA_MIN, ALPHA_MAX | 0.01, 20 | $\alpha$ の範囲。 |
| N_ALPHA | 60 | 対数グリッド上の $\alpha$ の数。 |
| MAX_IT | 1000 | 各 $\alpha$ での最小化の最大反復回数。 |
| BASENAME | | 出力名。結果は `BASENAME.out.h5` に書き出される。Python 関数では、与えない場合 `results` になる。 |
| TEXT_OUTPUT | false | テキストファイルにも書き出す。 |
| BACKCONTINUE | false | スペクトルを入力の空間へ逆変換し、データと比較できるようにする。共分散行列とは併用できない。 |
| GENERATE_ERR, SEED | false, 42 | スペクトルの誤差のブートストラップ推定。`BASENAME.booterr.dat` に書き出す。 |
| VERBOSE | false | 各段階についてより詳しく表示する。 |

## 出力

`BASENAME.out.h5` には次が含まれます。

| **パス** | **内容** |
| :------- | :------- |
| `/spectrum/omega` | 実振動数。 |
| `/spectrum/average`, `/spectrum/maximum`, `/spectrum/chi` | 3 つのスペクトル $A(\omega)$。 |
| `/spectrum/variance` | $\alpha$ についての $A(\omega)$ の分散。 |
| `/alpha/values`, `/alpha/probability` | $\alpha$ のグリッドと $P(\alpha \mid G)$。 |
| `/spectrum/bosonic/...`, `/spectrum/anomalous/...` | ボソンと異常の核に対する $\pi\omega A(\omega)$。 |

`TEXT_OUTPUT = true` のとき、`BASENAME.avspec.dat`、`.maxspec.dat`、`.chispec.dat` には $\omega$、$A(\omega)$、$D(\omega)$ が、`.prob.dat` と `.chi2.dat` には $\alpha$ に対する $P(\alpha \mid G)$ と $\chi^2$ が、`.spex.dat` には各 $\alpha$ のスペクトルが、`.fits.dat` にはフィットとデータが（どちらも誤差棒で割って）並べて書き出されます。`SELF = true` のとき、`maxent` は `TEXT_OUTPUT` がなくても `.avspec_self.dat`、`.maxspec_self.dat`、`.chispec_self.dat` に $\mathrm{Im}\,\Sigma(\omega) = -\pi A(\omega)$ を書き出します。

スペクトルは振動数ビンの中心での密度です。`maxent` は常にビンの幅を作業ディレクトリの `deltaOmega.dat` に `インデックス 幅 重み` の行で書き出します。重みはデフォルトモデルと幅の積を、和が 1 になるよう規格化したものです。非線形グリッド上でスペクトルを積分するには、$A$ にこの幅を掛けて和をとります。

## 信頼できるスペクトルを得るために

- **誤差棒が重要です。** $\chi^2$ は誤差棒を単位として測られるので、誤差棒が小さすぎると偽のピークが現れ、大きすぎると実際の構造が消えます。異なる $\tau$ のモンテカルロデータは相関しています。対角成分の誤差だけでなく、ビニングやジャックナイフで求めた共分散行列を渡してください。
- **$P(\alpha \mid G)$ を確認してください。** その最大値は `ALPHA_MIN` から `ALPHA_MAX` までの範囲の十分内側にあるべきです。端にある場合は範囲を広げてください。
- **デフォルトモデルを変えてみてください。** 平坦なデフォルトモデルとガウス型のデフォルトモデルで変わらない構造はデータに裏付けられています。変わる構造はそうではありません。
- **スペクトル全体を覆ってください。** `OMEGA_MAX` はバンド幅より十分大きくなければなりません。範囲外のスペクトル重みは範囲内に押し込まれます。

## 参考文献

`maxent` で得た結果を発表するときは、[論文](../../pubs/papers/)のページにある ALPS のリリース論文と、[実装論文とアルゴリズム論文](../../pubs/refs/#maxent)のページで `maxent` に挙げられている論文を引用してください。

- R. K. Bryan, Maximum entropy analysis of oversampled data problems, Eur. Biophys. J. 18, 165 (1990).
- M. Jarrell and J. E. Gubernatis, Bayesian inference and the analytic continuation of imaginary-time quantum Monte Carlo data, Phys. Rep. 269, 133 (1996).
- R. Levy, J. P. F. LeBlanc and E. Gull, Implementation of the maximum entropy method for analytic continuation, Comput. Phys. Commun. 215, 149 (2017).
