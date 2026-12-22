---
title: 動的クラスター近似
linkTitle: DCA
description: "dca プログラム：ハバード模型に対する動的クラスター近似の自己無撞着ループ。"
math: true
weight: 10
---

動的クラスター近似（DCA）は、動的平均場理論（DMFT）を 1 サイトから $N_c$ サイトのクラスターへ拡張したものです。ブリルアンゾーンを各クラスター運動量 $K$ の周りの $N_c$ 個のパッチに分け、各パッチ内で自己エネルギーを一定とみなします：$\Sigma(k, i\omega_n) \approx \Sigma(K, i\omega_n)$。クラスター内の短距離相関は厳密に扱われ、それより長距離の相関は平均場として扱われます。$N_c = 1$ では DCA は 1 サイトの DMFT に一致し、$N_c$ を大きくすると格子模型の厳密解に近づきます。

自己無撞着ループの各反復では次を行います：

1. 各パッチで格子グリーン関数を**粗視化**します：
   $$\bar G(K, i\omega_n) = \frac{N_c}{N} \sum_{\tilde k} \frac{1}{i\omega_n + \mu - \varepsilon_{K + \tilde k} - \Sigma(K, i\omega_n)}$$
   ここで $\tilde k$ はパッチ内の運動量を動きます。
2. クラスターの**浴**を求めます：$\mathcal G_0(K, i\omega_n)^{-1} = \bar G(K, i\omega_n)^{-1} + \Sigma(K, i\omega_n)$。
3. $\mathcal G_0$ と相互作用 $U$ に対する**クラスター不純物問題を解き**、クラスターのグリーン関数 $G(K, i\omega_n)$ を得ます。
4. **自己エネルギーを更新**します：$\Sigma(K, i\omega_n) = \mathcal G_0(K, i\omega_n)^{-1} - G(K, i\omega_n)^{-1}$。

$G$ が変化しなくなるとループは終わります。

## `dca` プログラム

`dca` は、最近接ホッピング $t$ と次近接ホッピング $t'$ をもつハバード型模型に対して、1 次元・2 次元・3 次元のクラスター上でこのループを実行します。分散関係は次のとおりです：

| 次元 | $\varepsilon_k$ |
| :-- | :-- |
| 1 | $-2t\cos k - 2t'\cos 2k$ |
| 2 | $-2t(\cos k_x + \cos k_y) - 4t'\cos k_x \cos k_y$ |
| 3 | $-2t(\cos k_x + \cos k_y + \cos k_z) - 4t'(\cos k_x \cos k_y + \cos k_y \cos k_z + \cos k_x \cos k_z)$ |

つまり $t'$ は、1 次元では鎖に沿った第 2 近接、2 次元では各正方形の両方の対角線、3 次元では面対角線上のホッピングです。`dca` は次の 4 つの枠組みに対応しています：

| 枠組み | パラメータ | 用途 |
| :-- | :-- | :-- |
| 常態 | （デフォルト） | 常磁性で超伝導でない解 |
| 反強磁性の 2 倍単位胞 | `dca.AFM_SELFCONSISTENCY = true` | ネール秩序。2 部グラフのクラスターが必要です |
| 電荷秩序の 2 倍単位胞 | `dca.CO_SELFCONSISTENCY = true` | チェッカーボード型の電荷秩序。2 部グラフのクラスターが必要です |
| 超伝導（南部表示） | `sc.NAMBU = true` | d 波対形成 |

