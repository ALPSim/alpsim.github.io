---
title: DCA-01 CT-AUX
math: true
toc: true
---

## クラスター DMFT のための連続時間補助場量子モンテカルロ法

単一サイト DMFT は自己エネルギーの運動量依存性を無視します。動的クラスター近似（DCA）などのクラスター拡張では、単一の不純物を自己無撞着な浴に埋め込まれた $N_c$ サイトのクラスターで置き換えることで、短距離の空間相関を取り戻します。これにより、運動量選択的な擬ギャップ、$d$ 波超伝導、短距離反強磁性相関など、単一サイト DMFT では捉えられない物理を記述できます。その代償は多サイトの不純物問題であり、その求解がすべてのクラスター計算のボトルネックになります。混成展開ソルバー（CT-HYB、[DMFT-02](../../dmft/dmft02)）の計算量はクラスターのサイト数とともに指数関数的に増大するため、4 サイト以上のクラスターでは相互作用展開が標準的な手法です。

[Gull, Werner, Parcollet, Troyer, EPL **82**, 57003 (2008)](https://doi.org/10.1209/0295-5075/82/57003) の連続時間補助場アルゴリズム（CT-AUX）は、CT-INT（[DMFT-03](../../dmft/dmft03)）の弱結合展開と、[Rombouts, Heyde, Jachowicz (1999)](https://doi.org/10.1103/PhysRevLett.82.4155) に倣った相互作用の補助場分解を組み合わせたものです。連続虚時間で動作するため離散化誤差がなく、計算量はクラスターサイズと逆温度に対して多項式でしか増えません。このチュートリアルでは、その論文で用いられたコードの後継である ALPS のプログラム `dca`（DCA 自己無撞着ループ）と `ctaux`（CT-AUX クラスターソルバー）を使い、$2\times2$ クラスターについて論文の 3 つの結果を再現します。

1. 図 2（上段）の実空間クラスターグリーン関数
2. 逆温度に対する展開次数（図 3）とパラメータ $K$ に対する展開次数（図 1 挿入図）、およびそれらを結ぶ厳密な関係式 (22)
3. 半充填でのフラストレートしたプラケットの平均符号の $U$ 依存性（図 5）

3 つのパートすべてを合わせても、1 コアで 3 分以内に実行できます。

{{< callout type="info" >}}
`dca` は ALPS 3.1.0 に含まれています。`ctaux` は今のところ開発版にのみ含まれています。CMake が Eigen（`dca` に必要）と、`ALPS_ENABLE_NFFT` を有効にした場合の NFFT3（`ctaux` に必要）を見つけると、ALPS のアプリケーションとともにビルドされます。`dca --help` と `ctaux --help` で全パラメータが表示されます。
{{< /callout >}}

### モデル

最近接ホッピング $t$ と次近接（対角）ホッピング $t'$ をもつ正方格子上の Hubbard 模型を扱います。

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} - t'\sum_{\langle\langle i,j\rangle\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

分散関係は $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y) - 4t'\cos k_x\cos k_y$ です。論文の式 (2) と同様に相互作用を粒子-正孔対称な形で書いているため、$t'=0$ のとき $\mu=0$ が半充填に対応します。

