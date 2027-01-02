---
title: 双対フェルミオン（OpenDF）
linkTitle: OpenDF
description: "opendf_run を使い、1 つのパラメータファイルから、双対フェルミオン法でハバード模型の運動量に依存する自己エネルギーと感受率を計算します。"
math: true
weight: 30
---

双対フェルミオン（dual fermion）法は、ハバード模型の単一サイト DMFT の解に運動量依存性を加えます。DMFT の自己エネルギー $\Sigma(i\omega_n)$ は、すべての運動量で同じです。ALPS のプログラム `opendf` は、DMFT の解から出発して、$\Sigma(\mathbf k, i\omega_n)$、$G(\mathbf k, i\omega_n)$、およびスピン感受率と電荷感受率 $\chi(\mathbf q, i\Omega_m)$ を計算します。

DMFT が取り入れていない部分は、新しい（「双対」）フェルミオンで表します。双対フェルミオンは**バーテックス**を通じて相互作用します。バーテックスは DMFT の不純物上の 2 つの電子の有効相互作用で、不純物の 2 粒子グリーン関数から計算します。`opendf` はラダー近似を使います。この近似は、スピンや電荷のゆらぎを生み出す 2 粒子の繰り返し散乱を含み、より複雑な過程は無視します。

**`opendf_run` は ALPS に付属するスクリプトで、1 つのパラメータファイルから ALPS の各プログラムを自動で実行します。** 計算は 3 つのステップからなります：

1. プログラム `dca` がソルバー `ctaux` を使って DMFT を収束させます（ディレクトリ `dmft/`）。
2. 同じプログラムで長めの反復をもう 1 回行い、2 粒子グリーン関数を測定します（`vertex/`）。
3. 続いて `opendf_run` が、その結果に対して ALPS の `opendf` を実行します（`df/`）。

スクリプト自体は物理の計算をしません。ファイルとパラメータを次のプログラムに渡し、3 つのディレクトリに保存するだけです。

**双対フェルミオンが適している場合**

- DMFT を超える空間相関が必要で、その相関の範囲が [DCA](../dca) のクラスターの大きさを超える場合。
- 運動量の滑らかな関数が必要な場合。DCA ではパッチごとに 1 つの値しか得られません。
- DMFT が妥当な出発点である場合。

**適していない場合**