`dca` 自体は不純物ソルバーを含みません。各反復で `solver.SOLVER` に指定されたソルバープログラムを実行します（下の[不純物ソルバー](#不純物ソルバー)を参照）。

{{< callout type="warning" >}}
**ALPS 3.1.0 には `dca` 用のクラスターソルバーがありません。** ALPS の不純物ソルバー（`hybridization`、`interaction`、`ct-hyb-segment`、`hirschfye`）は [`dmft`](../dmft) プログラム用の 1 サイトソルバーで、`dca` との組み合わせはテストされていません。下記のインターフェースに従うクラスターソルバーが必要です。CT-AUX クラスターソルバー `ctaux` は、次のリリースに向けて ALPS の開発版に追加されています。
{{< /callout >}}

## クラスター

クラスターは ALPS のソースの `src/apps/dmft/dca/libcluster/` にある 3 つのファイルで定義されています：

- `cluster.xml`：2 次元の Betts クラスター。`Betts2D-1A`（1 サイト）から `Betts2D-4A`、`Betts2D-8A`、… を経て `Betts2D-256A` まで。`cluster3d.xml` の `Betts3D` と `Kent3D` クラスター、および他のどのファイルにもない 3 次元の `Fuchs3D` クラスター（`Fuchs3D-46B` から `Fuchs3D-1000B` まで）も含みます。
- `cluster1d.xml`：鎖。`Chain1D_1` から `Chain1D_16` まで。
- `cluster3d.xml`：3 次元クラスター。`Betts3D-1A` から `Betts3D-36A` まで、および `Kent3D-8A` から `Kent3D-102A` まで。

`dca.LATTICE` はクラスター名、`dca.SITES` はそのサイト数（名前に含まれる数）、`dca.LATTICE_LIBRARY` はファイルへのパスです。ソースからインストールすると、ファイルはインストール先の `share/alps/dca` に置かれます。pip でインストールした `pyalps` パッケージには含まれていないので、必要なファイルをリリースからダウンロードしてください。例：

```ShellSession
curl -LO https://raw.githubusercontent.com/ALPSim/ALPS/v3.1.0/src/apps/dmft/dca/libcluster/cluster.xml
```

## パラメータファイル

`dca` は INI 形式のパラメータファイルを読み込みます。次の例は、4 サイトの Betts クラスターを $\beta t = 10$ で計算します。$t' = 0$ のとき、`ctaux` のように相互作用を粒子正孔対称な形 $U(n_\uparrow n_\downarrow - (n_\uparrow + n_\downarrow)/2)$ で書くソルバーでは、`MU = 0` がハーフフィリングです：

```ini
BETA = 10
MU = 0
U = 4
t = 1
N = 1000
NMATSUBARA = 500
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_omega_in
dca.G0_OMEGA_OUTPUT = G0_omega_out
sc.MAX_IT = 20
solver.SOLVER = /path/to/your/cluster/solver
```

次のように実行します：

```ShellSession
dca parm.ini
```

どのパラメータもコマンドラインで与えることができます。例：`dca parm.ini --U=6`。`dca --help` で全パラメータの一覧が、`dca --citations` で引用すべき論文が表示されます。

## パラメータ

### 模型と離散化

| **名前** | **説明** |
| :------- | :-------------- |
| BETA | 逆温度。 |
| MU | 化学ポテンシャル。 |
| U | オンサイト相互作用。`dca` は $G$ の高周波の裾に、ソルバーは相互作用に使います。 |
| V | 最近接相互作用。$G$ の裾に使われます（デフォルト 0）。 |
| t | 最近接ホッピング。 |
| tprime | 次近接ホッピング（デフォルト 0）。 |
| N | 虚時間の点の数。 |
| NMATSUBARA | 松原振動数の数。 |
| FLAVORS | スピンまたは対角軌道の数（デフォルト 2）。 |

### クラスターと枠組み

| **名前** | **説明** |
| :------- | :-------------- |
| dca.LATTICE | クラスター名。例：`Betts2D-4A`。 |
| dca.LATTICE_LIBRARY | クラスター定義ファイルへのパス。 |
| dca.SITES | クラスターのサイト数。 |
| dca.L | 粗視化で使う、パッチあたり各方向の格子運動量の数。偶数でなければなりません（シンプソン則）。 |
| dca.AFM_SELFCONSISTENCY | 反強磁性の 2 倍単位胞（デフォルト false）。 |
| dca.H_INIT, dca.H | 交替磁場。最初の反復のみ、および毎反復（デフォルト 0）。 |
| dca.CO_SELFCONSISTENCY | 電荷秩序の 2 倍単位胞（デフォルト false）。 |
| dca.MU_STAG_INIT, dca.MU_STAG | 交替化学ポテンシャル。最初の反復のみ、および毎反復（デフォルト 0）。 |
| sc.NAMBU | 南部空間での超伝導の計算（デフォルト false）。 |
| dca.ETA1_INIT, dca.ETA2_INIT, dca.ETA1, dca.ETA2 | d 波対形成場。最初の反復のみ、および毎反復（デフォルト 0）。 |

`_INIT` の場は最初に対称性を破るためのもので、最初の反復の後に切られます。そのため、秩序が残ればそれは自発的なものです。これらは最初の $G_0$ にしか入らないため、`dca.G0_OMEGA_INPUT` がすでに存在するときは無視されます。

### 自己無撞着ループ

| **名前** | **説明** |
| :------- | :-------------- |
| dca.G0_OMEGA_INPUT | 初期の $\mathcal G_0$ のファイル。必須です。ファイルが存在しない場合、`dca` は `dca.INITIAL_G0` から始め、その初期の $\mathcal G_0$ をこのファイルに書き込みます。 |
| dca.G0_OMEGA_OUTPUT | 各反復の後に、`dca` が次の反復用の $\mathcal G_0$ を書き込むファイル。必須です。 |
| dca.INITIAL_G0 | 入力ファイルがない場合の初期の $\mathcal G_0$：`FREE`（粗視化した非相互作用格子、デフォルト）または `ISOLATED`（孤立クラスター）。 |
| sc.MAX_IT | 反復の最大回数（デフォルト 1000）。 |
| sc.SELFCONSISTENCY_CONVERGENCE | 反復間の $G$ の変化がこの値より小さくなると停止します（デフォルト $10^{-10}$）。 |
| sc.ADJUST_MU, sc.TARGET_DENSITY | 目標の密度になるよう、毎反復で MU を調整します（デフォルト false）。 |
| sc.SPIN_SYMMETRIZATION | ソルバーを呼ぶたびに上向きと下向きのスピンを平均します（デフォルト true）。 |
| sc.WRITE_ITERATIONS | 各反復のグリーン関数を書き出します（デフォルト true）。 |

### ソルバー

| **名前** | **説明** |
| :------- | :-------------- |
| solver.SOLVER | 不純物ソルバーを起動するコマンド。シェルで実行されるので、MPI ランチャーを含めることができます。例：`mpirun -np 12 ctaux`。 |
| solver.INFILE_H5GF | `dca` が $\mathcal G_0$ をソルバーに渡すファイル（デフォルト `alps_solver_in.h5gf`）。 |
| solver.OUTFILE_H5GF | ソルバーが $G$ を返すファイル（デフォルト `alps_solver_out.h5gf`）。 |

## 不純物ソルバー

各反復で `dca` は、パラメータを `/parameters` に、$\mathcal G_0(K, i\omega_n)$ を `/G0` に、$\mathcal G_0(K, \tau)$ を `/G0_tau` に、ALPS のグリーン関数 HDF5 形式で `solver.INFILE_H5GF` に書き込みます。その後、次を実行します：

```ShellSession
<solver.SOLVER> <parameter file> [--NAME=value ...] --MU=<mu>
```

パラメータファイルとコマンドラインのパラメータは `dca` と同じもので、`<mu>` は現在の化学ポテンシャルです。ソルバーは $G(K, i\omega_n)$ を `/G_omega` に、$G(K, \tau)$ を `/G_tau` に、$\mathcal G_0$ と同じメッシュで `solver.OUTFILE_H5GF` に書き込まなければなりません。どちらのファイルも各反復の後に削除されます。

本物のソルバーを使う前に設定を確かめるには、`U = 0` で、$G = \mathcal G_0$ を返す代用ソルバーを使って実行します。これはその場合の厳密な答えです。`dca` は 2 回の反復で、自己エネルギーがゼロのまま停止するはずです：

```python
#!/usr/bin/env python3
# U = 0 用の代用ソルバー：G = G0 を返す。h5py が必要。
import h5py

with h5py.File("alps_solver_in.h5gf", "r") as fin, h5py.File("alps_solver_out.h5gf", "w") as fout:
    fin.copy("G0", fout, "G_omega")
    fin.copy("G0_tau", fout, "G_tau")
```

## 出力

`dca` は各反復で $G$ の変化を表示し、変化が `sc.SELFCONSISTENCY_CONVERGENCE` を下回ったために停止したのか、`sc.MAX_IT` 回の反復の後に停止したのかを示します。通常は決まった回数だけ反復し、収束は後で出力から判断します。相転移の近くではループの収束が遅く、相転移から離れた場合よりずっと多くの反復が必要です。

`sc.WRITE_ITERATIONS = true` のとき、反復 `n` はテキストファイル `G0_omega_n`、`G0_tau_n`、`G_omega_n`、`G_tau_n`、`selfenergy_n` を書き出し、3 つの松原関数 $G$、$G_0$、$\Sigma$ を `Greens_n.h5` に書き込みます。松原関数はスピンとクラスターの点群について対称化されています。`G_tau_n` はソルバーが返したままの $G(\tau)$ です。

計算を続けるには、`dca.G0_OMEGA_INPUT` を前回の `dca.G0_OMEGA_OUTPUT` にして `dca` を再び実行します。`dca` は、`BETA`、`NMATSUBARA`、クラスター、`FLAVORS` が異なる計算のファイルを受け付けません。`sc.MAX_IT = 1` とし、入力と出力に同じファイルを指定すると、`dca` を呼ぶたびに 1 回の反復が前回の続きとして実行されます。これにより、反復ごとに乱数の種などのソルバーのパラメータを変えることができます。

{{< callout type="info" >}}
計算はそれぞれ別のディレクトリで実行してください。`dca.G0_OMEGA_INPUT` が存在すると、`dca` はそこから計算を始めます。ファイルを書いた後に `U`、`MU` など `dca` が確認しないパラメータを変えた場合でも同じです。
{{< /callout >}}

## 参考文献

`dca` で得た結果を発表するときは、[論文](../../../pubs/papers/)のページにある ALPS のリリース論文と、[実装論文とアルゴリズム論文](../../../pubs/refs/#dca)のページで `dca` に挙げられている論文を引用してください。

- M. H. Hettler, A. N. Tahvildar-Zadeh, M. Jarrell, T. Pruschke and H. R. Krishnamurthy, Nonlocal dynamical correlations of strongly interacting electron systems, Phys. Rev. B 58, R7475 (1998).
- T. Maier, M. Jarrell, T. Pruschke and M. H. Hettler, Quantum cluster theories, Rev. Mod. Phys. 77, 1027 (2005).
- E. Gull, O. Parcollet, P. Werner and A. J. Millis, Momentum-sector-selective metal-insulator transition in the eight-site dynamical mean-field approximation to the Hubbard model in two dimensions, Phys. Rev. B 80, 245102 (2009).
- E. Gull, O. Parcollet and A. J. Millis, Superconductivity and the pseudogap in the two-dimensional Hubbard model, Phys. Rev. Lett. 110, 216405 (2013).