DCA（[Hettler ら (1998)](https://doi.org/10.1103/PhysRevB.58.R7475)、[Maier ら (2005)](https://doi.org/10.1103/RevModPhys.77.1027)）はブリルアンゾーンをクラスター運動量 $\mathbf K$ の周りの $N_c$ 個のパッチに分割し、各パッチ内で自己エネルギーを一定、$\Sigma(\mathbf k, i\omega_n)\approx\Sigma(\mathbf K, i\omega_n)$ と近似します。自己無撞着条件は、クラスターグリーン関数を粗視化した格子グリーン関数と等しいとおくものです。

$$
\begin{aligned}
G(\mathbf K, i\omega_n) &= \frac{N_c}{N}\sum_{\mathbf k\in \mathbf K} \frac{1}{i\omega_n + \mu - \varepsilon_{\mathbf k} - \Sigma(\mathbf K, i\omega_n)},\\[1.5ex]
\mathcal G_0^{-1}(\mathbf K, i\omega_n) &= G^{-1}(\mathbf K, i\omega_n) + \Sigma(\mathbf K, i\omega_n),
\end{aligned}
$$

不純物ソルバーは、与えられた浴 $\mathcal G_0$ に対してクラスターの $G(\mathbf K, i\omega_n)$ を計算します。

**CT-AUX 展開。** CT-AUX は定数 $K>0$ を導入して $Z=\mathrm{Tr}\,e^{-\beta H}$ を $K/\beta - V$ のべきで展開し、各相互作用頂点をイジング型の補助スピン $s=\pm1$ で分解します（論文の式 (5)）。

$$
\begin{aligned}
1 - \frac{\beta V}{K} &= \frac{1}{2}\sum_{s=\pm1} e^{\gamma s (n_\uparrow - n_\downarrow)},\\[1ex]
\cosh\gamma &= 1 + \frac{\beta U N_c}{2K}.
\end{aligned}
$$

モンテカルロ法は、ランダムな時刻とサイトに置かれた $n$ 個の補助スピンの配置をサンプリングします。その重みは 2 つの $n\times n$ 行列式の積であり、1 スイープの計算量は $n^3$ で増大します。平均展開次数は $K$、二重占有、密度から厳密に決まります（式 (22)）。

$$
\langle n\rangle = K - \beta U \sum_{i=1}^{N_c}\left\langle n_{i\uparrow}n_{i\downarrow} - \frac{n_{i\uparrow}+n_{i\downarrow}}{2}\right\rangle .
$$

`ctaux` の定数 `ctaux.K` は、上の $\cosh\gamma$ と同じくクラスター全体の $K$ です。

### パラメータ

3 つのパートはいずれも $2\times2$ クラスター `Betts2D-4A` と次の共通パラメータを使います。

| パラメータ | 意味 | 値 |
| :-------- | :------ | :---- |
| `dca.LATTICE`, `dca.SITES` | DCA クラスターとクラスターのサイト数 $N_c$ | `Betts2D-4A`, $4$ |
| `dca.LATTICE_LIBRARY` | ALPS とともにインストールされるクラスター定義ファイル | `share/alps/dca/cluster.xml` |
| `dca.L` | 粗視化におけるパッチあたり・方向あたりの格子運動量の数 | $16$ |
| `dca.G0_OMEGA_INPUT` | 初期の浴。ファイルがなければ非相互作用格子から計算され（`dca.INITIAL_G0 = FREE`）、ここに書き出される | `G0_start.h5` |
| `dca.G0_OMEGA_OUTPUT` | 次の反復の浴。計算の継続に使う | `G0_converged.h5` |
| `solver.SOLVER` | 不純物ソルバーを実行するコマンド | `ctaux` |
| `solver.INFILE_H5GF`, `solver.OUTFILE_H5GF` | `dca` と `ctaux` の間で $\mathcal G_0$ と $G$ を受け渡すファイル | `alps_solver_in.h5gf`, `alps_solver_out.h5gf` |
| `ctaux.THERMALIZATION` | 反復ごとの熱化スイープ数 | $1000$–$2000$ |
| `ctaux.K` | CT-AUX の展開パラメータ（既定値 $1$） | $1$、パート 2 で変化させる |
| `MAX_TIME` | 反復ごとのソルバー実行時間の上限（秒） | $120$ |
| `SEED` | 乱数の種 | $1$ |

3 つのパートの物理パラメータと実行の長さは次のとおりです。

| パラメータ | 意味 | パート 1（図 2） | パート 2（図 3） | パート 3（図 5） |
| :-------- | :------ | :-------------- | :-------------- | :-------------- |
| `t` | 最近接ホッピング | $1$ | $0.25$ | $1$ |
| `tprime` | 対角ホッピング $t'$ | $0$ | $0$ | $0.9$ |
| `U` | オンサイト相互作用 | $4$ | $2$（$U/t=8$） | $3,4,5,6,7$ |
| `BETA` | 逆温度 | $2.5$ | $4,8,16,24,32,40$（$\beta t = 1\ldots10$） | $10$ |
| `MU` | 化学ポテンシャル（$t'=0$ で $0$ が半充填） | 自動調整 | $-0.3757$ | 自動調整 |
| `sc.ADJUST_MU`, `sc.TARGET_DENSITY` | サイトあたりの目標密度になるよう `MU` を調整 | `true`, $0.9$ | — | `true`, $1$ |
| `N`, `NMATSUBARA` | 虚時間点の数と松原振動数の数 | $100$ | $200$ | $200$ |
| `sc.MAX_IT` | DCA の反復回数 | $8$ | $3$ | $3$ |
| `ctaux.SWEEPS` | 反復ごとの測定スイープ数 | $100000$ | $10000$ | $20000$ |
| `ctaux.N_MEAS` | 測定間のスイープ数（既定値 $50$） | $50$ | $50$ | $10$ |

### パラメータファイル

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig2" data-filename="parm_fig2" target="_blank" rel="noopener">`parm_fig2`</a>：$U/t=4$、密度 $0.9$、$\beta t=2.5$ の $2\times2$ クラスター（図 2 上段）

```
U = 4
t = 1
BETA = 2.5
MU = 0
sc.ADJUST_MU = true
sc.TARGET_DENSITY = 0.9
N = 100
NMATSUBARA = 100
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 8
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 100000
ctaux.THERMALIZATION = 2000
MAX_TIME = 120
SEED = 1
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig3" data-filename="parm_fig3" target="_blank" rel="noopener">`parm_fig3`</a>：$U=2$、$t=0.25$、$\mu=-0.3757$ の $2\times2$ クラスターの展開次数（図 3）。`BETA` はコマンドラインで与えます。

```
U = 2
t = 0.25
MU = -0.3757
N = 200
NMATSUBARA = 200
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 3
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 10000
ctaux.THERMALIZATION = 1000
MAX_TIME = 120
SEED = 1
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig5" data-filename="parm_fig5" target="_blank" rel="noopener">`parm_fig5`</a>：$t'/t=0.9$、$\beta t=10$、半充填のフラストレートしたプラケット（図 5）。`U` と `MU` の初期値はコマンドラインで与えます。

```
t = 1
tprime = 0.9
BETA = 10
sc.ADJUST_MU = true
sc.TARGET_DENSITY = 1
N = 200
NMATSUBARA = 200
dca.LATTICE = Betts2D-4A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 4
dca.L = 16
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_converged.h5
sc.MAX_IT = 3
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 20000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 10
MAX_TIME = 120
SEED = 1
```

`run.sh`（後述）はクラスターライブラリのパスをコマンドラインで `dca` に渡します。パラメータファイルを手動で実行する場合は、`/path-to-alps-installation` を ALPS のインストール先に置き換えてください。

### 格子とクラスター

格子は無限の正方格子で、最近接ボンドに $t$、対角ボンドに $t'$、各サイトに $U$ があります。DCA はこの格子を 4 サイトからなる $2\times2$ プラケットに分割します。図にはそのうちの 1 つであるクラスターを示し、そのサイトを `@`、ボンドを `=` と `#` で表しています。格子の残りの部分はその浴となり、自己無撞着条件を通じて取り込まれます。各正方形（クラスターを含む）の 2 本の $t'$ 対角ボンドは `X` で交差しますが、交点にサイトはありません。

```
        o---t---o-------o-------o        o     : lattice site, on-site interaction U
        | \   / | \   / | \   / |        @     : site of the 2x2 DCA cluster, interaction U
        t t'X   |   X   |   X   |        - |   : nearest-neighbor bond, hopping t
        | /   \ | /   \ | /   \ |        = #   : nearest-neighbor bond inside the cluster, t
        o-------@=======@-------o        \ / X : diagonal bonds, hopping t'
        | \   / # \   / # \   / |                (Part 3 only, t'/t = 0.9)
        |   X   #   X   #   X   |
        | /   \ # /   \ # /   \ |
        o-------@=======@-------o
        | \   / | \   / | \   / |
        |   X   |   X   |   X   |
        | /   \ | /   \ | /   \ |
        o-------o-------o-------o
```

クラスター運動量は $\mathbf K = (0,0), (\pi,\pi), (0,\pi), (\pi,0)$ で、粗視化ではそれぞれがブリルアンゾーンの 4 分の 1 を担います。$2\times2$ プラケットは最近接と次近接の相関を含む最小のクラスターです。論文の図 2、3、5 の 4 サイトクラスターそのものであり、対角に $t'$ を加えると負符号問題をもつフラストレートしたプラケットになります。不純物問題は十分小さく、ソルバーの呼び出しは 1 回あたり数秒で済みます。

クラスターは ALPS とともにインストールされるクラスターライブラリ `share/alps/dca/cluster.xml` で定義されています（[ALPS 格子ライブラリ](../../../documentation/intro/latticehowtos)と同じ形式です）。超格子ベクトル $(2,0)$ と $(0,2)$ がクラスターを、その逆格子がクラスター運動量を定めます。

```xml
  <LATTICE name="Betts2D-4A superlattice" dimension="2">
    <BASIS>
      <VECTOR>2 0 </VECTOR>
      <VECTOR>0 2 </VECTOR>
    </BASIS>
    <RECIPROCALBASIS>
      <VECTOR>4*pi/4 0*pi/4 </VECTOR>
      <VECTOR>0*pi/4 4*pi/4 </VECTOR>
    </RECIPROCALBASIS>
  </LATTICE>

  <LATTICEGRAPH name = "Betts2D-4A">
    <FINITELATTICE>
      <LATTICE ref="Betts2D-4A superlattice"/>
      <PARAMETER name="L" default="30"/>
      <EXTENT dimension="1" size="L"/>
      <EXTENT dimension="2" size="L"/>
      <BOUNDARY type="periodic"/>
    </FINITELATTICE>
    <UNITCELL ref="simple2d"/>
  </LATTICEGRAPH>
```

同じファイルにはより大きな Betts クラスター（`Betts2D-8A`、`Betts2D-16A` など）が含まれ、`cluster1d.xml` と `cluster3d.xml` には 1 次元と 3 次元のクラスターがあります。

### 手法の選択

2 種類のスピンをもつ 4 サイトクラスターでは、混成展開は $4^4=256$ 次元の局所ヒルベルト空間についてトレースをとる必要があり、その計算量はクラスターサイズとともに指数関数的に増えます。CT-AUX は相互作用展開を連続時間のまま直接サンプリングします。行列の大きさは展開次数 $\langle n\rangle$ であり、半充填かつ $K=1$ では式 (22) から $\beta U N_c(1/2-\langle n_\uparrow n_\downarrow\rangle)$ となるので、1 スイープの計算量は $(\beta U N_c)^3$ で増えます。つまりクラスターサイズと逆温度に対して多項式的です。

このチュートリアルの展開次数は $15$（パート 1）、最大 $145$（パート 2）、最大 $118$（パート 3）です。最近のノートパソコンの 1 コアで、パート 1 は約 30 秒、パート 2 は約 45 秒、パート 3 は約 90 秒かかります。これほど高温では DCA ループは数回の反復で済みます。パート 2 で測定する展開次数は浴の詳細にほとんど依存しないため、非相互作用の初期値から 3 回反復すれば十分です。6 回反復した後の $\beta t=10$ での展開次数は $144.2\pm1.0$ で、3 回反復の結果と同じです。パート 3 でも 3 回の反復で十分なのは、`run.sh` が各 $U$ について `MU` を最終値に近い値から始めるためです。`MU = 0` から始めると、$U/t=3$ の密度は 3 回反復した後もまだ $0.955$ です。

### シミュレーションの実行

パラメータファイルとスクリプトは ALPS のインストール先の `tutorials/dca-01-ctaux` ディレクトリ（`share/alps/tutorials/dca-01-ctaux`）にあり、ダウンロードすることもできます：<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig2" data-filename="parm_fig2" target="_blank" rel="noopener">`parm_fig2`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig3" data-filename="parm_fig3" target="_blank" rel="noopener">`parm_fig3`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/parm_fig5" data-filename="parm_fig5" target="_blank" rel="noopener">`parm_fig5`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>。`dca` は反復ごとに `ctaux` を起動するので、両方が `PATH` 上になければなりません。空の作業ディレクトリでチュートリアルを実行します。

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dca01 && cd dca01
sh /path-to-alps-installation/share/alps/tutorials/dca-01-ctaux/run.sh
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a> は 3 つのパートを順に実行した後で `analyze.py` を実行し、1 コアで約 3 分かかります。クラスターライブラリは `PATH` 上の `dca` の隣にある `share/alps/dca/cluster.xml`、または環境変数 `DCA_CLUSTER_LIBRARY` で指定したファイルから取り、`--dca.LATTICE_LIBRARY` として渡します。`--NAME=value` の形の引数はパラメータファイルの値を上書きし、`dca` とそれが起動する `ctaux` の両方に効きます。`--BETA`、`--U`、`--ctaux.K` で各パートが走査する値を設定します。`dca` は初期の浴を `dca.G0_OMEGA_INPUT` に書き出し、同じディレクトリでの後の実行でそれを読み込むため、実行ごとに別のディレクトリを使います。

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
#
# DCA-01: CT-AUX on the 2x2 DCA cluster, reproducing Figs. 2, 3 and 5 of
# Gull, Werner, Parcollet and Troyer, EPL 82, 57003 (2008).
#
# Usage: sh /path/to/dca-01-ctaux/run.sh, from an empty working directory.
#
# Runs the three parts of the tutorial in the current directory, about three
# minutes on one core, and then analyze.py. dca and ctaux must be on the PATH.
# The cluster library is taken from <prefix>/share/alps/dca/cluster.xml next to
# the dca on the PATH; set DCA_CLUSTER_LIBRARY to use another file. It is
# passed on the command line, which overrides the placeholder path in the
# parameter files, for dca and for the ctaux it starts.
set -e

here=$(cd "$(dirname "$0")" && pwd)

for program in dca ctaux; do
  command -v "$program" >/dev/null 2>&1 || { echo "run.sh: $program is not on the PATH" >&2; exit 1; }
done
library=${DCA_CLUSTER_LIBRARY:-$(dirname "$(command -v dca)")/../share/alps/dca/cluster.xml}
[ -f "$library" ] || { echo "run.sh: no cluster library at $library; set DCA_CLUSTER_LIBRARY" >&2; exit 1; }
lib="--dca.LATTICE_LIBRARY=$library"

# Part 1 (Fig. 2): eight DCA iterations with MU adjusted to density 0.9.
mkdir -p fig2
(cd fig2 && dca "$here/parm_fig2" "$lib" > dca.log)

# Part 2 (Fig. 3): the expansion order at six temperatures, then (inset of
# Fig. 1) one solver call for each K, starting from the bath at BETA = 16.
for b in 4 8 16 24 32 40; do
  mkdir -p fig3/beta$b
  (cd fig3/beta$b && dca "$here/parm_fig3" "$lib" --BETA=$b > dca.log)
done
for K in 1 5 10 20 40; do
  mkdir -p fig3/K$K
  (cd fig3/K$K && dca "$here/parm_fig3" "$lib" --BETA=16 --ctaux.K=$K --sc.MAX_IT=1 \
      --dca.G0_OMEGA_INPUT=../beta16/G0_converged.h5 > dca.log)
done

# Part 3 (Fig. 5): the frustrated plaquette, t'/t = 0.9, at half filling, for
# five values of U. The paper does not state the filling; density 1 reproduces
# its signs, MU = 0 gives higher ones. Three iterations are enough because MU
# starts close to its final value (U:MU).
for run in 3:0.80 4:0.72 5:0.62 6:0.50 7:0.35; do
  U=${run%:*}
  mkdir -p fig5/U$U
  (cd fig5/U$U && dca "$here/parm_fig5" "$lib" --U=$U --MU=${run#*:} > dca.log)
done

python3 "$here/analyze.py"
```

`dca` は反復ごとの $G$ の変化量を各実行の `dca.log` に、`ctaux` は平均符号と密度を出力します。MPI を使う場合は `solver.SOLVER = mpirun -np 4 ctaux` とすると、ソルバーが 4 ランクで実行されます。このとき `ctaux.SWEEPS` は各ランクのスイープ数です。

### 出力データとプロット

`dca` は反復ごとにクラスターグリーン関数をテキストファイル（`G_omega_<n>`、`G_tau_<n>`、`G0_omega_<n>`、`selfenergy_<n>`）と `Greens_<n>.h5` に書き出します。`G_tau` と `G_omega` は最後の反復の結果です。`G_tau` の第 1 列は $\tau$ で、その後に $\mathbf K = (0,0),(\pi,\pi),(0,\pi),(\pi,0)$ の $G(\mathbf K,\tau)$ が、それぞれ上向きスピンと下向きスピンの順に並びます。`ctaux` は最後の反復の測定結果を `sim.h5` の `/simulation/results` に保存します：`Sign`、`order`（展開次数）、各クラスターサイトの `density` と `doubleoc` です。密度と二重占有は符号を掛けて蓄積されているので、$\langle\mathrm{sign}\rangle$ で割る必要があります。

$2\times2$ クラスターの実空間グリーン関数はフーリエ変換 $G(\mathbf r,\tau) = \frac{1}{4}\sum_{\mathbf K} e^{i\mathbf K\cdot\mathbf r}G(\mathbf K,\tau)$ で得られます。<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-01-ctaux/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>（`run.sh` が最後に実行します）はすべての結果を出力し、下の図を作成します。

```python
# SPDX-License-Identifier: MIT
"""DCA-01: analysis of the CT-AUX runs on the 2x2 DCA cluster.

Reads the output of run.sh in the current directory, prints the real-space
cluster Green's functions (Fig. 2, upper panel, of Gull, Werner, Parcollet
and Troyer, EPL 82, 57003 (2008)), the expansion order against beta and K
with eq. (22) (Fig. 3 and the inset of Fig. 1), and the average sign of the
frustrated plaquette at half filling (Fig. 5), and writes the three panels
to ctaux_dca.png.
"""
import numpy as np
import h5py

def result(path, name):
    """Mean and error of a ctaux measurement in sim.h5."""
    with h5py.File(path + '/sim.h5', 'r') as f:
        r = f['simulation/results/' + name + '/mean']
        return r['value'][()], r['error'][()]

def signed(path, name):
    """ctaux accumulates observable * sign; divide by <sign> for the expectation value."""
    return result(path, name)[0] / result(path, 'Sign')[0]

def eq22(path, K, beta, U):
    """Expansion order predicted by eq. (22): K - beta U sum_i <n_up n_dn - (n_up + n_dn)/2>."""
    d = signed(path, 'doubleoc')
    n = signed(path, 'density')
    return K - beta * U * np.sum(d - n / 2)

# --- Part 1: real-space Green's functions of the 2x2 cluster (Fig. 2, upper panel)
d = np.loadtxt('fig2/G_tau')
tau = d[:, 0]
G = d[:, 1:].reshape(len(tau), 4, 2).mean(axis=2)   # K = (0,0), (pi,pi), (0,pi), (pi,0); spin averaged
G_Gamma, G_M, G_Y, G_X = G.T
G_onsite = (G_Gamma + G_M + G_X + G_Y) / 4
G_nn     = (G_Gamma - G_M - G_X + G_Y) / 4   # r = (1,0)
G_nnn    = (G_Gamma + G_M - G_X - G_Y) / 4   # r = (1,1)
print('Part 1: real-space G(tau), U/t = 4, n = 0.9, beta t = 2.5')
print('  tau t   G_onsite     G_nn    G_nnn')
for i in range(0, len(tau), 20):
    print(f'  {tau[i]:5.2f}  {G_onsite[i]:9.4f} {G_nn[i]:8.4f} {G_nnn[i]:8.4f}')
print(f'  density per site: {signed("fig2", "density").mean():.4f}, sign: {result("fig2", "Sign")[0]:.3f}')

# --- Part 2: expansion order versus beta (Fig. 3) and versus K (Fig. 1, inset)
U, t = 2.0, 0.25
print('\nPart 2: expansion order versus beta, U = 2, t = 0.25, MU = -0.3757')
print('  beta*t   <n> CT-AUX     eq. (22)   sign')
for b in [4, 8, 16, 24, 32, 40]:
    p = f'fig3/beta{b}'
    o, e = result(p, 'order')
    print(f'  {b*t:5.1f}   {o:7.2f} +/- {e:4.2f}   {eq22(p, 1, b, U):7.2f}   {result(p, "Sign")[0]:.3f}')
print('\n  expansion order versus K at beta = 16')
print('  K     <n> CT-AUX     eq. (22)')
for K in [1, 5, 10, 20, 40]:
    p = f'fig3/K{K}'
    o, e = result(p, 'order')
    print(f'  {K:3d}   {o:7.2f} +/- {e:4.2f}   {eq22(p, K, 16, U):7.2f}')

# --- Part 3: average sign of the frustrated plaquette (Fig. 5)
print("\nPart 3: average sign at half filling, t'/t = 0.9, beta t = 10")
print('  U/t   sign             <n> CT-AUX   density')
for Uv in [3, 4, 5, 6, 7]:
    p = f'fig5/U{Uv}'
    s, se = result(p, 'Sign')
    o, _ = result(p, 'order')
    print(f'  {Uv}     {s:.3f} +/- {se:.3f}   {o:7.1f}     {signed(p, "density").mean():.3f}')

# --- Plots: the three panels compare to Figs. 2 (upper), 3 and 5 of Gull et al., EPL 82, 57003 (2008)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
blue, orange, aqua = '#257de0', '#f47230', '#00b894'
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))

a = ax[0]
for g, c, m, lab in [(G_onsite, blue, 'o', 'on-site'), (G_nn, orange, 's', 'nearest neighbor'),
                     (G_nnn, aqua, 'D', 'next-nearest neighbor')]:
    a.plot(tau, g, color=c, lw=2, marker=m, ms=5, markevery=10, label=lab)
a.set_xlabel(r'$\tau t$'); a.set_ylabel(r'$G_{rs}(\tau)$')
a.set_title(r'2$\times$2 DCA, $U/t=4$, $n=0.9$, $\beta t=2.5$', fontsize=10)
a.legend(frameon=False, fontsize=9)

a = ax[1]
betas = np.array([4, 8, 16, 24, 32, 40])
orders = [result(f'fig3/beta{b}', 'order') for b in betas]
a.errorbar(betas * t, [o for o, e in orders], [e for o, e in orders], color=blue, lw=2,
           marker='o', ms=6, label='CT-AUX, measured')
a.plot(betas * t, [eq22(f'fig3/beta{b}', 1, b, U) for b in betas], color=aqua, ls='',
       marker='x', ms=8, mew=2, label='eq. (22)')
a.set_xlabel(r'$\beta t$'); a.set_ylabel('expansion order'); a.set_ylim(bottom=0)
a.set_title(r'2$\times$2 DCA, $U=2$, $t=0.25$, $\mu=-0.3757$', fontsize=10)
a.legend(frameon=False, fontsize=9, loc='lower right')
ins = a.inset_axes([0.12, 0.55, 0.3, 0.3])
Ks = [1, 5, 10, 20, 40]
oK = [result(f'fig3/K{K}', 'order')[0] for K in Ks]
ins.plot(Ks, oK, color=blue, marker='o', ms=4, lw=1.5)
ins.plot(Ks, [eq22(f'fig3/K{K}', K, 16, U) for K in Ks], color=aqua, ls='', marker='x', ms=6)
ins.set_xlabel('K', fontsize=8, labelpad=1); ins.set_title(r'order vs K, $\beta t=4$', fontsize=8); ins.tick_params(labelsize=7)

a = ax[2]
Us = [3, 4, 5, 6, 7]
signs = [result(f'fig5/U{u}', 'Sign') for u in Us]
a.errorbar(Us, [s for s, e in signs], [e for s, e in signs], color=blue, lw=2, marker='o', ms=6)
a.set_ylim(0, 1.05); a.set_xlabel(r'$U/t$'); a.set_ylabel(r'$\langle$sign$\rangle$')
a.set_title(r"frustrated plaquette, $n=1$, $t'/t=0.9$, $\beta t=10$", fontsize=10)
for a in ax:
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig('ctaux_dca.png', dpi=150)
```

上の実行（`SEED = 1`）に対する出力は次のとおりです。

```
Part 1: real-space G(tau), U/t = 4, n = 0.9, beta t = 2.5
  tau t   G_onsite     G_nn    G_nnn
   0.00    -0.5494   0.2088   0.0332
   0.50    -0.2361   0.0411   0.0995
   1.00    -0.1715   0.0018   0.0961
   1.50    -0.1720  -0.0220   0.0864
   2.00    -0.2296  -0.0656   0.0635
   2.50    -0.4506  -0.2088  -0.0332
  density per site: 0.9013, sign: 1.000

Part 2: expansion order versus beta, U = 2, t = 0.25, MU = -0.3757
  beta*t   <n> CT-AUX     eq. (22)   sign
    1.0     14.48 +/- 0.28     14.74   1.000
    2.0     29.02 +/- 0.42     28.95   1.000
    4.0     56.87 +/- 0.63     59.08   0.980
    6.0     87.11 +/- 0.69     85.75   0.970
    8.0    115.46 +/- 0.83    116.40   1.000
   10.0    144.59 +/- 0.91    143.40   0.990

  expansion order versus K at beta = 16
  K     <n> CT-AUX     eq. (22)
    1     58.08 +/- 0.64     58.31
    5     61.70 +/- 0.59     61.52
   10     66.66 +/- 0.62     67.05
   20     75.90 +/- 0.69     76.42
   40     96.97 +/- 0.72     96.86

Part 3: average sign at half filling, t'/t = 0.9, beta t = 10
  U/t   sign             <n> CT-AUX   density
  3     0.994 +/- 0.002      39.4     1.003
  4     0.932 +/- 0.008      55.3     1.007
  5     0.774 +/- 0.015      74.8     1.009
  6     0.491 +/- 0.019      94.9     1.007
  7     0.223 +/- 0.025     117.9     1.010
```

![2x2 DCA クラスターの CT-AUX の結果：実空間グリーン関数、beta t と K に対する展開次数、フラストレートしたプラケットの平均符号の U/t 依存性](/figs/dca01_ctaux.png)

論文との比較：

- **図 2（左パネル）。** オンサイトのグリーン関数は $G(0)=-(1-n/2)=-0.549$ から始まり $G(\beta)=-n/2=-0.451$ で終わります。最近接のグリーン関数は反対称で両端で $\pm0.209$、次近接のグリーン関数は $0.10$ 付近に幅広い極大をもちます。3 本の曲線はいずれも論文の図 2 上段の曲線と重なります。
- **図 3（中央パネル）。** 展開次数は $\beta$ に比例して増え、論文と同じく $\beta t=10$ で $145$ に達します。1 スイープの計算量は $\mathcal O(n^3)$ なので、$\beta^3$ で増えます。× 印は測定した密度と二重占有から評価した式 (22) で、すべての温度で、また挿入図ではすべての $K$（図 1 挿入図）について、測定した展開次数と誤差の範囲内で一致し、展開次数は $K$ に比例して増えます。フラストレーションがない場合、符号は $0.97$ 以上に保たれます。これらの短い実行では温度あたり 200 回しか測定しておらず、その誤差の範囲内で論文の $\langle\mathrm{sign}\rangle\gtrsim0.99$ と一致します。
- **図 5（右パネル）。** 両方の対角線に $t'/t=0.9$ があるとプラケットは強くフラストレートし、半充填での符号は $U/t=3$ の $0.994$ から $U/t=7$ の $0.223$ まで下がります。論文の CT-AUX の曲線では、$U/t=3,4,5,6,7$ で符号は $1.00$、$0.95$、$0.79$、$0.50$、$0.19$ で、弱結合アルゴリズムの符号もほとんど同じです。図の説明文には電子の充填が記されていませんが、符号は充填に依存します。$\mu=0$ では密度が $U$ とともに $0.79$ から $0.97$ に増え、$U/t=4$ から $7$ での符号は論文の値より大きくなります。たとえば $U/t=5$ では $0.79$ ではなく約 $0.86$ です。

これらはモンテカルロシミュレーションなので、別の乱数の種や計算機では誤差の範囲内で異なる結果が得られます。

### まとめと展望

CT-AUX は連続虚時間で $2\times2$ DCA クラスターを解き、論文のクラスターグリーン関数を再現します。展開次数は式 (22) を通じて $K$、二重占有、密度から厳密に決まり、$\beta$ に比例して増えます。フラストレートしたプラケットでの負符号問題は、弱結合展開と同様に $U$ とともに深刻になります。

1. 図 2 下段は 8 サイトクラスター `Betts2D-8A`（$\beta=20$、$t=0.25$、$U=2$、$\mu=-0.3757$）の結果で、論文では平均行列サイズが $136$ です。`--dca.LATTICE=Betts2D-8A --dca.SITES=8 --BETA=20` と小さめの `ctaux.SWEEPS` で `parm_fig3` を実行し、展開次数を比較してください。同じ $\beta$ の 4 サイトクラスターと比べて実行時間はどうなるでしょうか。
2. `--sc.ADJUST_MU=false --MU=0` を付けてパート 3 を実行してください。各 $U$ で密度はいくらになり、符号は半充填の場合とどう異なるでしょうか。$U/t=5$ に固定したとき、半充填での符号は $\beta$ とともにどう変わるでしょうか。
3. 論文によれば、$K$ を大きくすると補助スピンが反転しやすくなる一方で行列が大きくなります。$U/t=6$ のフラストレートしたプラケットで、実行時間を固定して $K=1$ と $K=20$ の符号と二重占有の誤差を測定してください。どちらの $K$ がより効率的でしょうか。
4. 論文の図 4 は、ベーテ格子上の単一サイト DMFT（$\beta=32$、$U=3$）について CT-AUX の自己エネルギーを厳密対角化と比較しています。`dca` にはベーテ格子がありませんが、[DMFT-06](../../dmft/dmft06) では同じベンチマークを CT-HYB と CT-INT で計算しています。1 サイトクラスター `Betts2D-1A` を使えば、`dca` と `ctaux` で正方格子上の単一サイト DMFT を行えます。その場合の $\mathrm{Im}\,\Sigma(i\omega_n)$ を `selfenergy_<n>` から求め、低振動数での振る舞いをベーテ格子の結果と比較してください。
5. 半充填・より低温で、`dca.AFM_SELFCONSISTENCY = true` と種の磁場 `dca.H_INIT = 0.1` を用いてパート 1 を実行してください。$2\times2$ クラスターはどの $\beta t$ で反強磁性秩序を示すでしょうか。それは [DMFT-09](../../dmft/dmft09) の単一サイト DMFT のネール温度と比べてどうでしょうか。
