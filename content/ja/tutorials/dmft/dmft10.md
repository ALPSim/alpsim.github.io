---
title: DMFT-10 双対フェルミオン
math: true
toc: true
---

## OpenDF による DMFT を超えた空間相関

半充填の正方格子ハバード模型は、低温で波数 $\mathbf Q = (\pi,\pi)$ の強い反強磁性ゆらぎを持ちます。このゆらぎは電子を散乱し、散乱の強さは電子の運動量に依存します。フェルミ面上では、自己エネルギーはアンチノード $(\pi,0)$ でノード $(\pi/2,\pi/2)$ より大きくなります。単一サイト DMFT では自己エネルギーがすべての運動量で同じなので、この違いは得られません。

このチュートリアルでは、双対フェルミオン（dual fermion）法（[Rubtsov *et al.* (2008)](https://doi.org/10.1103/PhysRevB.77.033101)、[Hafermann *et al.* (2009)](https://doi.org/10.1103/PhysRevLett.102.206401)）を使って、DMFT の解にこのゆらぎを取り入れます。結果として、自己エネルギー $\Sigma(\mathbf k, i\omega_0)$ と静的スピン感受率 $\chi(\mathbf q)$ が得られます。計算全体にかかる時間は 1 コアで約 4 分です。

{{< callout type="info" >}}
これらのプログラムは ALPS 3.1.0 には含まれていません。CMake オプション `-DALPS_ENABLE_NFFT=ON` を付けて [`master` ブランチをソースからビルド](../../../start/source)してください。ライブラリ FFTW と NFFT（Ubuntu では `libfftw3-dev` と `libnfft3-dev`）も必要です。チュートリアルのファイルは `cmake --install <build directory> --component tutorials` でインストールします。解析には Python と `numpy`、`h5py`、`matplotlib` が必要です。
{{< /callout >}}

### 模型

正方格子上のハバード模型を扱います。

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

分散関係は $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y)$ で、$U/t=2$、$T/t=1/3$ とします。相互作用をこの形に書くと、$\mu=0$ が半充填になります。[Schäfer *et al.* (2021)](https://doi.org/10.1103/PhysRevX.11.011058) は、この $U$ で、双対フェルミオンを含む多くの手法を比較しています。

DMFT は格子を、混成関数 $\Delta(i\omega_n)$ で表される浴の中の、1 個の相互作用サイトで置き換えます。双対フェルミオン法はこの解から出発し、DMFT が取り入れていない差 $\varepsilon_{\mathbf k} - \Delta(i\omega_n)$ を摂動として扱います。この展開での相互作用が**バーテックス**です。バーテックスは DMFT の不純物上の 2 つの電子の有効相互作用で、不純物の 2 粒子グリーン関数から計算します。ここではラダー近似を使います。この近似は、スピンや電荷のゆらぎを生み出す 2 粒子の繰り返し散乱を含み、より複雑な過程は無視します。

### `opendf_run` の役割

`opendf_run` は ALPS に付属するスクリプトです。1 つのパラメータファイルから ALPS の各プログラムを自動で実行します。計算は 3 つのステップからなります：

1. プログラム `dca` がソルバー `ctaux` を使って DMFT を収束させます（ディレクトリ `dmft/`）。
2. 同じプログラムで長めの反復をもう 1 回行い、2 粒子グリーン関数を測定します（`vertex/`）。
3. 続いて `opendf_run` が、その結果に対して ALPS の `opendf` を実行します（`df/`）。

スクリプト自体は物理の計算をしません。ファイルとパラメータを次のプログラムに渡し、3 つのディレクトリに保存するだけです。

### パラメータファイル

ファイル <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/params.ini" data-filename="params.ini" target="_blank" rel="noopener">`params.ini`</a> に計算全体が記述されています：

```ini
lattice = square
U = 2
t = 1
BETA = 3
MU = 0                   # half filling
kpts = 32

MAX_IT = 6               # DMFT iterations
MAX_TIME = 18            # seconds per DMFT iteration
vertex_factor = 8        # the four-point run is 8 times as long: 144 seconds
NOMEGA4 = 10             # fermionic frequencies of the vertex
NOMEGA4_BOSE = 4         # bosonic frequencies of the vertex
SEED = 21

# MPI processes: passed to mpirun -n for ctaux, and for the DF loop of opendf; needs ALPS built with MPI
processes = 1
```

`NOMEGA4` と `NOMEGA4_BOSE` は、ステップ 2 で測定する周波数の数を決めます。ここではフェルミオン周波数が 20 個（$n=-10\ldots9$）、ボソン周波数が 9 個（$m=-4\ldots4$）です。このステップでのモンテカルロスイープ 1 回のコストは、`NOMEGA4` とともに急速に増えます。計算を短くするため、デフォルトの 64 ではなく 10 を使います。

`MAX_TIME` が固定するのは時間であり、スイープ数ではありません。そのため、得られる数値は以下のものとわずかに異なります。`MAX_TIME` の代わりに `SWEEPS` を使うと、結果は再現可能になります（[詳細](../../../documentation/methods/dmft/opendf#時間とスイープ数)）。

### シミュレーションの実行

空のディレクトリで始めます：

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dmft10 && cd dmft10
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/* .
opendf_run params.ini
```

最後の行の末尾に `--processes=4` を付けると、プログラムは 4 コアで動きます。

ステップ 1 で DMFT を収束させます：

```text
square lattice, U = 2, t = 1, BETA = 3, MU = 0

DMFT: 6 iterations of 18 s, in dmft/
  iteration   Im Sigma(iw0)   change of the bath        sweeps
          1        -0.10065                             236800
          2        -0.10466              0.01924        237384
          3        -0.10627              0.00084        233192
          4        -0.10499              0.00063        236796
          5        -0.10503              0.00040        231208
          6        -0.10407              0.00025        239192
  Settled: in each of the last two iterations the bath (1/G0 at the ten lowest frequencies)
  changed by less than 0.02 t, and Sigma(iw0) by less than 5 % or 0.005 t.
```

`change of the bath` の列は、統計ノイズ程度になるまで小さくなる必要があります。ここでは 2、3 回の反復で十分ですが、温度が低い場合や $U$ が大きい場合はより多くの反復が必要です。`Settled` は偶然表示されることもあるので、必ず表も確認してください。ステップ 2 で 2 粒子グリーン関数を測定し、ステップ 3 で `opendf` を実行します：

```text
Four-point measurement: one iteration of 144 s (8 x MAX_TIME) from the last bath, in vertex/
  done in 144 s, 1452376 sweeps

OpenDF: runs the ALPS code opendf, in df/
  done in 1 s

  Dual fermion iterations: converged after 14, residual 5.57588e-08
  Ladder: converges, largest leading eigenvalue 0.364616
  Bosonic frequencies in the self-energy: 5 of the 5 non-negative ones of the vertex
  Self-energy at the lowest Matsubara frequency, mu = 0:
    k = (0.500 pi, 0.500 pi): Re 0, Im -0.107879
    k = (1.000 pi, 0.000 pi): Re 0, Im -0.121824
  Largest static susceptibility, with the lattice bubble:
    spin_susc_full 0.432304 at q = (1.000 pi, 1.000 pi)
    charge_susc_full 0.197075 at q = (1.000 pi, 1.000 pi)
    (the susceptibility of n_up - n_dn is 4 times that of spin)
```

双対フェルミオンの反復が収束したことと、警告がないことを確認してください。`Ladder: converges` は、繰り返し散乱の寄与の和が有限であることを示します。これは必須の条件で、満たされない場合、数値に意味はありません。この行の固有値は、系が磁気秩序にどれだけ近いかを表し、1 より小さくなければなりません。結果は `df/df.h5` にあります。

計算を途中で止めた場合は、同じコマンドをもう一度実行すれば続きから再開します。計算機クラスターでは、ジョブスクリプト <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/job.sh" data-filename="job.sh" target="_blank" rel="noopener">`job.sh`</a> を使ってください（[詳細](../../../documentation/methods/dmft/opendf#計算機クラスターでの実行)）。

### 出力データとプロット

スクリプト <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a> は、結果のステータスを調べ、いくつかの運動量での値を表示し、図 `opendf.png` を書き出します：

```bash
python3 analyze.py
```

```text
Status of opendf, df/df.h5
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.365  dmft_mismatch = 3.49e-05

Self-energy at the lowest Matsubara frequency, and static spin susceptibility
                                      df/df.h5
  k or q         Re Sigma  Im Sigma   chi_spin
  (0,0)            -0.0333   -0.0913     0.5448
  (pi,0)            0.0000   -0.1218     0.5085
  (pi,pi)           0.0333   -0.0913     1.7292
  (pi/2,pi/2)       0.0000   -0.1079     0.6982
  DMFT              0.0000   -0.1044           
```

`chi_spin` は $n_\uparrow - n_\downarrow$ の感受率で、保存されている $S_z$ の感受率の 4 倍です。

![(0,0)、(pi,0)、(pi,pi)、(0,0) を結ぶ経路に沿った、最低松原周波数での自己エネルギーの実部と虚部、および静的スピン感受率](/figs/dmft10_dual_fermions.png)

点線が DMFT、曲線が双対フェルミオンの結果です。

- **自己エネルギー。** DMFT では、すべての運動量で同じ値になります。双対フェルミオンでは、$\lvert\mathrm{Im}\,\Sigma\rvert$ はアンチノード $(\pi,0)$ でノード $(\pi/2,\pi/2)$ より 13% 大きくなります。フェルミ面から離れたところでは DMFT より小さくなります。実部は $\varepsilon_{\mathbf k}$ と同じ符号なので、バンド幅を広げます。
- **スピン感受率。** $\mathbf Q=(\pi,\pi)$ の鋭いピークは、反強磁性ゆらぎを示しています。

### まとめと今後の課題

双対フェルミオン法により、DMFT の解から運動量に依存する自己エネルギーが得られます。さらに進めるには、計算ごとに新しいディレクトリを使い、`python3 analyze.py A/df/df.h5 B/df/df.h5` で結果を比較してください。

1. `--BETA=4` で温度を $T/t=0.25$ に下げてください。`Ladder` の行の固有値はどう変わりますか。また、$(\pi,0)$ と $(\pi/2,\pi/2)$ での自己エネルギーの差はどう変わりますか。
2. `--SEED` を別の 3 つの値にして計算を繰り返してください。`opendf` が計算しない、$\Sigma(\pi,0)$ と $\chi(\pi,\pi)$ の統計誤差はどれくらいですか。
3. `--NOMEGA4` を 6、8、10 として、$\chi(\pi,\pi)$ を $1/$`NOMEGA4` に対してプロットしてください。まだどれくらい変化しますか。また、$1/$`NOMEGA4`$\,=0$ に外挿するとどうなりますか。
4. 静的なゆらぎだけを残してください。`df` の名前を変えて、`opendf_run params.ini --stage=df --nbosonic=1` を実行します。$\Sigma$ の実部と虚部のどちらが大きく変わりますか。
5. `--lattice=square_nnn --tprime=-0.25` で次近接ホッピングを加えてください。$\lvert\mathrm{Im}\,\Sigma\rvert$ はどこで最大になりますか。このとき `MU = 0` は半充填ではなくなります。

[リファレンスページ](../../../documentation/methods/dmft/opendf)では、パラメータ、出力、制限を説明しています。
