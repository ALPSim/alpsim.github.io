---
title: DMFT-10 双対フェルミオン
math: true
toc: true
---

## OpenDF による DMFT を超えた空間相関

ハーフフィリングの正方格子ハバード模型は、低温で波数 $\mathbf Q = (\pi,\pi)$ の強い反強磁性ゆらぎを持ちます。このゆらぎは電子を散乱し、その強さは運動量に依存します。フェルミ面上では、自己エネルギーはアンチノード $(\pi,0)$ でノード $(\pi/2,\pi/2)$ より大きくなります。単一サイト DMFT では自己エネルギーがすべての運動量で同じなので、この違いは得られません。

このチュートリアルでは、DMFT の解から出発し、プログラム `opendf` でこのゆらぎを取り入れます。`opendf` はラダー双対フェルミオン近似（[Rubtsov *et al.* (2008)](https://doi.org/10.1103/PhysRevB.77.033101)、[Hafermann *et al.* (2009)](https://doi.org/10.1103/PhysRevLett.102.206401)）を用います。結果として、ブリルアンゾーン内の経路に沿った自己エネルギー $\Sigma(\mathbf k, i\omega_0)$ と静的スピン感受率 $\chi(\mathbf q)$ が得られます。パラメータは $U/t=2$、$T/t=1/3$ と穏やかなもので、全体の計算は 1 コアで 5 分から 10 分です。

{{< callout type="info" >}}
プログラム `dca`、`ctaux`、`opendf` が必要です。現在、`ctaux` と `opendf` は ALPS の開発版だけに含まれています。CMake オプション `-DALPS_ENABLE_NFFT=ON` を付けて[ソースからビルド](../../../start/source)してください。ライブラリ FFTW と NFFT（Ubuntu では `libfftw3-dev` と `libnfft3-dev`）も必要です。プロットには Python と `numpy`、`h5py`、`matplotlib` を使います。チュートリアルのファイルは別のコンポーネントです：`cmake --install <build directory> --component tutorials`。`opendf` のすべてのオプションと出力は[リファレンスページ](../../../documentation/methods/dmft/opendf)にあります。
{{< /callout >}}

### 最短の手順

約 5 分で最初の結果が得られます。1 行目を ALPS のインストール先に変更し、残りはそのままコピーしてください：

```bash
P=/path-to-alps-installation
export PATH=$P/bin:$PATH
library=--dca.LATTICE_LIBRARY=$P/share/alps/dca/cluster.xml
mkdir dmft10 && cd dmft10 && mkdir dmft vertex
cp $P/share/alps/tutorials/dmft-10-opendf/parm_* .

(cd dmft && dca ../parm_dmft $library > dca.log) &&
  cp dmft/G0_out.h5 bath.h5 &&
  (cd vertex && dca ../parm_four_point $library > dca.log) &&
  opendf --lattice=square --kpts=32 --nbosonic=5 --input=vertex/sim.h5 --output=df.h5
```

最後の 4 つのコマンドが計算の 4 つのステップです：

1. **DMFT を収束させます。** `dca` がソルバー `ctaux` を使って 6 回の反復を行います。
2. 収束した解の**浴を**別のファイルに**保存します**。
3. この浴から出発する反復をもう 1 回行い、**2 粒子グリーン関数 $G_4$ を測定します**。
4. この反復の結果に対して **`opendf` を実行します**。最後に次のまとめが表示されます：

```
Dual fermion iterations: converged after 4, residual 2.89237e-08
Ladder: converges, largest leading eigenvalue 0.365298
Bosonic frequencies in the self-energy: 5 of the 5 non-negative ones of the vertex
Self-energy at the lowest Matsubara frequency, mu = 0:
  k = (0.500 pi, 0.500 pi): Re 0, Im -0.108491
  k = (1.000 pi, 0.000 pi): Re 0, Im -0.1225
Largest static susceptibility, with the lattice bubble:
  spin_susc_full 0.433021 at q = (1.000 pi, 1.000 pi)
  charge_susc_full 0.196775 at q = (1.000 pi, 1.000 pi)
  (the susceptibility of n_up - n_dn is 4 times that of spin)
Saved in df.h5: /df/sigma_lat and /df/glat (frequency, k), /df/spin_susc_full_W..._k and /df/charge_susc_full_W..._k (q), and what is valid in /df/status
Time in s: input 0.01023, dual fermion iterations and ladder check 0.712143, susceptibilities 0.0580074, output 0.0514889
```

次の 3 点を順に確認してください：

1. **反復が収束し、ラダー級数も収束していること。** 最大固有値は 1 より小さくなければなりません。
2. **警告がないこと。** たとえば、入力が収束した DMFT の解に見えない場合、`opendf` は警告を出します。
3. **数値。** 長い計算では、$(\pi,0)$ で $\mathrm{Im}\,\Sigma = -0.1216(1)$、$(\pi/2,\pi/2)$ で約 $-0.1077$ です。この短い計算の値は、これらから約 0.005 以内に入るはずです。

`spin_susc_full` は $S_z$ の感受率です。$n_\uparrow-n_\downarrow$ の感受率はその 4 倍です。

このページの残りの部分では、模型とパラメータ、入力を得る 2 つ目の方法、結果のプロット、計算機クラスターでの各ステップの実行を説明します。

### 模型

正方格子上のハバード模型（[Hubbard (1963)](https://doi.org/10.1098/rspa.1963.0204)）を扱います。

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

分散関係は $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y)$ です。相互作用をこの形に書くと、$\mu=0$ がハーフフィリングになります。[Schäfer *et al.* (2021)](https://doi.org/10.1103/PhysRevX.11.011058) は、$U/t=2$ の同じ模型で、双対フェルミオンを含む多くの手法を比較しています。

**双対フェルミオンの考え方。** DMFT は格子を、浴の中にある 1 個の相互作用サイトで置き換えます。浴は混成関数 $\Delta(i\omega_n)$ で表されます。双対フェルミオン法はこの解から出発します。DMFT が無視するのは、実際のホッピングと浴との差 $\varepsilon_{\mathbf k} - \Delta(i\omega_n)$ で、これを摂動として扱います。この展開では、DMFT 不純物の完全な 2 粒子バーテックス $F$ が「裸の相互作用」になり、すべての局所相関を含みます。`opendf` は $F$ から作られるラダー図形を足し上げます。これらの図形は運動量 $\mathbf q$ を持つスピンと電荷のゆらぎを表します。双対グリーン関数が変化しなくなるまで、これを繰り返します。したがって、必要な入力は次のとおりです。

- 不純物のグリーン関数 $G$、浴 $\mathcal G_0$、自己エネルギー $\Sigma$：どの DMFT 計算からも得られる 1 粒子量です。
- 不純物の $G_4$：`opendf` はこれから $F$ を計算します。

### 1 回の計算による入力と 2 回の計算による入力

`opendf` には不純物の $G$、$\mathcal G_0$、$\Sigma$、$G_4$ が必要です。$G_4$ を測定すると、`ctaux` の 1 サンプルあたりの時間は数倍になります。そのため、DMFT は $G_4$ なしで収束させます。その後には 2 つの選択肢があります：

| | すべてを 1 回の計算から | $G$ と $\Sigma$ を別の計算から |
| :-- | :---------------------- | :------------------------------ |
| 収束した浴から始める計算 | $G_4$ ありで 1 回 | $G_4$ ありで 1 回、なしで 1 回 |
| `opendf` に渡すファイル | `vertex/sim.h5` と `vertex/Greens_0.h5` | さらに `one_particle/Greens_0.h5` |
| 適した量 | **感受率**。最初に選ぶ方法 | 不純物の $G$ と $\Sigma$、および最低振動数より上の双対フェルミオンの $\Sigma$：同等またはより良い |

**まず 1 回の計算を使ってください。** このとき $G$ と $G_4$ の誤差は同じサンプルから生じ、感受率の中で大部分が打ち消し合います。同じ計算時間で比べると、$(\pi,\pi)$ でのスピン感受率のバーテックス部分の誤差は、2 回の計算を使う場合、$U/t=2$ で 2.4 倍、$U/t=6$ で 5 倍から 6 倍でした。どちらの方法も同じ値に収束します。

**すべての計算は同じ浴から始めなければなりません。** そのため `run.sh` は、収束したループの浴を `bath.h5` にコピーします。

### パラメータ

物理パラメータとサイズは、すべての計算で同じです：

| パラメータ | 意味 | 値 |
| :-------- | :------ | :---- |
| `t`、`U` | ホッピングとオンサイト相互作用 | $1$、$2$ |
| `BETA` | 逆温度 | $3$ |
| `MU` | 化学ポテンシャル（$0$ がハーフフィリング） | $0$ |
| `N`、`NMATSUBARA` | $G$ の虚時間の点の数と松原振動数の数 | $256$、$128$ |
| `dca.LATTICE`、`dca.SITES` | 1 サイト：このとき DCA は単一サイト DMFT です | `Betts2D-1A`、$1$ |
| `dca.LATTICE_LIBRARY` | ALPS とともにインストールされるクラスター定義のファイル | `share/alps/dca/cluster.xml` |
| `dca.L` | DMFT での各方向の格子運動量の数 | $32$ |
| `dca.G0_OMEGA_INPUT` | 最初の浴。ファイルがない場合は相互作用のない浴が使われ、そこに書き込まれます | `G0_start.h5`、`../bath.h5` |
| `dca.G0_OMEGA_OUTPUT` | 次の反復のための浴 | `G0_out.h5` |
| `solver.SOLVER` | ソルバーを起動するコマンド | `ctaux` |
| `solver.INFILE_H5GF`、`solver.OUTFILE_H5GF` | `dca` と `ctaux` の間で $\mathcal G_0$ と $G$ を受け渡すファイル | `alps_solver_in.h5gf`、`alps_solver_out.h5gf` |
| `ctaux.THERMALIZATION` | 熱化のスイープ数 | $1000$ |
| `ctaux.N_MEAS` | 測定と測定の間のスイープ数 | $4$ |
| `MAX_TIME` | 1 回の反復の制限時間（秒） | $600$ |

`parm_four_point` の次の行が $G_4$ の測定を有効にします：

| パラメータ | 意味 | 値 |
| :-------- | :------ | :---- |
| `ctaux.FOURPOINT_MEAS_TYPE` | $G_4$ を測定する | `MEAS_SPIN_CHANNEL_VERTEX` |
| `ctaux.FOURPOINT_CHANNELS` | 粒子正孔チャンネルだけ。`opendf` に必要なのはこれだけです | `PH` |
| `ctaux.NOMEGA4` | フェルミオン振動数 $n=-10\ldots9$ | $10$ |
| `ctaux.NOMEGA4_BOSE` | ボソン振動数 $m=-4\ldots4$ | $4$ |

各計算の長さ：

| 計算 | 反復回数 | `ctaux.SWEEPS` | `SEED` |
| :-- | :--------- | :------------- | :----- |
| `dmft` | $6$ | $200\,000$ | $21$ |
| `vertex` | $1$ | $1\,200\,000$ | $31$ |
| `one_particle`（2 つ目の選択肢） | $1$ | $1\,200\,000$ | $22$ |

`opendf` のパラメータはコマンドラインで指定します：

| オプション | 意味 | 値 |
| :----- | :------ | :---- |
| `lattice` | DMFT 計算の格子 | `square` |
| `kpts` | 各方向の運動量の数。`dca.L` と同じ | $32$ |
| `nbosonic` | 自己エネルギーに入るボソン振動数 $\lvert m\rvert<5$：測定したものすべて、つまり `NOMEGA4_BOSE`$+1$ | $5$ |
| `input` | $G_4$ を含む `sim.h5`。`opendf` は同じディレクトリの最後の `Greens_<n>.h5` から浴を読みます | `vertex/sim.h5` |
| `ctaux_one_particle` | 2 つ目の選択肢だけ：$G$、$\mathcal G_0$、$\Sigma$ を含むファイル | `one_particle/Greens_0.h5` |
| `output` | 結果 | `df.h5` |

### パラメータファイル

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_dmft" data-filename="parm_dmft" target="_blank" rel="noopener">`parm_dmft`</a>。DMFT の反復と 2 つ目の選択肢に使います：

```
BETA = 3
MU = 0
U = 2
t = 1
N = 256
NMATSUBARA = 128
dca.LATTICE = Betts2D-1A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 1
dca.L = 32
dca.G0_OMEGA_INPUT = G0_start.h5
dca.G0_OMEGA_OUTPUT = G0_out.h5
sc.MAX_IT = 6
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 200000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 4
MAX_TIME = 600
SEED = 21
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_four_point" data-filename="parm_four_point" target="_blank" rel="noopener">`parm_four_point`</a>。$G_4$ を測定する反復に使います：

```
BETA = 3
MU = 0
U = 2
t = 1
N = 256
NMATSUBARA = 128
dca.LATTICE = Betts2D-1A
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster.xml
dca.SITES = 1
dca.L = 32
dca.G0_OMEGA_INPUT = ../bath.h5
dca.G0_OMEGA_OUTPUT = G0_out.h5
sc.MAX_IT = 1
solver.SOLVER = ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 1200000
ctaux.THERMALIZATION = 1000
ctaux.N_MEAS = 4
ctaux.FOURPOINT_MEAS_TYPE = MEAS_SPIN_CHANNEL_VERTEX
ctaux.FOURPOINT_CHANNELS = PH
ctaux.NOMEGA4 = 10
ctaux.NOMEGA4_BOSE = 4
MAX_TIME = 600
SEED = 31
```

`run.sh` は、クラスターライブラリのパスをコマンドラインで `dca` に渡します。

### 格子

格子は無限に広い正方格子で、すべてのボンドにホッピング $t$、すべてのサイトに相互作用 $U$ があります。DMFT は `@` で示した 1 個のサイトを厳密に扱い、残りを浴で置き換えます：

```
        o---t---o---t---o        o   : lattice site, on-site interaction U
        |       |       |        @   : the impurity of DMFT, interaction U
        t       t       t        - | : nearest-neighbor bond, hopping t
        |       |       |
        o---t---@---t---o
        |       |       |
        t       t       t
        |       |       |
        o---t---o---t---o
```

この格子を選ぶのは、ハーフフィリングでのフェルミ面が正方形になり、その向かい合う辺がベクトル $\mathbf Q=(\pi,\pi)$ で結ばれるためです。これにより反強磁性ゆらぎが強くなります。

`dca` にとって、この格子はクラスターライブラリ `share/alps/dca/cluster.xml` の 1 サイトクラスター `Betts2D-1A` です。このファイルは [ALPS 格子ライブラリ](../../../documentation/intro/latticehowtos)の形式で書かれています。`opendf` にはこの格子が組み込まれています。

### 手法の選択

2 粒子グリーン関数は 3 つの振動数を持ち、ここでは $9\times20\times20$ 個の値があります。計算の中で最も負荷の大きい部分です。そのため、DMFT を収束させる間は測定しません。計算コストは `NOMEGA4` とともに急速に増えます。振動数が多い場合は、`ctaux.FOURPOINT_BINNING = false` で測定が速くなります。`NOMEGA4 = 64` でのテストでは、同じ時間に得られるサンプルは 2.2 倍になりましたが、ここでは約 10% 増えるだけです。$G_4$ の値は変わらず、`opendf` が使うのはこの値だけです。ただし、`sim.h5` の $G_4$ の誤差棒が正しいのは、続くサンプルどうしが独立な場合だけになります。

この弱い相互作用では `ctaux` は高速です。平均展開次数は 2.8 にすぎず、1 サイトでは符号問題もありません。`opendf` 自体は約 1 秒で終わります。

同じ細かさで運動量依存性を分解するには、DCA 計算では約 50 サイトのクラスターが必要です。ただし、双対フェルミオンは近似です。このパラメータでは、$(\pi,\pi)$ での $\Sigma$ は 50 サイトの DCA と約 3% 以内で一致します。他のパラメータでは、この比較はまだ行われていません。

### シミュレーションの実行

ファイルは ALPS のインストール先の `tutorials/dmft-10-opendf`（`share/alps/tutorials/dmft-10-opendf`）にあります。ダウンロードすることもできます：<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_dmft" data-filename="parm_dmft" target="_blank" rel="noopener">`parm_dmft`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/parm_four_point" data-filename="parm_four_point" target="_blank" rel="noopener">`parm_four_point`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/convergence.py" data-filename="convergence.py" target="_blank" rel="noopener">`convergence.py`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>。上のステップ、2 つ目の選択肢、解析を実行するには、空の作業ディレクトリから始めてください：

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dmft10_run && cd dmft10_run
sh /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/run.sh
```

ALPS が MPI 付きでビルドされている場合、`NP=4 sh .../run.sh` はソルバーを 4 プロセスで実行し、時間は約 4 分の 1 になります。`SECOND_OPTION=no` とすると 2 つ目の選択肢を省きます。スクリプトは次のとおりです：

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
#
# DMFT-10: dual fermions with opendf, for the half-filled Hubbard model on the
# square lattice at U/t = 2, T/t = 1/3.
#
# Usage: sh /path/to/dmft-10-opendf/run.sh, from an empty working directory.
#
# Runs the whole tutorial in the current directory, five to ten minutes on one
# core, and then analyze.py. dca, ctaux and opendf must be on the PATH.
# Environment variables:
#   NP             MPI ranks of ctaux (default 1). More ranks make it faster, not
#                  more precise: the total number of sweeps stays the same.
#   SECOND_OPTION  no leaves out the last step, with G and Sigma from a run of
#                  their own (default yes)
# The cluster library is taken from <prefix>/share/alps/dca/cluster.xml next to
# the dca on the PATH; set DCA_CLUSTER_LIBRARY to use another file.
set -e

here=$(cd "$(dirname "$0")" && pwd)
NP=${NP:-1}

stop() { echo "run.sh: $*" >&2; exit 1; }
for program in dca ctaux opendf; do
  command -v "$program" >/dev/null 2>&1 || stop "$program is not on the PATH"
done
library=${DCA_CLUSTER_LIBRARY:-$(dirname "$(command -v dca)")/../share/alps/dca/cluster.xml}
[ -f "$library" ] || stop "no cluster library at $library; set DCA_CLUSTER_LIBRARY"

# One thread per process: multithreaded BLAS would oversubscribe the cores.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1

# run_dca DIR PARAMETER_FILE SWEEPS [--NAME=value ...]: dca in DIR, which must be new
run_dca() {
  dir=$1; file=$2; sweeps=$3; shift 3
  mkdir "$dir" || stop "start from an empty directory"
  solver=ctaux; [ "$NP" -eq 1 ] || solver="mpirun -np $NP ctaux"
  start=$(date +%s)
  (cd "$dir" && dca "$here/$file" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --ctaux.SWEEPS=$((sweeps / NP)) "$@" > dca.log 2>&1) || stop "dca failed, see $dir/dca.log"
  echo "$dir: $(( $(date +%s) - start )) s"
}

# run_opendf OUTPUT [--NAME=value ...]
run_opendf() {
  out=$1; shift
  opendf --lattice=square --kpts=32 --nbosonic=5 --input=vertex/sim.h5 --output="$out" "$@" \
      > "${out%.h5}.log" 2>&1 || stop "opendf failed, see ${out%.h5}.log"
  echo "$out: finished"
}

# 1. Converge DMFT without the four-point measurement, and keep the bath.
run_dca dmft parm_dmft 200000
cp dmft/G0_out.h5 bath.h5

# 2. One iteration from this bath with the four-point measurement: all of the input of opendf.
run_dca vertex parm_four_point 1200000

# 3. Dual fermions.
run_opendf df.h5

# Second option: G and Sigma from one more iteration from the same bath, without G4.
if [ "${SECOND_OPTION:-yes}" != no ]; then
  run_dca one_particle parm_dmft 1200000 --dca.G0_OMEGA_INPUT=../bath.h5 --sc.MAX_IT=1 --SEED=22
  run_opendf df_two_runs.h5 --ctaux_one_particle=one_particle/Greens_0.h5
fi

python3 "$here/analyze.py"
```

各ステップの所要時間が表示されます：

```
dmft: 107 s
vertex: 126 s
df.h5: finished
one_particle: 90 s
df_two_runs.h5: finished
```

**DMFT は収束しましたか。** `opendf` はこれを確実には判断できないので、反復を自分で確認してください。<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/convergence.py" data-filename="convergence.py" target="_blank" rel="noopener">`convergence.py`</a> は、各反復の不純物自己エネルギーと浴の変化を表示します：

```bash
python3 /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/convergence.py dmft/Greens_*.h5
```

```
file                          Re Sigma   Im Sigma   change of 1/G0
dmft/Greens_0.h5               0.00000   -0.09961
dmft/Greens_1.h5               0.00000   -0.10706   0.01907
dmft/Greens_2.h5               0.00000   -0.10571   0.00118
dmft/Greens_3.h5               0.00000   -0.10536   0.00103
dmft/Greens_4.h5               0.00000   -0.10395   0.00014
dmft/Greens_5.h5               0.00000   -0.10428   0.00047
```

浴の変化は統計ノイズの大きさまで下がり、そこにとどまる必要があります。$\Sigma$ はばらつくだけで、一方向に動き続けてはいけません。ここでは 2、3 回の反復でそうなります。より低い温度やより大きい $U$ では、さらに多くの反復が必要です。

### 出力データとプロット

`opendf` はすべてを `df.h5` のグループ `/df` に書き込みます。このチュートリアルで使うのは次のものです：

| パス | 内容 |
| :--- | :------ |
| `df/status` | 結果を使ってよいかどうか |
| `df/sigma_lat` | $\Sigma(\mathbf k, i\omega_n)$ |
| `df/spin_susc_full_W0.000000_k` | 静的スピン感受率 |

**スピン感受率は 4 倍する必要があります。** `opendf` が保存するのは $S_z = (n_\uparrow-n_\downarrow)/2$ の応答ですが、通常示されるのは $n_\uparrow - n_\downarrow$ の応答です。

`run.sh` は最後に <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a> を実行します。このスクリプトは状態を確認し、結果を表示し、プロットします：

```python
# SPDX-License-Identifier: MIT
"""DMFT-10: analysis of the opendf results at U/t = 2, T/t = 1/3, half filling.

Reads the results of run.sh in the current directory, df.h5 and, if it is there,
df_two_runs.h5. Checks the status of opendf, prints the self-energy and the spin
susceptibility at a few momenta, and plots both along (0,0) - (pi,0) - (pi,pi) -
(0,0) to opendf.png.
"""
import os
import sys
import numpy as np
import h5py

RESULTS = [('one run', 'df.h5'), ('G from a second run', 'df_two_runs.h5')]


def read(f, name):
    """A complex array: the last dimension holds the real and the imaginary part."""
    d = f[name + '/data'][()]
    return d[..., 0] + 1j * d[..., 1]


results = {}
for name, path in RESULTS:
    if not os.path.exists(path):
        continue
    with h5py.File(path, 'r') as f:
        status = {key: value[()] for key, value in f['df/status'].items()}
        print(f'Status of opendf, {name} ({path})')
        print('  ' + '  '.join(f'{key} = {status[key]:.3g}' for key in
              ('converged', 'ladder_valid', 'susc_valid', 'max_eigenvalue', 'dmft_mismatch')))
        if not (status['converged'] and status['ladder_valid'] and status['susc_valid']):
            sys.exit(f'analyze.py: {path} is not a converged result')
        sigma, sigma_dmft = read(f, 'df/sigma_lat'), read(f, 'df/sigma_dmft')
        w0 = len(sigma) // 2  # the first positive frequency
        # opendf saves the response of Sz; n_up - n_dn = 2 Sz gives the factor 4
        chi = 4 * read(f, 'df/spin_susc_full_W0.000000_k').real
    results[name] = sigma[w0], sigma_dmft[w0], chi
if not results:
    sys.exit('analyze.py: no df.h5 found. Start it in the directory of run.sh.')

nk = len(next(iter(results.values()))[0])
h = nk // 2  # index of pi
points = {'(0,0)': (0, 0), '(pi,0)': (h, 0), '(pi,pi)': (h, h), '(pi/2,pi/2)': (h // 2, h // 2)}
print('\nSelf-energy at the lowest Matsubara frequency, and static spin susceptibility')
print('             ' + ''.join(f'{name:>33s}' for name in results))
print('  k or q     ' + '    Re Sigma  Im Sigma   chi_spin' * len(results))
for label, p in points.items():
    print(f'  {label:12s}' + ''.join(f'   {s[p].real:9.4f} {s[p].imag:9.4f}  {c[p]:9.4f}' for s, _, c in results.values()))
print('  DMFT        ' + ''.join(f'   {s0.real:9.4f} {s0.imag:9.4f}           ' for _, s0, _ in results.values()))

# --- Plot along the cut
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
cut = [(i, 0) for i in range(h)] + [(h, i) for i in range(h)] + [(h - i, h - i) for i in range(h + 1)]
steps = [0] + [np.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(cut[1:], cut)]
x = np.cumsum(steps)
at = tuple(np.array(cut).T)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
style = {'one run': dict(color='#257de0', marker='o'),
         'G from a second run': dict(color='#f47230', marker='s', mfc='none')}
for name, (sigma, sigma_dmft, chi) in results.items():
    for a, y, y0 in [(ax[0], sigma.real, sigma_dmft.real), (ax[1], sigma.imag, sigma_dmft.imag), (ax[2], chi, None)]:
        a.plot(x, y[at], lw=1.5, ms=4, markevery=2, label='dual fermions, ' + name, **style[name])
        if y0 is not None:
            a.axhline(y0, color=style[name]['color'], lw=1, ls=':', label='DMFT, ' + name)
ax[0].set_ylabel(r'Re $\Sigma(k, i\omega_0)\,/\,t$')
ax[1].set_ylabel(r'Im $\Sigma(k, i\omega_0)\,/\,t$')
ax[2].set_ylabel(r'$\chi_{\rm spin}(q, \Omega=0)\,t$')
ax[0].legend(frameon=False, fontsize=8)
ax[2].set_ylim(bottom=0)
for a in ax:
    a.set_xticks([x[0], x[h], x[2 * h], x[-1]], ['(0,0)', r'($\pi$,0)', r'($\pi$,$\pi$)', '(0,0)'])
    a.set_xlim(x[0], x[-1])
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.suptitle(r'Square lattice, $U/t = 2$, $T/t = 1/3$, half filling', fontsize=11)
fig.tight_layout()
fig.savefig('opendf.png', dpi=150)
```

上の計算では、次のように表示されます：

```
Status of opendf, one run (df.h5)
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.365  dmft_mismatch = 1.71e-05
Status of opendf, G from a second run (df_two_runs.h5)
  converged = 1  ladder_valid = 1  susc_valid = 1  max_eigenvalue = 0.366  dmft_mismatch = 5.89e-06

Self-energy at the lowest Matsubara frequency, and static spin susceptibility
                                       one run              G from a second run
  k or q         Re Sigma  Im Sigma   chi_spin    Re Sigma  Im Sigma   chi_spin
  (0,0)            -0.0335   -0.0918     0.5450     -0.0335   -0.0911     0.5453
  (pi,0)            0.0000   -0.1225     0.5089      0.0000   -0.1219     0.5089
  (pi,pi)           0.0335   -0.0918     1.7321      0.0335   -0.0911     1.7342
  (pi/2,pi/2)       0.0000   -0.1085     0.6987      0.0000   -0.1078     0.6990
  DMFT              0.0000   -0.1050                 0.0000   -0.1044
```

![経路 (0,0)、(pi,0)、(pi,pi)、(0,0) に沿った最低松原振動数での自己エネルギーと静的スピン感受率：すべてを 1 回の計算から求めた場合と、G を別の計算から求めた場合](/figs/dmft10_opendf.png)

破線が DMFT、曲線が双対フェルミオンです。

- **自己エネルギー。** DMFT はすべての運動量で同じ値を与えます。双対フェルミオンでは、$\lvert\mathrm{Im}\,\Sigma\rvert$ はアンチノード $(\pi,0)$ でノード $(\pi/2,\pi/2)$ より約 13% 大きくなります。フェルミ面から離れたところでは DMFT より小さくなります。実部はフェルミ面上でゼロ、それ以外では $\varepsilon_{\mathbf k}$ と同じ符号を持つので、バンドを広げます。
- **スピン感受率。** $\mathbf Q=(\pi,\pi)$ に鋭い極大があり、これが反強磁性ゆらぎです。
- **2 つの選択肢は一致します。** 差は $\Sigma$ で 1% 以内、$\chi$ で 0.2% 以内です。この差は統計誤差のおおよその目安になります。`opendf` は統計誤差を計算しません。誤差を測るには、別の乱数の種で計算を繰り返してください。

**数値はどれくらい正確ですか。** $(\pi,0)$ では、128 CPU 分の計算が $\mathrm{Im}\,\Sigma = -0.1216(1)$ を与えます。感受率にはより大きい系統誤差があります。バーテックスの正の振動数が 10 個しかないためです：

| $\chi(\pi,\pi)$ | |
| :-- | :-- |
| この計算、10 個の振動数 | 1.73 |
| 双対フェルミオン、すべての振動数に外挿 | 1.83 から 1.84 |
| 厳密値、行列式量子モンテカルロ法による | 1.846(3) |

1 回の `dca` の呼び出しでは、すべての反復が同じ `SEED` を使うので、ノイズはほぼ同じです。最後の数回の反復の間の小さな変化は統計誤差を示しません。統計誤差はその約 10 倍です。

### 計算機クラスターでの実行

より長い計算では、各ステップを別のジョブとして、それぞれに必要な資源で投入します。チュートリアルの [`cluster`](https://github.com/ALPSim/ALPS/tree/master/tutorials/dmft-10-opendf/cluster) ディレクトリに、バッチシステム Slurm 用のスクリプトがあります：

| ジョブ | 内容 | 資源 | 必要なもの | 作るもの |
| :-- | :----------- | :-------- | :---- | :---- |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_loop.sh" data-filename="job_loop.sh" target="_blank" rel="noopener">`job_loop.sh`</a> | $G_4$ なしで浴を収束させる | 16 コア | – | `bath.h5` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_four_point.sh" data-filename="job_four_point.sh" target="_blank" rel="noopener">`job_four_point.sh`</a> | $G_4$ を測定する 4 つの独立な反復 | 4 × 16 コア | `bath.h5` | `four_point_<i>/` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_opendf.sh" data-filename="job_opendf.sh" target="_blank" rel="noopener">`job_opendf.sh`</a> | $G_4$ の計算を平均し、`opendf` を実行する | 1 コア | `four_point_<i>/` | `df.h5` |
| <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/job_one_particle.sh" data-filename="job_one_particle.sh" target="_blank" rel="noopener">`job_one_particle.sh`</a> | 2 つ目の選択肢：$G$ と $\Sigma$ を $G_4$ なしの計算から求める | 16 コア | `bath.h5` | `one_particle/Greens_0.h5` |

これらをパラメータファイルとともに、すべてのノードから見えるディレクトリにコピーします。<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/settings.sh" data-filename="settings.sh" target="_blank" rel="noopener">`settings.sh`</a> に ALPS のパスと計算機クラスターのモジュールを書き、各ジョブの先頭にある時間とコア数を調整してから、すべてを一度に投入します：

```bash
mkdir my_run && cd my_run
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/parm_* .
cp /path-to-alps-installation/share/alps/tutorials/dmft-10-opendf/cluster/*.sh .
# edit settings.sh, then
sh submit.sh
```

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dmft-10-opendf/cluster/submit.sh" data-filename="submit.sh" target="_blank" rel="noopener">`submit.sh`</a> は、各ジョブが必要とするジョブの終了を待つようにします：

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
# Submits all stages; each waits for the ones it needs. After a stopped job, run
# it again in the same directory: complete stages end at once.
set -e
loop=$(sbatch --parsable job_loop.sh)
g4=$(sbatch --parsable --dependency=afterok:$loop job_four_point.sh)
df=$(sbatch --parsable --dependency=afterok:$g4 job_opendf.sh)
echo "loop $loop, four-point runs $g4, opendf $df"
```

設定と、収束した浴から 1 回の反復を行う関数：

```sh
# SPDX-License-Identifier: MIT
# Read by all jobs. Edit this file for your cluster.

# The modules ALPS was built with, for example:
# module load gcc openmpi hdf5 openblas
prefix=/path-to-alps-installation
export PATH=$prefix/bin:$PATH
library=$prefix/share/alps/dca/cluster.xml

# How to start an MPI program on the cores of a job: srun or mpirun, as your cluster wants it.
mpi=srun
solver="$mpi ctaux"

NITER=10                 # DMFT iterations

# One thread per MPI rank.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1

stop() { echo "$0: $*" >&2; exit 1; }
cd "${SLURM_SUBMIT_DIR:-.}" || exit 1
work=$PWD
for program in dca ctaux opendf; do
  command -v $program > /dev/null || stop "$program is not on the PATH, see settings.sh"
done
[ -f "$library" ] || stop "no cluster library at $library, see settings.sh"

# one_iteration DIR PARAMETER_FILE [--NAME=value ...]: one dca iteration from bath.h5.
# DIR appears only when the iteration is complete; a second call then does nothing.
one_iteration() {
  dir=$1; file=$work/$2; shift 2
  [ ! -d "$dir" ] || { echo "$dir is complete"; return 0; }
  # Without this file dca would start from U = 0, with a warning only.
  [ -s "$work/bath.h5" ] || stop "no bath.h5: run job_loop.sh first"
  rm -rf "$dir.partial" && mkdir "$dir.partial" && cd "$dir.partial" || exit 1
  dca "$file" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --dca.G0_OMEGA_INPUT="$work/bath.h5" --sc.MAX_IT=1 "$@" > dca.log 2>&1 || stop "dca failed, see $dir.partial/dca.log"
  ! grep -q "Input file could not be found" dca.log || stop "dca did not find bath.h5"
  cd "$work" && mv "$dir.partial" "$dir"
}
```

最初の段階：

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 1: converge the DMFT bath, without the four-point measurement.
#SBATCH --job-name=df-loop
#SBATCH --ntasks=16
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=00:30:00
#SBATCH --output=%x-%j.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

# Iteration i reads G0_<i>.h5 and writes G0_<i+1>.h5. G0_<i+1>.h5 gets its name
# only when the iteration is complete, so a job that was stopped continues with
# the iteration it was in. G0_0.h5 is the noninteracting bath, made by dca.
mkdir -p loop && cd loop || exit 1
i=0
while [ -s G0_$((i + 1)).h5 ]; do i=$((i + 1)); done
while [ $i -lt "$NITER" ]; do
  dca "$work/parm_dmft" --dca.LATTICE_LIBRARY="$library" --solver.SOLVER="$solver" \
      --dca.G0_OMEGA_INPUT=G0_$i.h5 --dca.G0_OMEGA_OUTPUT=G0_new.h5 --sc.MAX_IT=1 \
      --ctaux.SWEEPS=100000 --MAX_TIME=120 --SEED=$((100 + i)) > dca_$i.log 2>&1 || stop "dca failed, see loop/dca_$i.log"
  mv Greens_0.h5 Greens_it$i.h5 && mv G0_new.h5 G0_$((i + 1)).h5 || exit 1
  i=$((i + 1))
done
cp G0_$i.h5 ../bath.tmp && mv ../bath.tmp ../bath.h5
```

`bath.h5` から始めて $G_4$ を測定する計算：

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 2: iterations from the converged bath with the four-point measurement. The
# tasks of the array are independent runs, which opendf averages.
#SBATCH --job-name=df-g4
#SBATCH --array=1-4
#SBATCH --ntasks=16
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%A_%a.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

n=${SLURM_ARRAY_TASK_ID:-1}
one_iteration four_point_$n parm_four_point --ctaux.SWEEPS=1000000000 --MAX_TIME=3000 --SEED=$((300 + n))
```

最後の段階：

```bash
#!/bin/bash
# SPDX-License-Identifier: MIT
# Stage 3: opendf. One core is enough here. For fine k-meshes or many frequencies
# use more, with ALPS built with MPI: each process needs the whole memory.
# Usage: job_opendf.sh [RESULT] [--NAME=value ...]; RESULT is df.h5 by default.
#SBATCH --job-name=df
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=2G
#SBATCH --time=00:30:00
#SBATCH --output=%x-%j.out
. "${SLURM_SUBMIT_DIR:-.}/settings.sh"

out=${1:-df.h5}; shift
# All complete four-point runs, as a list.
sims=
for dir in four_point_*[0-9]; do
  [ -d "$dir" ] || stop "no complete four-point run"
  sims=$sims,$dir/sim.h5
done
echo "four-point runs: ${sims#,}"
$mpi opendf --lattice=square --kpts=32 --nbosonic=5 --input="${sims#,}" --output="$out" "$@"
```

**`opendf` を複数のコアで実行する場合。** ここでは約 1 秒しかかからないので、1 コアで十分です。MPI が役立つのは、細かい運動量メッシュや多くの振動数のために、逐次実行が約 10 秒を超える場合です。そのときは `job_opendf.sh` の `--ntasks` を増やしてください。[リファレンスページ](../../../documentation/methods/dmft/opendf#並列実行)に測定した時間があります。

**2 つ目の選択肢**は `submit.sh` に含まれていません。`bath.h5` があり、$G_4$ の計算が終わっていれば、手動で投入してください：

```sh
g=$(sbatch --parsable job_one_particle.sh)
sbatch --dependency=afterok:$g job_opendf.sh df_two_runs.h5 --ctaux_one_particle=one_particle/Greens_0.h5
```

**ジョブが途中で止まった場合**、たとえば制限時間に達した場合は、同じディレクトリで `sh submit.sh` をもう一度実行してください。その前に、止まったジョブをまだ待っているジョブを取り消します（`scancel`）。ループは、止まったときの反復から続きます。ほかの段階は、終わっていなければ再び実行され、終わっていればすぐに終了します。

- `ctaux` は終了時にだけ結果を書き込みます。`MAX_TIME` をジョブの制限時間より十分短くしてください。そうしないと計算が失われます。
- パラメータを変えるときは新しいディレクトリを使ってください。終わった段階は古い結果を残します。
- 誤差を小さくするには、後から $G_4$ の計算を追加します：`job_four_point.sh` を `--array=5-8` で投入し、その後 `job_opendf.sh` をもう一度投入します。終わったすべての計算が使われます。

{{< callout type="warning" >}}
これらのスクリプトは、バッチシステムなしでテストしました。1 台の計算機で `sbatch` と `srun` の代わりになるプログラムを使い、途中で止めて再投入したジョブも含めて、ジョブを 1 つずつ実行しています。Slurm の下ではまだ実行していません。
{{< /callout >}}

### うまくいかないとき

最もよく出会うメッセージ：

| メッセージ | 対処 |
| :------ | :--------- |
| `cluster library: /path-to-alps-installation/... could not be opened.` | 上のように、`--dca.LATTICE_LIBRARY=...` で実際のパスを指定してください。 |
| `ctaux: not found`、続いて `System error code 32512` | `ctaux` が `PATH` にないか、ビルドされていません（`-DALPS_ENABLE_NFFT=ON`）。 |
| `System error code 256 encountered when executing command` | `ctaux` が停止しました。理由は数行上の `ctaux: error` の後にあります。 |
| `no observable G4_... in sim.h5: was ctaux run with ctaux.FOURPOINT_MEAS_TYPE = ...?` | この計算は $G_4$ を測定していません。`parm_four_point` を使い、綴りを確認してください。`dca` と `ctaux` は知らないパラメータを無視します。 |
| `start from an empty directory` | `run.sh` が以前の計算の結果を見つけました。新しいディレクトリを使ってください。 |

完全な一覧は[リファレンスページ](../../../documentation/methods/dmft/opendf#トラブルシューティング)にあります。

### まとめと今後の課題

DMFT の解から出発して、双対フェルミオンは運動量に依存する自己エネルギーを与えます。$U/t=2$、$T/t=1/3$ では、$\lvert\mathrm{Im}\,\Sigma\rvert$ は $(\pi,0)$ で $(\pi/2,\pi/2)$ より大きく、どちらも DMFT の値と異なります。スピン感受率は $(\pi,\pi)$ で最大になります。

1. `opendf` を `--nbosonic=1` で実行すると、静的なゆらぎだけが残ります。$\Sigma$ の実部と虚部のどちらが大きく変わりますか。
2. 温度を $T/t=0.25$（`BETA = 4`）に下げてください。ラダー級数の最大固有値と、$(\pi,0)$ と $(\pi/2,\pi/2)$ の差はどう変わりますか。
3. 感受率のバーテックス部分には、`NOMEGA4` を超える振動数が欠けています。`NOMEGA4` を 6、8、10 として測定し、$\chi(\pi,\pi)$ を $1/$`NOMEGA4` に対してプロットして外挿してください。長い計算では 1.83 から 1.84 になり、厳密値は 1.846(3) です。
4. 別の 3 つの乱数の種で `vertex` の計算を繰り返し、それぞれに `opendf` を実行してください。$\Sigma(\pi,0)$ と $\chi(\pi,\pi)$ の統計誤差はどれくらいですか。2 つ目の選択肢ではどう変わりますか。
5. `tprime = -0.25` で次近接ホッピングを加え、`--lattice=square_nnn` を使ってください。$\lvert\mathrm{Im}\,\Sigma\rvert$ はどこで最大になりますか。このとき `MU = 0` はハーフフィリングではなくなります。
