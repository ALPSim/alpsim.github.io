---
title: 双対フェルミオン（OpenDF）
linkTitle: OpenDF
description: "opendf プログラム：ラダー双対フェルミオン近似による、ハバード模型の運動量に依存する自己エネルギーと感受率。"
math: true
weight: 30
---

`opendf` は、ハバード模型の 1 サイト DMFT の解に運動量依存性を加えます。DMFT の自己エネルギー $\Sigma(i\omega_n)$ は、すべての運動量で同じです。`opendf` は、この解と DMFT の不純物の 2 粒子バーテックスから、$\Sigma(\mathbf k, i\omega_n)$、$G(\mathbf k, i\omega_n)$、および静的・動的なスピン感受率と電荷感受率 $\chi(\mathbf q, i\Omega_m)$ を、たとえば $32\times32$ 個の運動量で計算します。

用いる手法はラダー双対フェルミオン近似（ladder dual fermion approximation）です。格子と DMFT の不純物との違いを、新しい（「双対」）フェルミオンで表します。双対フェルミオンは、不純物の完全なバーテックスを通じて相互作用します。そのラダー図形は粒子正孔対の繰り返し散乱を表し、スピンや電荷のゆらぎはこのようにして生じ、電子に影響を返します。

**適している場合**

- DMFT を超える空間相関が必要で、その長さが [DCA](../dca) のクラスターに収まらない場合。
- 運動量の滑らかな関数が必要な場合。DCA ではパッチごとに 1 つの値しか得られません。
- スピンや電荷のゆらぎが顕著でも、DMFT がまだ妥当な出発点である場合。

**適していない場合**