- 系が秩序状態にある場合。扱えるのは常磁性相だけです。
- 系が秩序化の寸前にある場合。ゆらぎが非常に強いとこの方法は破綻し、`opendf` は結果を[無効と判定します](#結果は信頼できるか)。
- [制御された誤差評価](#既知の制限と精度)が必要な場合。

{{< callout type="info" >}}
これらのプログラムは、ALPS 3.1.0 にも `pyalps` パッケージにも含まれていません。[`master` ブランチをソースからビルド](../../../../start/source)してください。ライブラリ Eigen、FFTW、NFFT と、CMake オプション `-DALPS_ENABLE_NFFT=ON` が必要です。並列実行には `-DALPS_ENABLE_MPI=ON` が必要です。
{{< /callout >}}

## 計算の実行

空のディレクトリにパラメータファイル `params.ini` を作ります。必須なのは最初の 3 行だけです：

```ini
lattice = square
U = 2
BETA = 3

MAX_TIME = 20
processes = 4
```

残りの行は、4 コアで約 9 分の試し計算にするためのものです。次のコマンドで開始します：

```ShellSession
opendf_run params.ini
```

次のように表示されます：

```text
square lattice, U = 2, t = 1, BETA = 3, MU = 0

DMFT: 10 iterations of 20 s on each of 4 processes, in dmft/
  iteration   Im Sigma(iw0)   change of the bath        sweeps
          1        -0.10109                           ~1019760
          2        -0.10418              0.01863      ~1041488
          3        -0.10201              0.00049      ~1029696
        ...
          9        -0.10293              0.00020      ~1073760
         10        -0.10365              0.00015      ~1017136
  Settled: in each of the last two iterations the bath (1/G0 at the ten lowest frequencies)
  changed by less than 0.02 t, and Sigma(iw0) by less than 5 % or 0.005 t.

Four-point measurement: one iteration of 240 s (12 x MAX_TIME) on each of 4 processes from the last bath, in vertex/
  done in 240 s, ~309744 sweeps

OpenDF: runs the ALPS code opendf, in df/
  done in 102 s

  Dual fermion iterations: converged after 11, residual 6.46973e-08
  Ladder: converges, largest leading eigenvalue 0.362321
  Bosonic frequencies in the self-energy: 9 of the 9 non-negative ones of the vertex
  Self-energy at the lowest Matsubara frequency, mu = 0:
    k = (0.500 pi, 0.500 pi): Re 0, Im -0.105853
    k = (1.000 pi, 0.000 pi): Re 0, Im -0.119621
  Largest static susceptibility, with the lattice bubble:
    spin_susc_full 0.452879 at q = (1.000 pi, 1.000 pi)
    charge_susc_full 0.187865 at q = (1.000 pi, 1.000 pi)
    (the susceptibility of n_up - n_dn is 4 times that of spin)
```

次の 4 点を確認してください：

- **`Settled`**：最後の 2 回の反復で、浴と $\Sigma$ の変化が小さかったことを示します。モット転移の近くや、反復の時間が非常に短い場合は、偶然そうなることもあります。表も見て、最後の数値が一方向にずれ続けたり、大きくばらついたりしていないことを確かめてください。
- **`Dual fermion iterations: converged`** と表示されていること。
- **`Ladder: converges`**：繰り返し散乱の寄与の和が有限であることを示します。これは必須の条件で、満たされない場合、数値に意味はありません。この行の固有値は 1 より小さくなければなりません。
- `Warning` を含む行がないこと。ただし、初期の反復でのラダーについての警告だけは、[無害な場合があります](#結果は信頼できるか)。

結果は `df/df.h5` にあります。チュートリアル [DMFT-10](../../../../tutorials/dmft/dmft10) では、1 つの例をプロットまで含めて最初から最後まで説明します。

## パラメータ

`opendf_run --help` ですべてのパラメータが表示されます。通常変更するのは次のものです：

| **名前** | **デフォルト** | **説明** |
| :------- | :---------- | :-------------- |
| lattice | 必須 | `square`、`square_nnn`（両方の対角線に $t'$）、または `cubic1d`。 |
| U | 必須 | オンサイト相互作用。 |
| BETA | 必須 | 逆温度。 |
| MU | 0 | 化学ポテンシャル。$t'=0$ では 0 が半充填です。 |
| t, tprime | 1, なし | 最近接ホッピング $t$ と、`square_nnn` での $t'$。符号の定義は [`dca`](../dca#dca-プログラム) と同じです。 |
| kpts | 32 | 各方向の運動量の数。[下記](#振動数と運動量)を参照。 |
| MAX_IT | 10 | DMFT の反復回数。 |
| MAX_TIME | 300 | DMFT の反復 1 回あたりの秒数。 |
| SWEEPS | なし | DMFT の反復 1 回あたりの、各 MPI プロセスのモンテカルロスイープ数。[下記](#時間とスイープ数)を参照。 |
| vertex_factor | 12 | ステップ 2（バーテックスのための測定）の長さ。DMFT の反復 1 回を単位とします。 |
| NOMEGA4 | 64 | バーテックスの正のフェルミオン振動数の数。[下記](#振動数と運動量)を参照。 |
| NOMEGA4_BOSE | 8 | バーテックスの正のボソン振動数の数。 |
| df_sc_mix | 0.5 | 双対フェルミオンの反復を始めるときの混合係数。各反復での新しいグリーン関数の割合で、0 より大きく 1 以下です。 |
| update_df_mixing | true | 反復が周期的に振動する場合、`opendf` がこの混合係数を自動的に小さくします。`false` にすると固定されます。 |
| SEED | 1 | 乱数の種。 |
| processes | 1 | MPI プロセス数。`ctaux` と、`opendf` の DF ループのために `mpirun -n` に渡されます。MPI 付きでビルドした ALPS が必要です。 |

プログラム `dmft`、`dca`、`ctaux` と共通の名前は同じ意味です。接頭辞付きの `sc.MAX_IT`、`ctaux.SWEEPS`、`ctaux.NOMEGA4`、`ctaux.NOMEGA4_BOSE`、`dca.L`（= `kpts`）も使えます。`opendf` を単独で使う場合、$t'$ の名前は `tp` です。

デフォルト値での計算には 2 時間近くかかります。`nohup opendf_run params.ini &` で開始すると、ログアウトしても計算は続きます。

- DMFT の表の数値がまだ一方向にずれ続けている場合は**より大きい `MAX_IT`** が、ばらついている場合は**より長い `MAX_TIME`** が必要です。
- 双対フェルミオンの結果が `SEED` によって目に見えて変わる場合は、**より大きい `vertex_factor`** が必要です。低温ではより多くの振動数が必要になり、スイープ 1 回の時間も長くなります。ステップ 2 と 3 だけをやり直すには、`vertex` と `df` の名前を変えてから、たとえば `opendf_run params.ini --vertex_factor=30` でもう一度開始します。
- `MU` の代わりに**密度を固定する**には、`sc.ADJUST_MU = true` と `sc.TARGET_DENSITY`（たとえば `0.9`）を設定します。この場合、ループにはより多くの反復が必要です。得られた $\mu$ は最後のまとめに表示されます。
- `dca`、`ctaux`、`opendf` の**その他のパラメータ**も指定できます。たとえば `df_sc_iter` は双対フェルミオンの反復の最大回数です。`opendf_run` は `ctaux.FOURPOINT_BINNING = false` を設定します。これによりステップ 2 は速くなりますが、2 粒子グリーン関数の誤差棒は信頼できなくなります。`opendf` はこの誤差棒を使いません。必要な場合は `true` にしてください。
- **混合**：`df_sc_mix` を `params.ini` またはコマンドラインで設定します。低温では、双対フェルミオンの反復が収束する前に、周期的に振動したり、ラダーが発散する段階を通ったりすることがあります。その場合、`opendf` は混合係数を自動的に小さくします。それでも時間がかかるときは、`df_sc_mix = 0.2` を試してください。高温では `df_sc_mix = 1` のほうが速く、結果は同じです。このステップだけをやり直すには、`df` の名前を変えてから `opendf_run params.ini --stage=df --df_sc_mix=0.2` を実行します。

どのパラメータも、`opendf_run params.ini --U=3` のようにコマンドラインで上書きできます。

### 時間とスイープ数

通常は時間 `MAX_TIME` を設定します。プロセスを増やすと、その分だけ多くのスイープが行われます。`SWEEPS` も指定すると、先に達した上限で反復が終わります。`SWEEPS` だけを指定し、ファイルに `MAX_TIME` を書かなければ、結果は再現可能です。時間の上限がある場合、結果は実行のたびに統計誤差の範囲で変わります。ステップ 2 では、両方の上限がそれぞれ `vertex_factor` 倍になります。`vertex_time` と `vertex_sweeps` を使うと、上限を直接設定できます。

出力には、全プロセスの合計のスイープ数が表示されます（`~` は推定値）。速さは `BETA` と `U` によります。$U/t=2$、`BETA = 3` では、1 コア（Ryzen 7 5800X）でステップ 1 のスイープが毎秒約 12,700 回行われます。ステップ 2 では、`NOMEGA4 = 10`、`NOMEGA4_BOSE = 4` で毎秒 9,000 から 10,000 回ですが、デフォルトの 64 と 8 では約 340 回にすぎません。**この場合、スイープ 1 回にステップ 1 の約 35 倍の時間がかかります。そのため、ステップ 2 には `vertex_factor` で設定する長い時間が必要です。**

### 振動数と運動量

| グリッド | デフォルト | `BETA = 3` での範囲 | `BETA = 10` での範囲 |
| :--- | :------ | :-------------------- | :------------- |
| `NOMEGA4 = 64` | フェルミオン振動数 128 個、$n=-64\ldots63$ | $\lvert\omega_n\rvert \le 133\,t$ | $40\,t$ |
| `NOMEGA4_BOSE = 8` | ボソン振動数 17 個、$m=-8\ldots8$ | $\lvert\Omega_m\rvert \le 17\,t$ | $5\,t$ |
| `kpts = 32` | $32\times32$ 個の運動量、DMFT と `opendf` で共通 | | |

- **低温ではより多くの振動数が必要です。** 振動数の数が同じなら、カバーできるエネルギー範囲は温度を下げるほど狭くなるからです。`NOMEGA4_BOSE` は主に $\mathrm{Re}\,\Sigma$ に影響します。
- **コスト**：`NOMEGA4` を 2 倍にすると、同じスイープ数でステップ 2 の時間は約 4 倍になり、`opendf` の時間はあるテストで 6.5 倍になりました。`NOMEGA4_BOSE` を 3 から 8 に増やすと、ステップ 2 の時間はほぼ 2 倍になります。
- 磁気秩序の近くと低温では、**`kpts` を大きくしてください**。正方格子では $5\,\beta t$ 以上、1 次元鎖では $8\,\beta t$ 以上にします。これより小さいと、$\mathbf k$ についての和のとり方が異なる `dca` と `opendf` の結果が一致しないことがあり、`opendf_run` はより大きい値を提案します。`kpts` は偶数でなければなりません。4 の倍数なら $(\pi/2,\pi/2)$ がメッシュに含まれます。$U/t=2$、$\beta t=14$、半充填では、$(\pi/2,\pi/2)$ での $\mathrm{Im}\,\Sigma(i\omega_0)$ は `kpts = 32` で $-0.061\,t$、80 で $-0.052\,t$ です。メッシュが粗すぎると、金属的な自己エネルギーが絶縁体的に見えることさえあります。
- DMFT のグリッドである `N` と `NMATSUBARA` は、`BETA`、`U`、`t` から自動的に設定されます。

## 段階ごとの実行、再開、計算機クラスター

**1 段階ずつ実行する。** `--stage=dmft`、`--stage=vertex`、`--stage=df` は、それぞれステップ 1、2、3 だけを実行します。結果は同じ名前のディレクトリに入ります。`--dry-run` は、何が実行されるかを表示します。

**途中で止まったとき**は、同じコマンドをもう一度実行してください。完了した段階と DMFT の反復は残ります。ソルバーは終了時にだけ結果を保存するので、中断されたものは最初からやり直しになります。

**パラメータの組ごとに新しいディレクトリを使ってください。** ディレクトリが別のパラメータで計算されたものである場合、`opendf_run` は停止して違いを示します。最後のほうのステップだけをやり直すには、そのディレクトリの名前を変えます。次の例では、静的なゆらぎだけで `opendf` をもう一度実行します：

```ShellSession
mv df df_all
opendf_run params.ini --stage=df --nbosonic=1
```

同様に、`vertex` と `df` の名前を変えれば、より大きい `MAX_IT` で DMFT ループを続けられます。

### 計算機クラスターでの実行

ALPS を MPI 付きでビルドしておく必要があります。`opendf_run` は、`mpirun` や `srun` を付けずに 1 回だけ起動してください。並列プログラムは `opendf_run` が起動します：

```ShellSession
opendf_run params.ini --processes="$SLURM_NTASKS" --launcher=srun
```

Slurm 用のスクリプト <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/job.sh" data-filename="job.sh" target="_blank" rel="noopener">`job.sh`</a> は、すべてを 1 つのジョブで実行することも、段階ごとに 1 つのジョブで実行することもできます。このスクリプトは `srun` の代わりのプログラムでテストしたもので、Slurm の下ではまだ実行していません。ジョブの制限時間は (`MAX_IT` + `vertex_factor`) × `MAX_TIME` より長くしてください。

**`opendf` のプロセスの使い方。** `opendf` は、ボソン振動数と運動量 $\mathbf q$ の組をプロセスに割り振ります。対称性で結ばれる運動量は 1 つと数え、正方格子の $32\times32$ では 153 個です。そのため、プロセス数はボソン振動数の数より多くできます。また、`NOMEGA4_BOSE` を大きくすると、効率よく並列化できる計算が増えます。起動とファイルの読み書きは分割されず、どのプロセスもすべてのデータを持ちます。$64\times64$ 個の運動量、`NOMEGA4 = 32`、`NOMEGA4_BOSE = 4` では、`opendf` は 1 コアで 63 s、4 コアで 17 s、8 コアで 9.2 s かかりました（`df_sc_mix = 1` で測定。この温度では、デフォルトの 0.5 のほうが多くの反復を必要とします）。

## 結果

すべての結果は `df/df.h5` のグループ `/df` にあります。多くの場合に必要なのは次のものです：

| **パス** | **内容** |
| :------- | :---------- |
| `status/` | 何が有効か。[下記](#結果は信頼できるか)を参照 |
| `sigma_lat`, `glat` | $\Sigma(\mathbf k, i\omega_n)$ と $G(\mathbf k, i\omega_n)$ |
| `sigma_dmft` | DMFT の $\Sigma(i\omega_n)$ |
| `spin_susc_full_W<Ω>_k`, `charge_susc_full_W<Ω>_k` | $\mathbf q$ の関数としての感受率。静的なものは `W0.000000` |
| `spin_eigenvalue_W<Ω>_k`, `charge_eigenvalue_W<Ω>_k` | 系が波数 $\mathbf q$ の秩序にどれだけ近いか。1 で不安定になります |

そのほかは [README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md#output) にまとめられています。`full` の付かない `spin_susc` と `charge_susc` は使わないでください。これらは感受率の一部にすぎず、負になることもあります。

どの関数も、`data` と `grids/<i>/values` を持ちます。前者は最後の次元が実部と虚部で、後者は次元 `i` の振動数または運動量です。運動量の範囲は 0 から $2\pi$ です：

```python
import h5py

with h5py.File("df/df.h5", "r") as f:
    status = {name: value[()] for name, value in f["df/status"].items()}
    sigma = f["df/sigma_lat/data"][()]  # (frequency, kx, ky, re/im)
    chi = f["df/spin_susc_full_W0.000000_k/data"][()]  # (qx, qy, re/im)

assert status["converged"] and status["ladder_valid"] and status["susc_valid"]
w0 = sigma.shape[0] // 2    # the first positive frequency
pi = sigma.shape[1] // 2    # the index of k = pi
print("Im Sigma at (pi, 0):", sigma[w0, pi, 0, 1])
print("spin susceptibility of n_up - n_dn at (pi, pi):", 4 * chi[pi, pi, 0])
```

### 感受率の規格化

- `spin_susc_full` は $\int_0^\beta d\tau\, \langle S_z(\tau) S_z\rangle$ です。**4 倍する**と、$m = n_\uparrow - n_\downarrow = 2S_z$ の感受率になります。
- `charge_susc_full` は $\frac12 \int_0^\beta d\tau\, \langle \delta n(\tau)\, \delta n\rangle$ です。**2 倍する**と、$n = n_\uparrow + n_\downarrow$ の感受率になります。

### 結果は信頼できるか

| `/df/status` の項目 | 正常な値 | 意味 |
| :---- | :--------- | :------ |
| `converged` | 1 | 双対フェルミオンの反復が収束しました。収束していない場合は、結果が警告付きで保存されていても使わないでください。 |
| `ladder_valid` | 1 | ラダーが収束しています。つまり、自己エネルギーは意味のある有限の和です。 |
| `susc_valid` | 1 | 感受率についても同様です。 |
| `max_eigenvalue` | 1 未満 | 1 になると、ラダーは収束しなくなります。1 に近いと、すべての誤差が増幅されます。 |
| `dmft_mismatch` | 1e-3 未満 | 入力が、収束した DMFT の解からどれだけ離れているか。統計ノイズや、小さすぎる [`kpts`](#振動数と運動量) によっても大きくなります。 |

これらの項目からは、結果の精度はわかりません。[下記](#既知の制限と精度)を参照してください。

**ラダーが収束しない場合**、`opendf_run` は終了コード 2 で停止し（その他のエラーはすべて 1）、ステータス（グループ `status/`）だけを `df.partial/df.h5` に保存します。多くの場合、DMFT の解が反強磁性に対して不安定になっています。温度を上げるか、$U$ を小さくしてください。計算時間が短すぎることが原因の場合もあります。

**初期の反復でラダーが発散したという警告**は、最終結果が有効（`ladder_valid` が 1）なら無害です。`opendf` は反復の途中で発散を検出すると、100 回の繰り返しで打ち切ったラダー級数を使って続行します。通常はこれで、ラダーが収束する解に戻ります。打ち切った級数にまだ依存している結果は、収束する前に計算が止まった場合も含めて無効と判定され、保存されません。そのような計算を保存するには、`allow_bs_divergence = 1` を設定してください。

このような警告が出たら、別の `df_sc_mix` で計算をやり直してください。同じ解が得られることを確かめてください。`ladder_valid` は、解が一意かどうかも、因果律を満たすかどうかも調べないからです。ある $\omega > 0$ で $\mathrm{Im}\,G(\mathbf k, i\omega) > 0$ となる場合、`opendf` は警告を出します。

## 既知の制限と精度

- 1 バンド、常磁性相、局所的な相互作用だけを扱います。
- 含まれるのは `NOMEGA4` と `NOMEGA4_BOSE` で決まる振動数だけで、残りに対する補正はありません。

**双対フェルミオンの結果の精度を確実に見積もる方法はありません。** `opendf` は誤差棒も出力しません。パラメータと DMFT の入力の質を変えた計算を、それぞれ別のディレクトリで行い、結果が変わらないことを確かめてください：

- **振動数と運動量**：`NOMEGA4`、`NOMEGA4_BOSE`、`kpts`
- **DMFT の入力**：`MAX_TIME`、`MAX_IT`、`vertex_factor`、および統計誤差を見るための `SEED`

結果が安定していても、双対フェルミオン近似そのものの良さを示すことにはなりません。

## プログラムの連携

3 つのプログラムと、やり取りされるファイルは次のとおりです：

| プログラム | 役割 | 読み込み | 書き出し |
| :------ | :--- | :---- | :----- |
| [`dca`](../dca) | DMFT ループ（1 サイトの DCA）。反復ごとに `ctaux` を起動 | 前の反復の `G0_next.h5` | 次の反復の浴 `G0_next.h5`、および `Greens_0.h5` の $G$、$\mathcal G_0$、$\Sigma$ |
| `ctaux` | 不純物問題をモンテカルロ法で解く。ステップ 2 では 2 粒子グリーン関数 $G_4$ も測定 | `dca` からの $\mathcal G_0$ | `sim.h5` |
| `opendf` | $G$ と $G_4$ からバーテックスを計算し、続いて双対フェルミオンの結果を計算 | `vertex/sim.h5`, `vertex/Greens_0.h5` | `df/df.h5` |

$G_4$ を測定すると、モンテカルロの 1 サンプルあたりの時間が数倍になります。そのため、DMFT は $G_4$ を測定せずに収束させます。

**手動で続ける。** どのディレクトリにも、パラメータファイル（`dca.ini` または `opendf.ini`）、コマンド（`command.sh`）、ログがあります。これらのファイルを、元のディレクトリと並ぶ新しいディレクトリにコピーして編集し、そこで `sh command.sh` を実行します。次の例では、別の乱数の種で $G_4$ をもう一度測定し、2 つの計算を平均します：

```ShellSession
mkdir vertex2
cp vertex/dca.ini vertex/command.sh vertex2/
sed -i 's/^SEED = .*/SEED = 101/' vertex2/dca.ini
(cd vertex2 && sh command.sh)
opendf --lattice=square --kpts=32 --input=vertex/sim.h5,vertex2/sim.h5 --output=df2.h5
```

`opendf_run` は $G$、$\Sigma$、$G_4$ を 1 つの計算から取ります。感受率にはこれが最適です。手動では、$G$ と $\Sigma$ を別の計算から取ることもできます。`opendf` は、他の不純物ソルバーで計算したデータも入力として読み込めます。その場合は、三角格子、3 次元立方格子、4 次元超立方格子も使えます。[README](https://github.com/ALPSim/ALPS/blob/master/src/apps/dmft/opendf/README.md) を参照してください。

## 参考文献

OpenDF は Andrey E. Antipov が開発し、James LeBlanc、Yang Yu、GitHub ユーザーの kpwh23 が貢献しました（[CQMP/opendf](https://github.com/CQMP/opendf)）。Tobias Wolf が ALPS に組み込み、数値計算の一部を修正しました。そのため、結果は元のプログラムとわずかに異なります。

`opendf_run` で得た結果を発表するときは、[論文](../../../pubs/papers/)のページにある ALPS のリリース論文と、`vertex/dca.log` および `df/opendf.log` の冒頭に挙げられている論文を引用してください。

- A. N. Rubtsov, M. I. Katsnelson and A. I. Lichtenstein, Dual fermion approach to nonlocal correlations in the Hubbard model, [Phys. Rev. B 77, 033101 (2008)](https://doi.org/10.1103/PhysRevB.77.033101).
- H. Hafermann, G. Li, A. N. Rubtsov, M. I. Katsnelson, A. I. Lichtenstein and H. Monien, Efficient perturbation theory for quantum lattice models, [Phys. Rev. Lett. 102, 206401 (2009)](https://doi.org/10.1103/PhysRevLett.102.206401).
- A. E. Antipov, J. P. F. LeBlanc and E. Gull, opendf – an implementation of the dual fermion method for strongly correlated systems, [Physics Procedia 68, 43 (2015)](https://doi.org/10.1016/j.phpro.2015.07.107).
