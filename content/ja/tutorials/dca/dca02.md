---
title: DCA-02 三次元のネール転移
math: true
toc: true
---

## 三次元 Hubbard 模型の反強磁性転移

半充填の単純立方格子上の Hubbard 模型は、ネール温度 $T_N$ 以下で反強磁性秩序を示します。立方格子の二つの副格子上の電子が逆向きのスピン偏極をもち、交替磁化 $m_s$ が有限になります。二次元では Mermin–Wagner の定理により有限温度でのこのような秩序は禁止されますが、三次元では転移が実際に起こり、その温度は相関電子の磁性を記述すると称するあらゆる手法のベンチマークとなります。弱結合では $T_N$ は指数関数的に小さく（フェルミ面のネスティングによる Slater 反強磁性体）、強結合では模型は交換相互作用 $J=4t^2/U$ の Heisenberg 反強磁性体に写像され、$T_N\propto J$ は $1/U$ に従って減少します。その中間、$U\approx 8t$ すなわち $U\approx 2W/3$（$W=12t$ はバンド幅）付近で $T_N$ は最大になります。

単一サイト動的平均場理論（DMFT、[DMFT-09](../../dmft/dmft09)）は秩序相を記述できますが、秩序変数の空間的なゆらぎを無視するため、$T_N$ を大きく過大評価します。動的クラスター近似（DCA）はクラスターの大きさまでこれらのゆらぎを取り戻し、クラスターを大きくするにつれて $T_N$ は厳密な値に向かって下がります（[Kent, Jarrell, Maier and Pruschke (2005)](https://doi.org/10.1103/PhysRevB.72.060411)、[Fuchs *et al.* (2011)](https://doi.org/10.1103/PhysRevB.83.235113)）。このチュートリアルでは、反強磁性モードの `dca` と CT-AUX ソルバー `ctaux`（[DCA-01](../dca01)）を用いて、$U=0.67\,W$ における 18 サイトクラスターの交替磁化の温度依存性を計算します。温度スキャン全体は、ノートパソコン上で 12 個の MPI プロセスを使って 30 分以内に終わります。

{{< callout type="info" >}}
`dca` は ALPS 3.1.0 に含まれています。`ctaux` は今のところ開発版にのみ含まれています。このチュートリアルには MPI（`ALPS_ENABLE_MPI`）付きでビルドした `ctaux` が必要です。各 DCA 反復でソルバーを複数の MPI プロセスで実行します。`dca --help` と `ctaux --help` で全パラメータが表示されます。
{{< /callout >}}

### モデル

最近接ホッピング $t$ をもつ単純立方格子上の Hubbard 模型（[Hubbard (1963)](https://doi.org/10.1098/rspa.1963.0204)）を扱います。

$$
\begin{aligned}
\hat{H} = {}& -t\sum_{\langle i,j\rangle,\sigma} \hat{c}^\dagger_{i\sigma}\hat{c}_{j\sigma} \\
& + U\sum_i \left(\hat{n}_{i\uparrow}\hat{n}_{i\downarrow} - \frac{\hat{n}_{i\uparrow}+\hat{n}_{i\downarrow}}{2}\right) - \mu\sum_{i,\sigma}\hat{n}_{i\sigma},
\end{aligned}
$$

分散関係は $\varepsilon_{\mathbf k} = -2t(\cos k_x + \cos k_y + \cos k_z)$、バンド幅は $W=12t$ です。相互作用を粒子-正孔対称な形で書いているため、$\mu=0$ が半充填に対応します。$U=0.67\,W=8.04\,t$ とし、温度は $W$ を単位として測ります。

秩序変数は交替磁化

$$
m_s = \frac{1}{2N_c}\left|\sum_{i=1}^{N_c} \epsilon_i \langle \hat n_{i\uparrow}-\hat n_{i\downarrow}\rangle\right|
$$

です。ここで $\epsilon_i=\pm1$ は二つの副格子を表し、最大値 $m_s=1/2$ は完全に偏極したネール状態に対応します。

**反強磁性相の DCA。** DCA（[Hettler ら (1998)](https://doi.org/10.1103/PhysRevB.58.R7475)、[Maier ら (2005)](https://doi.org/10.1103/RevModPhys.77.1027)）は格子の自己エネルギーをクラスターの自己エネルギーで近似し、クラスター運動量 $\mathbf K$ の周りの $N_c$ 個のブリルアンゾーンのパッチごとに一定とします（[DCA-01](../dca01)）。ネール状態は単位胞を倍にし、各運動量 $\mathbf k$ を $\mathbf k+\mathbf Q$（$\mathbf Q=(\pi,\pi,\pi)$）と結合させます。`dca.AFM_SELFCONSISTENCY = true` とすると、`dca` は縮小（磁気）ブリルアンゾーンのクラスター運動量を残し、それぞれについてスピンごとに $(\mathbf K, \mathbf K+\mathbf Q)$ の $2\times2$ 行列問題として粗視化を解きます。そのためにはクラスターが二部的、すなわちその運動量が $\mathbf Q$ を含む必要があります。初期の浴に加える交替磁場 `dca.H_INIT` がスピン対称性を破ります。この磁場は最初の反復の後に切られるので、DCA の反復を経て残る磁化は自発的なものです。

### パラメータ

| パラメータ | 意味 | 値 |
| :-------- | :------ | :---- |
| `t` | 最近接ホッピング、エネルギーの単位 | $1$ |
| `U` | オンサイト相互作用、$0.67\,W$ | $8.04$ |
| `MU` | 化学ポテンシャル（$0$ が半充填） | $0$ |
| `BETA` | 逆温度 $\beta t = 1/(12\,T/W)$、`run.sh` が設定 | $2.083$ ～ $4.167$（$T/W=0.040$ ～ $0.020$） |
| `N`, `NMATSUBARA` | 虚時間の点数と松原振動数の数 | $200$ |
| `dca.LATTICE`, `dca.SITES` | DCA クラスターとそのサイト数 $N_c$ | `Kent3D-18B`, $18$ |
| `dca.LATTICE_LIBRARY` | ALPS とともにインストールされるクラスター定義ファイル | `share/alps/dca/cluster3d.xml` |
| `dca.L` | 粗視化におけるパッチ・方向あたりの格子運動量の数 | $8$ |
| `dca.AFM_SELFCONSISTENCY` | 倍にした（反強磁性の）単位胞での DCA | `true` |
| `dca.H_INIT` | 初期の浴の交替磁場、最初の反復の後に切られる | $0.12$ |
| `dca.G0_OMEGA_INPUT`, `dca.G0_OMEGA_OUTPUT` | 各 `dca` 呼び出しの開始時に読み、終了時に書く浴。同じファイルなので、各呼び出しは前の呼び出しを引き継ぐ | `G0.h5` |
| `sc.MAX_IT` | `dca` 呼び出しあたりの DCA 反復数。`run.sh` は反復ごとに `dca` を一度呼ぶ | $1$ |
| `solver.SOLVER` | 不純物ソルバーを実行するコマンド | `mpirun -np 12 ctaux` |
| `solver.INFILE_H5GF`, `solver.OUTFILE_H5GF` | `dca` と `ctaux` の間で $\mathcal G_0$ と $G$ を受け渡すファイル | `alps_solver_in.h5gf`, `alps_solver_out.h5gf` |
| `ctaux.SWEEPS` | MPI プロセス・反復あたりの測定スイープ数 | $2000$（合計 $24000$） |
| `ctaux.THERMALIZATION` | プロセス・反復あたりの熱化スイープ数 | $500$ |
| `MAX_TIME` | 反復あたりのソルバー実行時間の上限（秒） | $3600$ |
| `SEED` | 乱数の種。`run.sh` は反復ごとに新しい種を使う | $1,2,\ldots$ |

`run.sh` は $T/W = 0.020, 0.025, 0.030, 0.033, 0.035, 0.037, 0.040$ の七つの温度でそれぞれ 40 回の DCA 反復を行います。

### パラメータファイル

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/parm_afm3d" data-filename="parm_afm3d" target="_blank" rel="noopener">`parm_afm3d`</a>：$U=0.67\,W$ における 18 サイトクラスターの DCA 反復 1 回分。`BETA` と `SEED` はコマンドラインで与えます。

```
t = 1
U = 8.04
MU = 0
N = 200
NMATSUBARA = 200
dca.LATTICE = Kent3D-18B
dca.LATTICE_LIBRARY = /path-to-alps-installation/share/alps/dca/cluster3d.xml
dca.SITES = 18
dca.L = 8
dca.AFM_SELFCONSISTENCY = true
dca.H_INIT = 0.12
dca.G0_OMEGA_INPUT = G0.h5
dca.G0_OMEGA_OUTPUT = G0.h5
sc.MAX_IT = 1
solver.SOLVER = mpirun -np 12 ctaux
solver.INFILE_H5GF = alps_solver_in.h5gf
solver.OUTFILE_H5GF = alps_solver_out.h5gf
ctaux.SWEEPS = 2000
ctaux.THERMALIZATION = 500
MAX_TIME = 3600
SEED = 1
```

`run.sh` はクラスターライブラリのパスをコマンドラインで `dca` に渡します。パラメータファイルを手で実行する場合は、`/path-to-alps-installation` を ALPS のインストール先に置き換えてください。

### 格子とクラスター

格子は無限の単純立方格子で、ボンド上にホッピング $t$、各サイトに $U$ があります。この格子は二部的です。すべてのボンドは副格子 A のサイトと副格子 B のサイトを結び、ネール状態では二つの副格子が逆向きの磁化をもちます。格子の立方体一つを示します。

```
          B-------t-------A            A, B : sites of the two sublattices of the Neel state,
         /|              /|                   each with on-site interaction U
        t |             t |            - | / : nearest-neighbor bond, hopping t
       /  t            /  t
      A-------t-------B   |            the 18-site DCA cluster is spanned by the
      |   |           |   |            superlattice vectors (1,1,2), (2,2,-2), (2,-1,-1);
      |   A-------t---|---B            it tiles the lattice, and the rest of the lattice
      t  /            t  /             acts as its bath through the self-consistency
      | t             | t
      |/              |/
      B-------t-------A
```

DCA クラスター `Kent3D-18B` は超格子ベクトル $\mathbf a_1=(1,1,2)$、$\mathbf a_2=(2,2,-2)$、$\mathbf a_3=(2,-1,-1)$ で張られ、$|\mathbf a_1\cdot(\mathbf a_2\times\mathbf a_3)|=18$ 個のサイトを含みます。その $18$ 個のクラスター運動量は $\mathbf Q=(\pi,\pi,\pi)$ を含むので、クラスターは二部的でネール状態を表現でき、倍にした単位胞では $9$ 組の $(\mathbf K,\mathbf K+\mathbf Q)$ になります。各サイトの六つの最近接サイトはすべてクラスター内の異なるサイトなので、クラスターは立方格子の第一近接殻を完全に含みます。このようなクラスターは、Betts らがスピン模型の有限サイズ研究のために導入した近接殻の完全性と立方対称性の基準に従って選ばれ、[Kent ら (2005)](https://doi.org/10.1103/PhysRevB.72.060411) によって三次元 Hubbard 模型に用いられました。対象とする温度で、ノートパソコン上で反復あたり数秒で解ける最大のクラスターが 18 サイトです。

クラスターは ALPS とともにインストールされるクラスターライブラリ `share/alps/dca/cluster3d.xml` で定義されています（[ALPS 格子ライブラリ](../../../documentation/intro/latticehowtos)の形式を用います）。`dca` は実空間の基底から逆格子の基底とクラスター運動量を計算します。`RECIPROCALBASIS` 要素は参考用です。

```xml
  <LATTICE name="Kent3D-18B superlattice" dimension="3">
    <BASIS>
      <VECTOR>1 1 2</VECTOR>
      <VECTOR>2 2 -2</VECTOR>
      <VECTOR>2 -1 -1</VECTOR>
    </BASIS>
    <RECIPROCALBASIS>
      <VECTOR>-8*pi/-18 -4*pi/-18 -12*pi/-18</VECTOR>
      <VECTOR>-2*pi/-18 -10*pi/-18 6*pi/-18</VECTOR>
      <VECTOR>-12*pi/-18 12*pi/-18 0*pi/-18</VECTOR>
    </RECIPROCALBASIS>
  </LATTICE>

  <LATTICEGRAPH name = "Kent3D-18B">
    <FINITELATTICE>
      <LATTICE ref="Kent3D-18B superlattice"/>
      <PARAMETER name="L" default="30"/>
      <EXTENT dimension="1" size="L"/>
      <EXTENT dimension="2" size="L"/>
      <EXTENT dimension="3" size="L"/>
      <BOUNDARY type="periodic"/>
    </FINITELATTICE>
    <UNITCELL ref="simple3d"/>
  </LATTICEGRAPH>
```

同じファイルには、`Betts3D-8A` から 68 サイトの `Kent3D-68B` まで、他の三次元クラスターも含まれています。

### 手法の選択

18 サイトのクラスターは混成展開の手に負えません。局所ヒルベルト空間は $4^{18}\approx7\times10^{10}$ 状態にもなります。CT-AUX は代わりに相互作用展開をサンプリングし、その行列の大きさは展開次数、半充填では $\langle n\rangle\approx\beta U N_c(1/2-\langle n_\uparrow n_\downarrow\rangle)$ です（[DCA-01](../dca01)）。ここで測定された次数は $T=0.040\,W$ の $128$ から $T=0.020\,W$ の $258$ まで増え、12 個の MPI プロセスで反復 1 回に約 $2$ ～ $7$ 秒かかります。クラスターが二部的で半充填なので、CT-AUX に負符号問題はありません。

計算コストは一回のソルバー実行よりも反復の回数にあります。$T_N$ より十分低温では、磁化は約 5 回の反復で収束します。$T_N$ の近くでは DCA ループが臨界減速を示します。ある反復の磁化を次の反復の磁化に移す自己無撞着写像の傾きが固定点で 1 に近く、各反復のモンテカルロ雑音が次の反復に持ち越されるからです。そのため `run.sh` は各温度で 40 回反復し、結果として最後の 20 回の平均をとります。各反復は前の反復の浴から始まるので、これらは独立ではなく、その標準誤差は小さすぎます。そこで `analyze.py` は、連続する 5 回の反復からなる 4 つのブロックの平均から誤差を求めます。$T_N$ の近くでは相関が一つのブロックより長く続くため、この誤差でもおそらく小さすぎます。

### シミュレーションの実行

パラメータファイルとスクリプトは ALPS のインストール先の `tutorials/dca-02-afm3d`（`share/alps/tutorials/dca-02-afm3d`）にあり、ダウンロードもできます：<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/parm_afm3d" data-filename="parm_afm3d" target="_blank" rel="noopener">`parm_afm3d`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/run.sh" data-filename="run.sh" target="_blank" rel="noopener">`run.sh`</a>、<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a>。`dca` は各反復で `mpirun` を通じて `ctaux` を起動するので、`dca`、`ctaux`、`mpirun` が `PATH` 上にある必要があります。空の作業ディレクトリでチュートリアルを実行します。

```bash
export PATH=/path-to-alps-installation/bin:$PATH
mkdir dca02 && cd dca02
sh /path-to-alps-installation/share/alps/tutorials/dca-02-afm3d/run.sh
```

コア数の少ないマシンでは、`NP` で MPI プロセス数を指定します（例：`NP=4 sh .../run.sh`）。`run.sh` はスイープの総数を $24000$ に固定してプロセスに分配するので、結果は `NP` によらず、実行時間だけが変わります。`NITER` と `TLIST` で反復回数と温度を変えられます。

```sh
#!/bin/sh
# SPDX-License-Identifier: MIT
#
# DCA-02: antiferromagnetic transition of the half-filled 3D Hubbard model,
# U = 0.67 W (W = 12t), on the 18-site DCA cluster Kent3D-18B.
#
# Usage: sh /path/to/dca-02-afm3d/run.sh, from an empty working directory.
#
# For each temperature T (in units of W), runs NITER DCA iterations, one dca
# call per iteration with a new seed, and keeps the solver output of each
# iteration as sim_<it>.h5; then runs analyze.py. dca, ctaux and mpirun must
# be on the PATH. Environment variables:
#   NP     MPI ranks of the solver (default 12)
#   NITER  DCA iterations per temperature (default 40)
#   TLIST  temperatures in units of W (default 0.020 0.025 0.030 0.033 0.035 0.037 0.040)
# ctaux.SWEEPS is per rank; run.sh keeps 24000 sweeps in total, whatever NP.
set -e

here=$(cd "$(dirname "$0")" && pwd)
NP=${NP:-12}
NITER=${NITER:-40}
TLIST=${TLIST:-"0.020 0.025 0.030 0.033 0.035 0.037 0.040"}

for program in dca ctaux mpirun; do
  command -v "$program" >/dev/null 2>&1 || { echo "run.sh: $program is not on the PATH" >&2; exit 1; }
done
library=${DCA_CLUSTER_LIBRARY:-$(dirname "$(command -v dca)")/../share/alps/dca/cluster3d.xml}
[ -f "$library" ] || { echo "run.sh: no cluster library at $library; set DCA_CLUSTER_LIBRARY" >&2; exit 1; }

# One thread per MPI rank: multithreaded BLAS would oversubscribe the cores.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
sweeps=$((24000 / NP))

for T in $TLIST; do
  beta=$(python3 -c "print(f'{1/(12*$T):.6f}')")
  mkdir -p T$T
  sed -e "s/-np 12/-np $NP/" -e "s/^ctaux.SWEEPS = .*/ctaux.SWEEPS = $sweeps/" \
      "$here/parm_afm3d" > T$T/parm
  start=$(date +%s)
  it=0
  while [ $it -lt "$NITER" ]; do
    (cd T$T && dca parm --dca.LATTICE_LIBRARY="$library" --BETA=$beta \
        --SEED=$((it + 1)) > dca.log 2>&1 \
        && cp sim.h5 sim_$it.h5) \
        || { echo "run.sh: dca failed at T = $T W, iteration $it; see $PWD/T$T/dca.log" >&2; exit 1; }
    it=$((it + 1))
  done
  echo "T = $T W (beta t = $beta): $NITER iterations in $(( $(date +%s) - start )) s"
done

python3 "$here/analyze.py"
```

各温度は専用のディレクトリ `T<T>` で実行されます。`dca` は前の反復の浴をカレントディレクトリの `G0.h5` から読むためです。`dca.log` には最後の反復の出力が、`sim_<it>.h5` には反復 `it` のソルバーの結果が入ります。

### 出力データと図

`ctaux` は測定結果を `sim.h5` の `/simulation/results` に保存します。`Sign` と `order` のほか、`Sz` には各クラスターサイトの $\langle n_{i\uparrow}-n_{i\downarrow}\rangle$ が符号を掛けて蓄積されています。倍にした単位胞ではクラスターサイトが二つの副格子を交互にとるので、$\epsilon_i=(-1)^i$ です。`run.sh` が最後に実行する <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/dca-02-afm3d/analyze.py" data-filename="analyze.py" target="_blank" rel="noopener">`analyze.py`</a> は、各反復・各温度の $m_s$ を計算し、収束の履歴と平均値を出力して、下の図を作ります。

```python
# SPDX-License-Identifier: MIT
"""DCA-02: analysis of the 18-site AFM DCA runs of the 3D Hubbard model.

Reads the output of run.sh in the current directory. For each temperature
it computes the staggered magnetization m_s of every DCA iteration from the
spin densities S_z = n_up - n_dn that ctaux measures on the cluster sites,
prints the convergence history and m_s(T), averaged over up to half of the
iterations, the last ones, and writes the two panels to afm3d.png.
"""
import glob
import numpy as np
import h5py

NBLOCKS = 4  # blocks of iterations for the error of m_s(T)
NMIN = 16    # fewest iterations for an average: blocks of two


def staggered(path):
    """m_s = |sum_i (-1)^i S_z,i| / (2 N_c) and expansion order of one ctaux run."""
    with h5py.File(path, 'r') as f:
        r = f['simulation/results']
        sign = r['Sign/mean/value'][()]
        sz = r['Sz/mean/value'][()] / sign
        err = r['Sz/mean/error'][()] / sign
        order = r['order/mean/value'][()]
    eps = (-1.0) ** np.arange(len(sz))   # the two sublattices alternate in the AFM double cell
    m = abs(eps @ sz) / (2 * len(sz))
    e = np.sqrt((err**2).sum()) / (2 * len(sz))
    return m, e, order


def average(m):
    """Mean of m_s over the last iterations, its error, and their number.

    The iterations are the second half of the run, cut to equal blocks.

    Each iteration starts from the bath of the previous one, so consecutive
    values are correlated. The error is therefore that of the means of NBLOCKS
    blocks of consecutive iterations. It is still too small on average if the
    correlations are longer than a block, as happens near T_N.
    """
    length = len(m) // 2 // NBLOCKS
    blocks = m[-NBLOCKS * length:].reshape(NBLOCKS, length).mean(axis=1)
    return blocks.mean(), blocks.std(ddof=1) / np.sqrt(NBLOCKS), blocks.size * length


runs = {}
for d in sorted(glob.glob('T0.*'), key=lambda d: float(d[1:])):
    files = sorted(glob.glob(d + '/sim_*.h5'), key=lambda p: int(p.split('_')[-1][:-3]))
    if files:
        runs[float(d[1:])] = np.array([staggered(p) for p in files])

print('Staggered magnetization per DCA iteration, U = 0.67 W, Kent3D-18B')
print('  it ' + ''.join(f'  T={T:.3f}W' for T in runs))
for it in range(max(len(h) for h in runs.values())):
    print(f'  {it:2d} ' + ''.join(f'   {h[it, 0]:8.4f}' if it < len(h) else ' ' * 11 for h in runs.values()))

print(f'\nm_s, mean of the last iterations; error from {NBLOCKS} blocks, probably too small'
      '\nnear T_N, where the iterations are correlated for longer than a block')
print('  T/W     beta t   m_s                 last   order')
Ts, ms, es = [], [], []
for T, h in runs.items():
    if len(h) < NMIN:
        print(f'  {T:.3f}   {1/(12*T):6.3f}   no average: {len(h)} iterations, {NMIN} needed')
        continue
    m, e, n = average(h[:, 0])
    Ts.append(T); ms.append(m); es.append(e)
    print(f'  {T:.3f}   {1/(12*T):6.3f}   {m:.4f} +/- {e:.4f}   {n:4d}  {h[-1, 2]:6.1f}')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
a = ax[0]
colors = plt.cm.viridis(np.linspace(0, 0.9, len(runs)))
for (T, h), c in zip(runs.items(), colors):
    a.errorbar(np.arange(len(h)), h[:, 0], h[:, 1], color=c, marker='o', ms=4, lw=1.5, label=f'T = {T:.3f} W')
a.set_xlabel('DCA iteration'); a.set_ylabel(r'$m_s$'); a.set_ylim(bottom=0)
a.set_title('convergence from the seed field', fontsize=10)
a.legend(frameon=False, fontsize=8, ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.17))
a = ax[1]
a.errorbar(Ts, ms, es, color='#257de0', marker='o', ms=6, lw=2, label='Kent3D-18B, this tutorial')
a.set_xlabel('T / W'); a.set_ylabel(r'$m_s$'); a.set_xlim(0.015, 0.045); a.set_ylim(0, 0.5)
a.set_title(r'3D Hubbard model, $U = 0.67\,W$, half filling', fontsize=10)
a.legend(frameon=False, fontsize=9)
for a in ax:
    a.grid(color='#e5e5e5', lw=0.8); a.set_axisbelow(True)
    for s in ['top', 'right']: a.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig('afm3d.png', dpi=150)
```

上の計算に対する出力は次のとおりです。

```
T = 0.020 W (beta t = 4.166667): 40 iterations in 295 s
T = 0.025 W (beta t = 3.333333): 40 iterations in 218 s
T = 0.030 W (beta t = 2.777778): 40 iterations in 165 s
T = 0.033 W (beta t = 2.525253): 40 iterations in 143 s
T = 0.035 W (beta t = 2.380952): 40 iterations in 123 s
T = 0.037 W (beta t = 2.252252): 40 iterations in 111 s
T = 0.040 W (beta t = 2.083333): 40 iterations in 95 s
Staggered magnetization per DCA iteration, U = 0.67 W, Kent3D-18B
  it   T=0.020W  T=0.025W  T=0.030W  T=0.033W  T=0.035W  T=0.037W  T=0.040W
   0      0.1103     0.1045     0.0772     0.0701     0.0805     0.0739     0.0728
   1      0.2168     0.1744     0.0816     0.0881     0.0820     0.0623     0.0511
   2      0.3086     0.2395     0.1031     0.0823     0.0662     0.0734     0.0573
   3      0.3520     0.2950     0.1151     0.0923     0.0720     0.0611     0.0479
   4      0.3796     0.3342     0.1555     0.1183     0.0645     0.0702     0.0435
   5      0.3708     0.3475     0.1882     0.1109     0.0735     0.0607     0.0421
   6      0.3719     0.3530     0.1958     0.1343     0.0760     0.0667     0.0457
   7      0.3746     0.3571     0.2436     0.1395     0.0626     0.0652     0.0312
   8      0.3801     0.3562     0.2649     0.1354     0.0571     0.0486     0.0364
   9      0.3743     0.3608     0.2738     0.1429     0.0432     0.0505     0.0143
  10      0.3824     0.3436     0.2770     0.1705     0.0335     0.0567     0.0068
  11      0.3787     0.3473     0.2789     0.1697     0.0329     0.0407     0.0050
  12      0.3854     0.3506     0.2978     0.1748     0.0239     0.0330     0.0032
  13      0.3795     0.3517     0.2951     0.1778     0.0308     0.0389     0.0075
  14      0.3791     0.3576     0.2916     0.2009     0.0477     0.0409     0.0006
  15      0.3856     0.3537     0.2912     0.2016     0.0464     0.0358     0.0064
  16      0.3864     0.3609     0.3049     0.2193     0.0359     0.0249     0.0169
  17      0.3701     0.3528     0.3021     0.2241     0.0473     0.0296     0.0351
  18      0.3708     0.3671     0.3056     0.2189     0.0473     0.0167     0.0512
  19      0.3784     0.3510     0.3074     0.2302     0.0438     0.0222     0.0455
  20      0.3819     0.3499     0.3034     0.2308     0.0420     0.0014     0.0430
  21      0.3769     0.3593     0.3045     0.2354     0.0316     0.0130     0.0334
  22      0.3809     0.3579     0.3119     0.2397     0.0464     0.0073     0.0380
  23      0.3776     0.3542     0.2952     0.2395     0.0542     0.0050     0.0290
  24      0.3806     0.3542     0.2980     0.2278     0.0533     0.0103     0.0074
  25      0.3831     0.3654     0.3016     0.2293     0.0474     0.0262     0.0042
  26      0.3827     0.3636     0.2981     0.2297     0.0607     0.0226     0.0038
  27      0.3888     0.3585     0.3023     0.2384     0.0646     0.0174     0.0248
  28      0.3742     0.3595     0.2851     0.2125     0.0799     0.0076     0.0234
  29      0.3779     0.3655     0.2972     0.2341     0.0718     0.0050     0.0007
  30      0.3804     0.3640     0.2913     0.2327     0.0820     0.0111     0.0088
  31      0.3761     0.3577     0.2993     0.2350     0.1126     0.0281     0.0003
  32      0.3813     0.3594     0.2880     0.2382     0.1106     0.0301     0.0074
  33      0.3786     0.3591     0.2947     0.2472     0.1147     0.0324     0.0000
  34      0.3812     0.3599     0.2966     0.2318     0.1434     0.0255     0.0158
  35      0.3753     0.3475     0.2908     0.2259     0.1394     0.0089     0.0240
  36      0.3740     0.3557     0.3017     0.2147     0.1266     0.0233     0.0236
  37      0.3772     0.3629     0.2970     0.2130     0.1180     0.0130     0.0142
  38      0.3770     0.3567     0.2936     0.2085     0.1271     0.0076     0.0333
  39      0.3719     0.3592     0.3063     0.2115     0.1115     0.0108     0.0240

m_s, mean of the last iterations; error from 4 blocks, probably too small
near T_N, where the iterations are correlated for longer than a block
  T/W     beta t   m_s                 last   order
  0.020    4.167   0.3789 +/- 0.0013     20   258.0
  0.025    3.333   0.3585 +/- 0.0017     20   205.9
  0.030    2.778   0.2978 +/- 0.0018     20   171.3
  0.033    2.525   0.2288 +/- 0.0050     20   156.3
  0.035    2.381   0.0869 +/- 0.0189     20   146.4
  0.037    2.252   0.0153 +/- 0.0038     20   139.2
  0.040    2.083   0.0180 +/- 0.0055     20   127.8
```

![18 サイト DCA クラスターの交替磁化：七つの温度での DCA 反復に対する収束と、収束した m_s の T/W 依存性](/figs/dca02_afm3d.png)

左図は、シード磁場から交替磁化がどのように発達するかを示します。シード磁場は最初の反復で $m_s\approx0.07$–$0.11$ を与えます。

- **秩序相の奥深く**（$T=0.020$ と $0.025\,W$）では、$m_s$ は 5 回以内の反復で $0.379$ と $0.358$ に収束します。磁化は古典的な値 $1/2$ を大きく下回ります。量子ゆらぎと、中間結合の模型における電荷ゆらぎ（二重占有 $\langle n_\uparrow n_\downarrow\rangle\approx0.075$）が局所モーメントを減らすためです。
- **$T_N$ に近づくと**（$T=0.030$ と $0.033\,W$）、ループは $15$ ～ $20$ 回の反復を必要とし、その後 $m_s$ はそれぞれ $0.298$ と $0.229$ の周りで約 $\pm0.01$ ゆらぎます。
- **$T=0.035\,W$** では、磁化はまず $0.03$–$0.05$ に減衰して $25$ 回の反復の間そこにとどまり、その後 $0.11$–$0.14$ に成長します。これは DCA ループの臨界減速です。$T_N$ のすぐ下では、有限の固定点への引き込みが弱いのです。$0.087\pm0.019$ という値はこの成長の途中を平均したもので、収束しておらず、その誤差棒は不確かさを過小評価しています。
- **$T_N$ より上**（$T=0.037$ と $0.040\,W$）では、磁化は減衰した後 $0$ と $0.05$ の間でゆらぎます。$m_s$ は絶対値で定義されているので、常磁性体の雑音は小さな正の平均値（ここでは $0.015$–$0.02$）を与えますが、これは秩序ではありません。

したがって、$U=0.67\,W$ における 18 サイトクラスターのネール温度は $0.035$ と $0.037\,W$ の間、すなわち $T_N/t\approx0.43$ にあります。$T_N$ 以下では、連続転移に期待されるとおり磁化は急峻に立ち上がり、低温に向かって飽和します（右図）。平均符号はすべての温度で $1$ です。

モンテカルロ・シミュレーションなので、他の種や計算機では DCA ループのゆらぎの範囲内で異なる結果が得られます。$T_N$ の近くではこのゆらぎが大きくなります。

### まとめと展望

$U=0.67\,W$ の半充填三次元 Hubbard 模型は、18 サイトの DCA クラスター上で $T_N\approx0.036\,W$ 以下で反強磁性秩序を示し、その交替磁化は $T=0.020\,W$ で $0.38$ に達します。$T_N$ の近くでは DCA の自己無撞着ループ自体が臨界減速を示すため、転移温度の精度を制限するのは一回のソルバー実行のコストではなく反復の回数です。

1. $T_N$ に最も近い点を `NITER=100` で再実行してください。$T=0.035\,W$ の磁化が落ち着くまでにどれだけかかり、反復ごとのゆらぎはどの程度でしょうか。同じ温度を `dca.H_INIT = 1` から始めて比べてください。ループは上から同じ固定点に到達するでしょうか。
2. `dca.AFM_SELFCONSISTENCY = false` として $T=0.030\,W$ を計算してください。反強磁性秩序はどうなり、二重占有と展開次数はどう変わるでしょうか。
3. $T=0.025\,W$ で `MU = 0.5` として模型を半充填からずらしてください。ドーピングによって反強磁性秩序はどれくらい速く壊れ、負符号問題は現れるでしょうか。
4. 実行時間がずっと短い 8 サイトクラスター `Betts3D-8A` でスキャンを繰り返してください。同じ大きさでも形の異なるクラスターは異なる $T_N$ を与えます。8 サイトの値は 18 サイトの値と比べてどうでしょうか。
5. クラスターを大きくすると $T_N$ は厳密な値に近づきます。[Iskakov and Gull (2022)](https://doi.org/10.1103/PhysRevB.105.045109) は 68 サイトクラスター `Kent3D-68B` の $U=6t$ における交替磁化の二乗を示しています（図 3）。`dca.LATTICE = Kent3D-68B`、`dca.SITES = 68`、`U = 6` として計算機クラスターを使い、その曲線上のいくつかの点を再現してください。$M^2 = (2m_s)^2$、$T_N/t\approx0.34$ です。