- 系が秩序状態にある場合。`opendf` が扱うのは常磁性相だけです。
- ゆらぎが強く、ラダーが発散する場合。このとき `opendf` は停止します（[状態と終了コード](#状態と終了コード)を参照）。
- 誤差の制御が必要な場合。双対フェルミオンは近似であり、目的のパラメータでの精度は、クラスターを大きくしていく DCA など、他の手法と比較して初めてわかります。

{{< callout type="info" >}}
`opendf` は ALPS 3.1.0 には含まれていません。ALPS のアプリケーションを[ソースから](../../../../start/source)ビルドするときに、CMake が Eigen と FFTW を見つけると一緒にビルドされます。`pyalps` パッケージには含まれません。バーテックスを計算するソルバー `ctaux` には、CMake オプション `ALPS_ENABLE_NFFT=ON` と NFFT ライブラリが必要です。並列実行には `ALPS_ENABLE_MPI=ON` が必要です。
{{< /callout >}}

## 結果を得る最短の方法

$\Sigma(\mathbf k, i\omega_n)$ は、次の 3 段階で得られます：

1. **DMFT を収束させます。** 1 サイトの [`dca`](../dca) とソルバー `ctaux` を使い、計算コストの高い 2 粒子グリーン関数 $G_4$ は測定しません。収束した浴のコピーを保存します。
2. **$G_4$ を測定します。** 専用のディレクトリで、この浴から始めてもう 1 回反復します（`dca.G0_OMEGA_INPUT`、`sc.MAX_IT = 1`）。パラメータファイルの次の行で測定を有効にします：

   ```ini
   ctaux.FOURPOINT_MEAS_TYPE = MEAS_SPIN_CHANNEL_VERTEX
   ctaux.FOURPOINT_CHANNELS = PH
   ctaux.NOMEGA4 = 10
   ctaux.NOMEGA4_BOSE = 4
   ```

3. この反復の結果に対して **`opendf` を実行します**：

   ```ShellSession
   opendf --lattice=square --kpts=32 --nbosonic=5 --input=vertex/sim.h5 --output=df.h5
   ```

最後に要約が表示されます。内容は、反復とラダーが収束したかどうか、2 つの運動量での自己エネルギー、最大の静的感受率です。結果はすべて `df.h5` のグループ `/df` にあります。チュートリアル [DMFT-10](../../../../tutorials/dmft/dmft10) には、数分で終わる計算のためのファイルとコマンドがすべてあります。

モンテカルロ計算をせずにプログラムを試すには、孤立したハバード原子の厳密解を入力に使います：

```ShellSession
opendf_atomic --U=4 --beta=1 --nbosonic=3 --output=atomic.h5
opendf --lattice=square --nbosonic=3 --input=atomic.h5 --inp_section=atomic --output=df_atomic.h5
```

ここで DMFT の格子グリーン関数についての警告が出るのは正常です。孤立した原子は、この格子の DMFT の解ではないからです。他の格子では、次元とホッピングを `opendf_atomic` に与えてください。`cubic1d` には `--dim=1` を使い、`--t` は `opendf` と同じにします。デフォルトの `--dim=2` は `square` 用です。一致していないと、感受率が負になることさえあります。

## 入力

### `dca` と `ctaux` から

`opendf` は 1 サイトの `dca` 計算のファイルをそのまま読み込みます。変換は必要ありません。必要なファイルは 2 つで、3 つ目は省略できます：

| オプション | ファイル | 書き出すプログラム |
| :----- | :--- | :--------- |
| `input` | `sim.h5` | `ctaux`（$G_4$ を測定した反復） |
| `ctaux_greens` | 同じ反復の `Greens_<n>.h5`。`sim.h5` のディレクトリで最後のものでない場合にだけ指定します | `dca` |
| `ctaux_one_particle`（省略可） | $G_4$ を測定しない、より長い計算の `Greens_<n>.h5` | `dca` |

`sim.h5` は反復のたびに上書きされるので、最後の反復のものです。各ファイルから次の量を読み込みます：

| 量 | 1 つの計算から | `ctaux_one_particle` を使う場合 |
| :------- | :-------- | :------------------------ |
| 不純物の $G$ と $\Sigma$ | `input` | `ctaux_one_particle` |
| 浴 $G_0$ と、そこから得られる $\Delta$、$\mu$ | `ctaux_greens` | `ctaux_one_particle` |
| $G_4$ と、それをバーテックスに変換するための $G$ | `input` | `input` |

#### 計算は 1 つか 2 つか

$G_4$ を測定すると、`ctaux` の 1 サンプルあたりの時間が 1.7 倍から 5.5 倍になります。そのため、DMFT は $G_4$ を測定せずに収束させてください。

**第 1 の選択：1 つの計算。** 収束した浴から $G_4$ を測定する反復を 1 回行い、すべての量をそこから取ります。$G$ と $G_4$ の誤差が同じサンプルから生じるので、感受率ではその大部分が打ち消し合います。

**第 2 の選択：2 つの計算。** `ctaux_one_particle` を使い、$G$、$G_0$、$\Sigma$ を、$G_4$ を測定しない別の計算から取ります。不純物の $G$ と $\Sigma$、および最低振動数より上の双対フェルミオンの自己エネルギーでは、精度は同等かそれ以上です。2 つの計算は、同じ浴か、違いの小さい浴（`ctaux_bath_tolerance`）から始め、異なる乱数の種を使う必要があります。

どちらの方法も同じ値に収束します。ハーフフィリング、$T/t = 1/3$ で合計時間を同じにして測った、1 つの計算の誤差に対する 2 つの計算の誤差の比は次のとおりです：

| | $U/t=2$、`NOMEGA4 = 10` | $U/t=6$、`NOMEGA4 = 32` |
| :-- | :-- | :-- |
| $(\pi,\pi)$ でのスピン感受率のバーテックス部分 | 2.4 倍 | 5 ～ 6 倍 |
| `opendf` の $\mathrm{Im}\,\Sigma(\mathbf k, i\omega_0)$ | 1/1.4 倍（ほとんど有意でない） | 1.2 ～ 1.8 倍 |

#### 短い時間で誤差を小さくする

- 同じ浴から始めた**複数の $G_4$ の計算を平均します**。ファイルをリストで与え、計算ごとに異なる `SEED` を使います：

  ```ShellSession
  opendf --lattice=square --kpts=32 --nbosonic=5 --input=a/sim.h5,b/sim.h5 --output=df.h5
  ```

- **粒子正孔チャンネルだけを測定します**（`ctaux.FOURPOINT_CHANNELS = PH`）。`opendf` に必要なのはこれだけです。
- `ctaux.FOURPOINT_BINNING = false` で **$G_4$ のビニング解析を切ります**。7 コアで `NOMEGA4 = 64` としたテストでは、同じ時間でのサンプル数が 2.2 倍になりました。$G_4$ の値はこの設定によらず、`opendf` が読み込むのは値だけなので、`opendf` に使う限り安全です。$G_4$ の誤差棒そのものを使う場合は安全ではありません。サンプル間の相関が無視されるため、警告なしに小さすぎる値になることがあります。まず、ビニングを有効にした短い計算と比較してください。

### 一致させるパラメータ

| `dca` のパラメータファイル | `opendf` |
| :-------------------------- | :---------- |
| `dca.SITES = 1`、たとえば `dca.LATTICE = Betts2D-1A` | –（より大きいクラスターは受け付けません） |
| `t` | ファイルから読み込みます |
| `tprime = 0` | `lattice=square` |
| `tprime` が 0 でない | `lattice=square_nnn`。`tp` はファイルから読み込みます |
| 1 次元または 3 次元の 1 サイトクラスター | `lattice=cubic1d` または `cubic3d`（`ctaux` が $G_4$ を測定できるのは 1 次元と 2 次元だけです） |
| `ctaux.NOMEGA4` | フェルミオンの振動数：$n = -$`NOMEGA4` $\ldots$ `NOMEGA4`$-1$ |
| `ctaux.NOMEGA4_BOSE` | `nbosonic` は `NOMEGA4_BOSE`$+1$ まで |
| `NMATSUBARA` は `NOMEGA4` + `NOMEGA4_BOSE` 以上 | – |
| `BETA`、`U`、`MU` | ファイルから読み込みます。`mu` は指定しないでください |

`kpts` には `dca.L` と同じ値を使います。$(\pi,\pi)$ がメッシュ上にあるように偶数を選び、$(\pi/2,\pi/2)$ も必要なら 4 の倍数にします。メッシュが粗すぎると、`dmft_mismatch` が大きくなります。低温では、より細かいメッシュでも同じ結果になることを確かめてください。

`opendf` は、ファイルと格子が互いに対応しているかどうかを調べ、対応していなければ停止します。DMFT が収束していたか、計算が十分に長かったかは判断できません。

### 他のソルバーから

`opendf` は、HDF5 ファイルの 1 つのグループ（`inp_section`、デフォルト `dmft`）を読み込むこともできます：

| データセット | 内容 |
| :------ | :------ |
| `gw0`、`gw1` | 上向きと下向きのスピンの不純物グリーン関数 $g(i\omega)$。両者は等しくなければなりません |
| `delta0`、`delta1` | 混成関数 $\Delta(i\omega)$ |
| `F00`、`F01` | 外線を切り取った不純物の完全なバーテックス $F(\Omega, \nu, \nu')$。それぞれ $\uparrow\uparrow\uparrow\uparrow$ と $\uparrow\uparrow\downarrow\downarrow$ |

それぞれを `<name>/data` と `<name>/grids/<i>/values` に保存します。前者は、大きさ 2 の最後の次元に実部と虚部をもち、属性 `__complex__` が付きます。後者は松原振動数です。フェルミオンの振動数は対称（$n=-N\ldots N-1$）でなければなりません。最低次では $F_{\uparrow\downarrow} = -U$ で、外線の振動数は $(\nu, \nu+\Omega, \nu'+\Omega, \nu')$ です。`opendf_atomic` が書き出すファイルを、比較用の例として使えます。このファイルには化学ポテンシャルが含まれません。**0 でない場合は `--mu` を指定してください。** 指定しないと、保存される自己エネルギーが定数だけずれます。

## オプション

オプションは `--name=value`（`--name value` は不可）、またはパラメータファイル（`opendf params.ini`）の中で `name = value` と指定します。`opendf --help` で一覧が表示されます。存在しないオプションはエラーになります。

| **名前** | **デフォルト** | **説明** |
| :------- | :---------- | :-------------- |
| lattice | 必須 | `square`（= `cubic2d`）、`square_nnn`（両方の対角線に $t'$）、`triangular`（一方の対角線に $t'$）、`cubic1d`、`cubic3d`、`cubic4d`。 |
| t | `ctaux` 計算の値、または 1 | 最近接ホッピング。 |
| tp | `ctaux` 計算の値、なければ必須 | `square_nnn` と `triangular` のホッピング $t'$。`tp` が `t` に等しいと、等方的な三角格子になります。 |
| mu | `ctaux` 計算の値、または 0 | DMFT 計算の化学ポテンシャル。[他のソルバーから](#他のソルバーから)の入力の場合にだけ必要です。 |
| kpts | 16 | 各方向の運動量の数。 |
| nbosonic | 1 | 自己エネルギーに含めるボソンの振動数の数：$\lvert m\rvert <$ `nbosonic`。**`NOMEGA4_BOSE` + 1 に設定してください。** デフォルトでは $\Omega = 0$ だけになり、バーテックスにそれ以上の振動数があると `opendf` が警告します。 |
| input, inp_section | `output.h5`, `dmft` | [入力](#入力)を参照。 |
| input_format | 自動判別 | `ctaux` または `opendf`。 |
| ctaux_greens, ctaux_one_particle | `sim.h5` と同じ場所にある最後のもの、なし | [入力](#入力)を参照。 |
| ctaux_bath_tolerance | 0.01 | `ctaux_one_particle` を使うときに許される、2 つの計算の浴の最大の差。 |
| output | `output.h5` | 出力ファイル。その中のグループ `/df` は置き換えられます。 |
| df_sc_cutoff | 1e-7 | 双対グリーン関数の残差がこの値を下回ると、反復が止まります。 |
| df_sc_iter | 1000 | 反復の最大回数。0 にすると DMFT の結果、つまり DMFT の自己エネルギーと、DMFT のバーテックスによる感受率が得られます。この計算は、収束していないと報告されます。 |
| df_sc_mix | 1 | 反復間の混合。収束しない場合は 0.5 以下にします。 |
| resume | false | 出力ファイルの `/df` から計算を続けます。 |
| save_susc | true | 感受率を保存します。 |
| allow_bs_divergence | false | ラダーが発散しても結果を保存します。 |

## 出力

出力ファイルのグループ `/df` の内容は次のとおりです：

| **パス** | **内容** |
| :------- | :---------- |
| `status/` | 計算は成功したか。下を参照。 |
| `sigma_lat`、`glat` | 格子の $\Sigma(\mathbf k, i\omega_n)$ と $G(\mathbf k, i\omega_n)$ |
| `sigma_w0` | $\Sigma(\mathbf k, i\omega_0)$ |
| `sigma_dmft` | DMFT の不純物の自己エネルギー |
| `sigma_local`、`gloc` | $\Sigma$ と $G$ の運動量についての平均 |
| `spin_susc_full_W<Ω>_k`、`charge_susc_full_W<Ω>_k` | $\mathbf q$ の関数としての**感受率**。静的なものは `spin_susc_full_W0.000000_k` と `charge_susc_full_W0.000000_k` |
| `spin_susc_W<Ω>_k`、`charge_susc_W<Ω>_k` | そのバーテックス部分だけ。`_r` が付くものは距離の関数 |
| `spin_eigenvalue_W<Ω>_k`、`charge_eigenvalue_W<Ω>_k` | 各 $\mathbf q$ でのラダーの最大固有値。1 になると不安定です |
| `delta_update` | 次の DMFT の段階で使う混成関数 |
| `gd`、`gd0`、`sigma_d` | 双対グリーン関数と双対自己エネルギー |
| `parameters/`、`input_sources/` | すべてのオプションと、読み込んだファイル |

どの関数も、`data`（最後の次元が実部と虚部）と `grids/<i>/values`（次元 `i` の振動数または運動量）をもちます。運動量の範囲は 0 から $2\pi$ です。次のコードは、$\mathbf k=(\pi,0)$、最低の正の振動数での $\Sigma$ を読み込みます：

```python
import h5py

with h5py.File("df.h5", "r") as f:
    d = f["df/sigma_lat/data"][()]      # (frequency, kx, ky, 2)
sigma = d[..., 0] + 1j * d[..., 1]
n0 = sigma.shape[0] // 2                # the first positive frequency
pi = sigma.shape[1] // 2                # the index of k = pi
print(sigma[n0, pi, 0])
```

### 状態と終了コード

| 終了コード | 意味 |
| :-------- | :------ |
| 0 | 結果が保存されました。**反復が収束しなかった場合も同じです**。`converged` を見てください。 |
| 1 | オプションか入力ファイルに誤りがあります。どれかはメッセージに示されます。計算は行われていません。 |
| 2 | ラダーが発散したか、確認できませんでした。`/df/status` だけが保存されました。 |

結果を使う前に、`/df/status` の次の項目を確認してください：

| 項目 | 正常な値 | 意味 |
| :---- | :--------- | :------ |
| `converged` | 1 | 双対フェルミオンの反復が `df_sc_cutoff` に達しました。 |
| `ladder_valid` | 1 | 自己エネルギーに含まれるすべての振動数で、ラダーが収束します。 |
| `susc_valid` | 1 | 感受率に使われる、バーテックスのすべてのボソン振動数でも同じことが成り立ちます。 |
| `max_eigenvalue` | 1 未満 | ラダーの最大固有値。1 に近いと系は不安定性に近く、すべての誤差が拡大されます。 |
| `dmft_mismatch` | 1e-3 未満 | 入力が、この格子での収束した DMFT の解からどれだけ離れているか。統計ノイズも寄与します。 |
| `nbosonic` | 指定したとおり | 実際に使われたボソン振動数の数。 |

## 感受率の規格化

$m = n_\uparrow - n_\downarrow = 2S_z$、$n = n_\uparrow + n_\downarrow$ とすると、ゼロ振動数では次のようになります：

| 保存される量 | 意味 | 換算 |
| :----- | :- | :----- |
| `spin_susc_full` | $\int_0^\beta d\tau\, \langle S_z(\tau) S_z\rangle = \frac14 \int_0^\beta d\tau\, \langle m(\tau) m\rangle$ | 4 倍すると $m = n_\uparrow - n_\downarrow$ の感受率 |
| `charge_susc_full` | $\frac12 \int_0^\beta d\tau\, \langle \delta n(\tau)\, \delta n\rangle$ | 2 倍すると $n = n_\uparrow + n_\downarrow$ の感受率 |

これらは 2 つの部分の和です：

- **バブル項**：スピンでは $-\frac{T}{2N}\sum_{\mathbf k, n} G(\mathbf k, i\omega_n)\, G(\mathbf k + \mathbf q, i\omega_n + i\Omega)$ で、すべての松原振動数について和をとります。外挿は必要ありません。
- **バーテックス部分**：バーテックスの振動数についてだけ和をとります。誤差はおよそ $1/$`NOMEGA4` に比例して減ります。$U/t=2$、$T/t=1/3$、ハーフフィリング、$\mathbf q = (\pi,\pi)$ では、`NOMEGA4 = 10` のとき、スピン感受率は 6% 小さく、電荷感受率は 6% 大きくなります。正確な値が必要なら、いくつかの `NOMEGA4` で計算して外挿してください。

`full` の付かない `spin_susc` と `charge_susc` は、同じ単位でのバーテックス部分だけです。負になることがあります。

## 既知の制限

- 1 バンド、常磁性相、局所的な相互作用 $U$ だけを扱います。
- 振動数の和には、除かれた振動数に対する補正がありません。より大きい `NOMEGA4` と `NOMEGA4_BOSE` で計算を繰り返してください。
- モンテカルロの入力の統計誤差は伝播されません。影響を見るには、他の乱数の種で $G_4$ の計算を繰り返してください。
- 結果を、最大 50 サイトのクラスターの DCA、および元の OpenDF プログラムと比較したのは 1 点だけです：正方格子、$U/t=2$、$T/t=1/3$、ハーフフィリング。そこでは、$(\pi,\pi)$ での $\Sigma$ が最大のクラスターと約 3% 以内で一致します。他のフィリング、温度、$t'$ では比較していません。
- 感受率も、同じ点でだけ、行列式量子モンテカルロの厳密な結果と比較しました。双対フェルミオンの値は `NOMEGA4` について外挿したものです：

  | 静的感受率 | 厳密な値 | 双対フェルミオン |
  | :-- | :-- | :-- |
  | スピン（$m$）、$\mathbf q=(\pi,\pi)$ | 1.846(3) | 1.832 ～ 1.842 |
  | スピン（$m$）、$\mathbf q=(0,0)$ | 0.5796(9) | 0.578 ～ 0.579 |
  | 電荷（$n$）、$\mathbf q=(\pi,\pi)$ | 0.3697(3) | 0.3720 ～ 0.3725 |
  | 電荷（$n$）、$\mathbf q=(0,0)$ | 0.2548(2) | 0.2566 ～ 0.2569 |

## 計算機クラスターでの実行

計算は 3 つの段階からなり、必要な計算資源が大きく異なるので、段階ごとに別のジョブにします：

| 段階 | プログラム | 計算資源 | 読み込み | 次に渡すもの |
| :---- | :------ | :-------- | :---- | :-------- |
| 1. DMFT を収束させる | `dca` と `ctaux`、$G_4$ なし | MPI | – | 浴 `bath.h5` |
| 2. $G_4$ を測定する | ジョブごとに `dca` の反復 1 回、$G_4$ あり | MPI、複数の独立なジョブ | `bath.h5` | `four_point_<i>/sim.h5` と `four_point_<i>/Greens_0.h5` |
| 3. 双対フェルミオン | `opendf` | 1 コア、または MPI | 段階 2 のファイル | `df.h5` |
| 省略可：1 粒子の計算 | `dca` の反復 1 回、$G_4$ なし | MPI | `bath.h5` | `ctaux_one_particle` に使う `one_particle/Greens_0.h5` |

Slurm 用のジョブスクリプトは ALPS の `tutorials/dmft-10-opendf/cluster` にあり、内容は [DMFT-10](../../../../tutorials/dmft/dmft10#計算機クラスターでの実行) に示されています。

### 並列実行

- **`ctaux`** は多数の MPI プロセスで実行できます。各プロセスは独立なシミュレーションなので、誤差はプロセス数の平方根に反比例して減ります。プロセスごとに繰り返されるのは熱化だけです。
- **`dca`** 自体は 1 コアで動きます。`mpirun` や `srun` を付けずに 1 回だけ起動してください。`dca` は `solver.SOLVER` のコマンド、たとえば `srun ctaux` や `mpirun -np 16 ctaux` でソルバーを起動します。
- **`opendf`** は 1 コアでも MPI でも動き、結果は完全に同じです：`mpirun -n 8 opendf params.ini`。ALPS を `ALPS_ENABLE_MPI=ON` でビルドしておく必要があります。このとき、出力に `Running on 8 MPI processes` という行が現れます。MPI なしの ALPS では、`mpirun` は互いに独立なコピーを起動し、すべてが同じファイルに書き込みます。

`opendf` に MPI を使う価値があるのは、逐次実行に約 10 秒以上かかる場合です。プロセス数は物理コアあたり 1 つまでにします。どのプロセスもすべてのデータをもちます。8 コア（AMD Ryzen 7 5800X）、`nbosonic = 5` での実行時間（秒）は次のとおりです：

| 運動量、`NOMEGA4` | 逐次 | 2 プロセス | 4 | 8 | プロセスあたりのメモリ |
| :-- | --: | --: | --: | --: | --: |
| $32\times32$, 10 | 0.84 | 0.79 | 0.63 | 0.55 | 36 MB |
| $128\times128$, 10 | 11 | 6.2 | 3.6 | 2.4 | 87 MB |
| $64\times64$, 32 | 63 | 32 | 17 | 9.2 | 71 MB |

パラメータの組が多い場合は、逐次計算を同時に並べて実行するほうが、コアを有効に使えます。

`OMP_NUM_THREADS=1` と `OPENBLAS_NUM_THREADS=1` を設定してください。設定しないと、線形代数ライブラリが各プロセスで多数のスレッドを起動することがあります。

### ジョブが止まったあと

- **段階 1** は、各反復が浴を新しいファイルに書き出すようにしておけば、最後に完了した反復から続けられます。
- **段階 2：** `ctaux` は最後にだけ結果を書き出すので、強制終了された計算は失われます。`MAX_TIME`（秒単位）をジョブの制限時間より十分短くし、1 つの長い計算よりも、乱数の種を変えた短い $G_4$ の計算を複数行ってください。
- **段階 3：** `opendf` も最後にだけ書き出します。収束せずに終わった場合（`converged` が 0）は、同じ出力ファイルで `--resume=1` を付けて再び実行すると、そこから続きます。

{{< callout type="warning" >}}
**段階 2 の各ジョブの前に、浴のファイルがあることを確認してください。** `dca` は `dca.G0_OMEGA_INPUT` が見つからなくても停止しません。警告を表示し、相互作用のない浴から始め、その浴を、ファイルがなかったパスに書き込みます。次のジョブはそれを読み込んでしまいます。
{{< /callout >}}

## トラブルシューティング

`dca` と `ctaux` のメッセージは、`dca` の出力の保存先にしたファイルにあります。ソルバーの場合、何が悪いかは通常、最後の行の数行**上**に書かれています。

### `dca` と `ctaux`

| メッセージ | 意味と対処 |
| :------ | :--------------------- |
| `cluster library: ... could not be opened.` | `dca.LATTICE_LIBRARY` が `cluster.xml` のパスになっていません。このファイルは、インストール先の `share/alps/dca` にあります。 |
| `the graph: Betts2D-1A unit cell volume is not :4` | `dca.SITES` が `dca.LATTICE` に合っていません。`opendf` には `Betts2D-1A` と 1 を使います。 |
| `ctaux: not found`、続いて `System error code 32512` | `ctaux` が `PATH` にないか、ビルドされていません。`-DALPS_ENABLE_NFFT=ON` が必要です。 |
| `System error code 256 encountered when executing command` | ソルバーが停止しました。理由は数行上の `ctaux: error` の後にあります。 |
| `Key 'solver.INFILE_H5GF': Attempt to read uninitialized value` | `ctaux` には、パラメータファイルの `solver.INFILE_H5GF` と `solver.OUTFILE_H5GF` が必要です。例：`alps_solver_in.h5gf` と `alps_solver_out.h5gf`。 |
| `the two-particle measurement needs NMATSUBARA >= NOMEGA4 + NOMEGA4_BOSE` | `NMATSUBARA` を大きくします。 |
| `WARNING: Input file could not be found, computing initial solution.` | `dca` が `dca.G0_OMEGA_INPUT` を見つけられず、相互作用のない浴から始めました。これが正しいのは、新しい計算の最初の反復だけです。それ以外の場合はパスを直し、**`dca` がそこに書いたばかりのファイルを削除してください**。 |
| `The G0 in ... was computed for another BETA, NMATSUBARA, cluster or FLAVORS.` | 浴のファイルが別の計算のものです。新しいディレクトリを使ってください。`U` や `MU` の違いは、`dca` には検出できません。 |
| メッセージはないが、設定が効かない | `dca` と `ctaux` は、知らないパラメータを無視します。つづりを `dca --help` と `ctaux --help` で確認してください。 |
| `Authorization required, but no authorization protocol specified` | 無害です。MPI ライブラリがディスプレイを探しています。`export HWLOC_COMPONENTS=-gl` で表示されなくなります。 |

### `opendf` の入力

| メッセージ | 意味と対処 |
| :------ | :--------------------- |
| `Error: No file ...` | `input`、`ctaux_greens`、`ctaux_one_particle` のいずれかのパスが誤っています。 |
| `no observable G4_... in sim.h5: was ctaux run with ctaux.FOURPOINT_MEAS_TYPE = ...?` | この計算では $G_4$ が測定されていません。[最短の方法](#結果を得る最短の方法)にある 4 行をパラメータファイルに加え、計算し直してください。 |
| `No Greens_<iteration>.h5 of dca next to sim.h5` | ファイルが移動されたか、`sc.WRITE_ITERATIONS` が無効になっています。`ctaux_greens` で指定してください。 |
| `... are not from the same run and iteration: G differs` | `sim.h5` は最後の反復のものです。同じディレクトリにある、`n` が最大の `Greens_<n>.h5` を使ってください。1 つのディレクトリで計算を 2 回始めると、古いファイルが残っていることがあります。計算ごとに新しいディレクトリを使ってください。 |
| `t of the ctaux run and of the requested lattice differ` | `--t` を省くか、DMFT 計算の値を指定します。 |
| `tprime of the ctaux run and the next-nearest-neighbor hopping ... differ` | DMFT 計算の `tprime` が 0 ではありません。`--lattice=square_nnn` を使います。 |
| `tprime of the ctaux run and tp of the requested lattice differ` | `--tp` を省くか、DMFT 計算の値を指定します。 |
| `the second moment of the dispersion ... differ` | DMFT 計算が別の格子や次元のものか、`dca.INITIAL_G0 = ISOLATED` からの最初の反復のように、浴がまだ格子のものになっていません。 |
| `1/G0 of the one-particle and of the two-particle run differ by up to ...` | 2 つの計算の浴が異なっています。両方を同じ浴のファイルから始めてください。`ctaux_bath_tolerance` を大きくするのは、結果が変わらないことを確かめた場合だけにします。 |
| `mu = ... is not the chemical potential of the ctaux run, ...` | `--mu` を省きます。 |
| `ctaux_greens needs input_format=ctaux, but the input is read in the opendf layout` | `ctaux_...` というオプションは、`ctaux` の `sim.h5` 専用です。省くか、`input` を直してください。 |
| `inp_section is for the opendf layout, but the input is from ctaux` | `--inp_section` を省きます。 |
| `ctaux_bath_tolerance needs ctaux_one_particle` | 浴は 1 つしかありません。`--ctaux_bath_tolerance` を省きます。 |
| `sim.h5: no average Sign. Is the run complete?` | `ctaux` の計算が途中で止まったか、まだ実行中です。 |
| `... have the same SEED or the same results: they are not independent` | 平均する計算には、それぞれ異なる `SEED` が必要です。 |
| `nbosonic = 9 needs the vertex at the bosonic frequencies m = -8 ... 8, but it is given for m = -4 ... 4` | `NOMEGA4_BOSE` + 1 以下にします。 |
| `lattice=triangular needs the hopping tp` | `--tp=...` を加えます。 |
| `No group /dmft in ...` | 足りないものはメッセージに示されます。`ctaux` 計算の `sim.h5` を指定するか、`inp_section` でグループ名を指定します。 |
| `The following arguments are supplied, but never referenced` | オプションのつづりが誤っています。 |
| `Write --lattice=square, with = between the name and the value` | オプションは、空白を入れずに `--name=value` の形で書きます。 |
| `... must be a finite number`、`... must be at least ...`、`... must not be negative`、`... must be positive` | このオプションの値を直します。 |
| `Cannot write output=...` | 理由はメッセージの最後にあります。ディレクトリが存在しない、権限がない、出力がディレクトリである、ファイルが存在していて HDF5 でない、別の計算がまだ書き込んでいる、のいずれかです。既存の HDF5 ファイルは使えます。その場合、置き換えられるのはグループ `/df` だけです。 |
| `section must have a name`（`opendf_atomic`） | `--section` を省くか、名前を付けます。 |

### `opendf` の結果

| メッセージ | 意味と対処 |
| :------ | :--------------------- |
| `Warning: the local part of the DMFT lattice Green's function differs from the impurity Green's function by up to ...` | 入力が、この格子での収束した DMFT の解でないか、ノイズを多く含んでいます。DMFT の反復を増やし、計算が正しい浴から始まったこと、`kpts` が `dca.L` より小さくないことを確認してください。限界の 0.001 に近い場合は、計算を長くするだけで十分なことがあります。入力が DMFT の解から大きく離れていると、感受率が負になることさえあります。 |
| `Warning: the vertex has 5 non-negative bosonic frequencies, but by default only W = 0 enters the self-energy.` | `--nbosonic=5` を加えます。 |
| `Warning: the dual fermion iterations did NOT converge` | 結果は保存されましたが、使わないでください。`--resume=1`、より大きい `--df_sc_iter`、または 0.5 などのより小さい `--df_sc_mix` で計算を続けます。 |
| `The iterations cycle. Reducing the DF mixing to ...` | `opendf` が自動で調整しています。重要なのは最終的な状態だけです。 |
| `Warning: in DF iteration ... the ladder series diverges or was not summed at ...` | 1 回だけ表示されます。反復は続き、後の反復で不安定点より下に戻ることがあります。戻らなければ、結果は最後に拒否されます。不安定性の近くでは多くの反復が必要になることがあるので、`--df_sc_iter` で制限してください。 |
| `Error: the ladder series diverges or was not summed`（終了コード 2） | 系が DMFT の解の不安定点にあるか、それを超えています。多くの場合は反強磁性です。温度を上げるか、$U$ を小さくしてください。まず、入力が収束していて、ノイズが大きすぎないことを確かめます。`allow_bs_divergence=1` とすると、調査用に数値が保存されますが、それは解ではありません。 |
| `Error: the self-energy is valid, but the susceptibilities ... are not`（終了コード 2） | `--save_susc=0` とすると、自己エネルギーが保存されます。 |
| `charge_susc` が負になる | これはバーテックス部分だけです。`charge_susc_full` を使ってください。 |

## 著者、ライセンス、参考文献

OpenDF は Andrey E. Antipov が開発し、James LeBlanc、Yang Yu、GitHub ユーザーの kpwh23 が貢献しました（[CQMP/opendf](https://github.com/CQMP/opendf)）。Tobias Wolf が Eigen と FFTW のライブラリを使って書き直し、ALPS に組み込み、`dca` と `ctaux` の出力の読み込みを加え、数値計算の一部を修正しました。ALPS へのこの貢献は MIT ライセンスです。結果は元のプログラムとわずかに異なります。変更点は [README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md) にまとめられています。

`opendf` で得た結果を発表するときは、[論文](../../../pubs/papers/)のページにある ALPS のリリース論文、[実装論文とアルゴリズム論文](../../../pubs/refs/#opendf)のページで `opendf` に挙げられている論文、および使用した不純物ソルバーの論文を引用してください。`opendf --citations` で一覧が、`opendf --bibtex` で BibTeX 形式の一覧が表示されます。

- A. N. Rubtsov, M. I. Katsnelson and A. I. Lichtenstein, Dual fermion approach to nonlocal correlations in the Hubbard model, [Phys. Rev. B 77, 033101 (2008)](https://doi.org/10.1103/PhysRevB.77.033101).
- H. Hafermann, G. Li, A. N. Rubtsov, M. I. Katsnelson, A. I. Lichtenstein and H. Monien, Efficient perturbation theory for quantum lattice models, [Phys. Rev. Lett. 102, 206401 (2009)](https://doi.org/10.1103/PhysRevLett.102.206401).
- A. E. Antipov, J. P. F. LeBlanc and E. Gull, opendf – an implementation of the dual fermion method for strongly correlated systems, [Physics Procedia 68, 43 (2015)](https://doi.org/10.1016/j.phpro.2015.07.107).
