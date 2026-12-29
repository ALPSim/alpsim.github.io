---
title: "Inside ALPS 4：プログラムからプログラムへ"
linkTitle: "Inside ALPS 4：プログラムからプログラムへ"
description: "DMFT 計算のデータを、dmft から不純物ソルバー ct-hyb-segment を経て maxent までたどります。"
toc: true
math: true
weight: 4
cascade:
    type: docs
---
計算によっては、ALPS のプログラムを 1 つだけでなく複数使う必要があります。動的平均場理論（DMFT）では、`dmft` プログラムが自己無撞着ループを回し、反復のたびに別のプログラムである**不純物ソルバー**を呼び出します。その後、`maxent` が虚時間グリーン関数を実振動数軸上のスペクトルに変換します。このノートブックでは、この連鎖に沿ってデータを追いかけます。各プログラムが何を書き出し、次のプログラムが何を読み込むのか、そして連鎖の 1 つの環を手で実行するにはどうすればよいかを見ていきます。

**学べること**

- `dmft` とその不純物ソルバーが HDF5 ファイルを介してデータを受け渡す仕組み
- DMFT 計算のファイルに反復ごとに何が含まれているか
- 不純物ソルバー `ct-hyb-segment` を、`dmft` が渡したのと同じ入力で単独実行する方法
- ソルバーの $G(\tau)$ を `maxent` に渡す方法と、スペクトルをデータと照合する方法

**必要なもの** `pip install pyalps` と `matplotlib`。pyalps 3.1.0 で動作を確認しています。ノートブック全体は約 1 分で実行できます。`ct-hyb-segment` の土台となっている mcbase フレームワークについては [Inside ALPS 3](../inside03/) で説明しています。

ノートブックをダウンロード: [inside-04-programs-feed-programs.ipynb](/codes/inside/ja/inside-04-programs-feed-programs.ipynb)

## 1. コードマップ上の連鎖

```text
   parameters (text file)
        │
        ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ dmft                                     layer 2, own driver │
 │   start from the non-interacting G0                          │
 │   repeat:                                                    │
 │     write the impurity problem      ──▶ solver_in.h5         │
 │       (parameters, Δ(τ), U matrix,      /parameters, /Delta  │
 │        orbital energies)                /Umatrix, /MUvector  │
 │                                                              │
 │     run  "ct-hyb-segment in.h5 out.h5" ─────────────────┐    │
 │                                                         ▼    │
 │                              ┌──────────────────────────────┐│
 │                              │ ct-hyb-segment               ││
 │                              │ layer 2, built on mcbase     ││
 │                              │ samples the impurity, writes ││
 │                              │ /G_tau to out.h5             ││
 │                              └──────────────────────────────┘│
 │     read G(τ)                     ◀── solver_out.h5          │
 │     Fourier transform, self-energy, new G0 (self-consistency)│
 │     write G_tau_k, G_omega_k, selfenergy_k, …                │
 │   until G stops changing (CONVERGED) or MAX_IT               │
 └─────────────────────────────────────────────────────────────┘
        │  G(τ)
        ▼
     maxent                                   layer 2
        │
        ▼
     A(ω): the spectral function
```

`dmft` はソルバーのコードをリンクしているわけではありません。ターミナルで実行するのとまったく同じように、`std::system` でソルバーを別のプログラムとして起動し、2 つの HDF5 ファイルだけを介してやり取りします。ソルバーは 1 つ目のファイルからパラメータと $\Delta$ を読み込み、2 つ目のファイルに `/G_tau` を書き出します。`SOLVER = hybridization` と `SOLVER = ct-hyb-segment` は、このように動作する 2 つのプログラムです。

```python
import os, re, subprocess
import numpy as np
import matplotlib.pyplot as plt
import pyalps
import pyalps.hdf5 as hdf5

workdir = "inside04"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)
```

## 2. モデルとパラメータ

DMFT の標準的なテストケースである、ベーテ格子上の 1 バンド・ハバードモデルを半充填で解きます。ホッピング $t$ のとき、相互作用のない状態密度は半幅 $D = 2t$ の半円になります。ここでは $t = 1/\sqrt2$、すなわち $D = \sqrt2$ とし、逆温度 $\beta = 6$ で $U = 3$ とします。

| パラメータ | 読み込むプログラム | 意味 |
| :--- | :--- | :--- |
| `t`, `U`, `BETA`, `MU`, `H`, `FLAVORS`, `SITES` | `dmft` | 格子模型：ホッピング、相互作用、温度、化学ポテンシャル（0 で半充填）、磁場、2 つのスピンフレーバー、1 サイト |
| `OMEGA_LOOP`, `SYMMETRIZATION`, `MAX_IT`, `CONVERGED` | `dmft` | 自己無撞着ループ：松原振動数で回す、スピン対称性と粒子正孔対称性を課す、`MAX_IT` 回の反復後または $G$ の変化が `CONVERGED` 未満になったら停止 |
| `N`, `NMATSUBARA` | 両方 | 虚時間の点数 $N+1$ と松原振動数の個数 |
| `SOLVER`, `SC_WRITE_DELTA` | `dmft` | 不純物問題を解くプログラム、混成関数 $\Delta(\tau)$ をそれに渡すかどうか |
| `MAX_TIME`, `SWEEPS`, `THERMALIZATION`, `N_MEAS`, `SEED` | ソルバー | 反復ごとのモンテカルロ時間（秒）、ステップ数、シード。`dmft` がソルバー側の名前に変換 |

```python
parms = {
    "t": 1 / np.sqrt(2), "U": 3.0, "BETA": 6.0, "MU": 0.0, "H": 0.0,
    "FLAVORS": 2, "SITES": 1,
    "OMEGA_LOOP": 1, "SYMMETRIZATION": 1, "MAX_IT": 8, "CONVERGED": 0.005,
    "N": 250, "NMATSUBARA": 250,
    "SOLVER": "ct-hyb-segment", "SC_WRITE_DELTA": 1,
    "MAX_TIME": 3, "SWEEPS": 10**8, "THERMALIZATION": 1000, "N_MEAS": 1000, "SEED": 0,
}
parmfile = pyalps.writeParameterFile("hubbard", parms)
print(open(parmfile).read())
```

```text
t = 0.7071067811865475
U = 3.0
BETA = 6.0
MU = 0.0
H = 0.0
FLAVORS = 2
SITES = 1
OMEGA_LOOP = 1
SYMMETRIZATION = 1
MAX_IT = 8
CONVERGED = 0.005
N = 250
NMATSUBARA = 250
SOLVER = "ct-hyb-segment"
SC_WRITE_DELTA = 1
MAX_TIME = 3
SWEEPS = 100000000
THERMALIZATION = 1000
N_MEAS = 1000
SEED = 0
```

`dmft` が読み込むのは `name = value` 形式の行からなるプレーンテキストファイルで、XML ジョブではありません。`dmft` は scheduler や parapack の上に作られてはいないのです。

`dmft` はソルバープログラムを見つける必要があります。環境変数 `ALPS_BIN_PATH` で指定されたフォルダを探します。`pyalps.runDMFT(parmfile)` はこれをパッケージの `bin/` フォルダに設定してから `dmft` を実行します。ここではログを残すため、同じことを `subprocess` で行います。（ターミナルでは、[Inside ALPS 1](../inside01/) で設定した `PATH` と `ALPS_XML_PATH` とあわせて、`ALPS_BIN_PATH` を自分で設定してください。）

```python
dmft = pyalps.check_existence("dmft")
env = dict(os.environ, ALPS_BIN_PATH=os.path.dirname(dmft))
log = subprocess.run([dmft, parmfile], env=env,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout.splitlines()
print(len(log), "lines of log")
```

```text
801 lines of log
```

## 3. ログを読む

ログには、`dmft` のメッセージと、それが起動したすべてのソルバー実行のメッセージが混在しています。`dmft` 自身が出力する行から、ループの経過がわかります：

```python
for line in log:
    if line.startswith(("starting iteration", "dmft:", "convergence loop", "DMFT loop")):
        print(line)
    elif line.startswith("Calling external solver"):
        command = line.split(" as: ")[1]
        print("    runs:", os.path.basename(command.split('"')[1]), *command.split()[1:])
```

```text
starting iteration nr. 1
dmft: MU is measured from half filling: the impurity solver gets the orbital energy MU + sum_j U(f,j)/2 for flavor f, so MU = 0 is half filling for every flavor. Orbital energies: 1.5 1.5
    runs: ct-hyb-segment alps_external_solver_in_QudWxb alps_external_solver_out_ZWfVRp
starting iteration nr. 2
    runs: ct-hyb-segment alps_external_solver_in_9HTuCl alps_external_solver_out_HhiQHA
convergence loop: max diff in dressed Green (Matsubara freq): 0.0740482	(convergency criterion: 0.005)
starting iteration nr. 3
    runs: ct-hyb-segment alps_external_solver_in_zIH9zq alps_external_solver_out_q301UW
convergence loop: max diff in dressed Green (Matsubara freq): 0.0411204	(convergency criterion: 0.005)
starting iteration nr. 4
    runs: ct-hyb-segment alps_external_solver_in_pYobmx alps_external_solver_out_vDDKdo
convergence loop: max diff in dressed Green (Matsubara freq): 0.0211146	(convergency criterion: 0.005)
starting iteration nr. 5
    runs: ct-hyb-segment alps_external_solver_in_gK2zTj alps_external_solver_out_Q9hiOC
convergence loop: max diff in dressed Green (Matsubara freq): 0.0101691	(convergency criterion: 0.005)
starting iteration nr. 6
    runs: ct-hyb-segment alps_external_solver_in_GlBY3O alps_external_solver_out_1hYWjX
convergence loop: max diff in dressed Green (Matsubara freq): 0.00518749	(convergency criterion: 0.005)
starting iteration nr. 7
    runs: ct-hyb-segment alps_external_solver_in_YgFRjo alps_external_solver_out_ZK8QoJ
convergence loop: max diff in dressed Green (Matsubara freq): 0.00158714	(convergency criterion: 0.005)
DMFT loop converged after 7 iterations: max diff 0.00158714 <= CONVERGED = 0.005.
```

- `dmft: MU is measured from half filling …` — `dmft` がパラメータをソルバー用に変換しています。ソルバーには軌道エネルギー $U/2 = 1.5$ が渡され、これが半充填に対応します。
- `runs: ct-hyb-segment alps_external_solver_in_… alps_external_solver_out_…` — 反復ごとにソルバーが新しいプロセスとして起動され、一時ファイルにちなんだ名前の入力用と出力用の HDF5 ファイルが使われます。`dmft` は読み込んだ後に両方を削除します。パラメータ `TMPNAME = name` を指定すると、代わりに `name.in.h5` と `name.out.h5` が使われます。
- `convergence loop: max diff …` — 2 つの反復の間での $G(i\omega_n)$ の最大変化量です。これが `CONVERGED` を下回るとループが止まります。

`dmft` の行の間には、各ソルバー実行が出力する独自のログがあり、次のように始まります：

```python
start = next(i for i, l in enumerate(log) if l.startswith("Calling external solver"))
print("\n".join(l for l in log[start + 1:start + 40] if l.strip() and not l.startswith("*"))[:2500])
```

```text
Warning::parameter U_MATRIX exists, ignoring parameter U
(effective) U matrix with 2 orbitals: 
0 3 
3 0 
(effective) chemical potential with 2 orbitals: 
1.5 1.5 
local configuration: 
0 empty
1 empty
the hybridization function is: 
0 -0.25 -0.25 
1 -0.246668 -0.246668 
2 -0.243407 -0.243407 
3 -0.240214 -0.240214 
4 -0.237089 -0.237089 
5 -0.234029 -0.234029 
6 -0.231034 -0.231034 
7 -0.228102 -0.228102 
8 -0.225231 -0.225231 
9 -0.22242 -0.22242 
... *** etc *** ...
250 -0.25 -0.25 
Hybridization Expansion Simulation CT-HYB
Part of the ALPS DMFT Project
Usage requires citation of the ALPS CT-HYB paper and the ALPS paper
Refer to the documentation for more information.
process 0 starting simulation
based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt
```

## 4. ループのファイル

`dmft` は反復 $k$ ごとにテキストファイルを書き出し、最後のものは番号なしでもう一度書き出します：

```python
files = sorted(os.listdir("."))
iterations = max(int(m.group(1)) for f in files if (m := re.fullmatch(r"G_tau_(\d+)", f)))
print("iterations:", iterations)
print([f for f in files if not re.search(r"_\d+$", f)])
print([f for f in files if f.endswith("_1")])
```

```text
iterations: 7
['Delta_itime.dat', 'G0omega_output', 'G_omega', 'G_tau', 'Im_delta_matsubara.dat', 'hubbard', 'hubbard.h5']
['G0_omega_1', 'G0_omegareal_1', 'G0_tau_1', 'G_omega_1', 'G_omegareal_1', 'G_tau_1', 'selfenergy_1']
```

| ファイル | 内容（列） |
| :--- | :--- |
| `G0_omega_k`, `G0_tau_k` | 反復 $k$ の不純物問題を定める浴のグリーン関数 $\mathcal{G}_0$ |
| `G_tau_k` | ソルバーが返した不純物の $G(\tau)$：$\tau$、続いてフレーバーごとに 1 列 |
| `G_omega_k` | そのフーリエ変換：$\omega_n$、続いてフレーバーごとに $\mathrm{Im}\,G(i\omega_n)$ |
| `selfenergy_k` | $\Sigma(i\omega_n) = \mathcal{G}_0^{-1} - G^{-1}$：$\omega_n$、続いてフレーバーごとに $\mathrm{Re}$ と $\mathrm{Im}$ |
| `Delta_itime.dat` | **最後の**反復でソルバーに渡された混成関数 $\Delta(\tau)$ |
| `G0omega_output` | 最後の $\mathcal{G}_0$。`G0OMEGA_INPUT = G0omega_output` で計算を継続するためのもの |
| `hubbard.h5` | パラメータと全反復の HDF5 データ |

各反復の $G(\tau)$ と $\Sigma(i\omega_n)$ をプロットすると、ループが収束していく様子がわかります：

```python
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
for k in range(1, iterations + 1):
    g = np.loadtxt(f"G_tau_{k}")
    s = np.loadtxt(f"selfenergy_{k}")
    color = plt.cm.viridis(k / iterations)
    ax1.plot(g[:, 0], g[:, 1], color=color, label=f"iteration {k}")
    ax2.plot(s[:30, 0], s[:30, 2], "o-", ms=3, color=color)
ax1.set(xlabel=r"$\tau$", ylabel=r"$G(\tau)$", title="impurity Green's function")
ax2.set(xlabel=r"$\omega_n$", ylabel=r"Im $\Sigma(i\omega_n)$", title="self-energy")
ax1.legend(fontsize=8)
plt.tight_layout()
plt.show()
```

![](/figs/inside/inside-04-programs-feed-programs-1.png)

最初の反復は相互作用のない浴から出発するため、$|G(\beta/2)|$ が大きすぎます。つまり $\omega = 0$ 付近の重みが大きすぎます。それ以降の曲線は互いに重なっています。半充填で要求されるとおり、どの反復でも $G(0) = G(\beta) = -1/2$ です。

## 5. ソルバーを手で実行する

ソルバーが普通のプログラムであることを確かめるため、最後の反復の不純物問題を自分で `ct-hyb-segment` に与えてみます。`Delta_itime.dat` には $\Delta(\tau)$ が入っています。$\tau$ の点ごとに 1 行で、$\tau$ の後にフレーバーごとに 1 列が続きます。これはソルバーが読み込むテキスト形式です（1 列目はラベルとしてのみ使われます）。

`ct-hyb-segment` は INI ファイルを読み込みます。その `MU` は `dmft` と同じく半充填から測られるので、`MU = 0` とすれば `dmft` が渡したのと同じ軌道エネルギー $U/2$ になります。モンテカルロ部分のオプションには接頭辞 `cthyb.` が付きます。結果は `sim.h5` に書き出されます。

```python
with open("impurity.ini", "w") as f:
    f.write(f'''BETA = {parms["BETA"]}
U = {parms["U"]}
MU = 0
FLAVORS = 2
N = {parms["N"]}
NMATSUBARA = {parms["NMATSUBARA"]}
MAX_TIME = 10
SEED = 1
cthyb.DELTA = "Delta_itime.dat"
cthyb.N_MEAS = 10
cthyb.SWEEPS = 1000000000
cthyb.THERMALIZATION = 10000
''')

run = subprocess.run([pyalps.check_existence("ct-hyb-segment"), "impurity.ini"],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print("exit status", run.returncode)
print("new files:", sorted(set(os.listdir(".")) - set(files) - {"impurity.ini"}))
```

```text
exit status 0
new files: ['Fw.dat', 'Gw.dat', 'Sw.dat', 'sim.h5']
```

`sim.h5` は、`dmft` が各ソルバー実行の後に読み込むのと同じ種類のファイルです。`/G_tau/0/mean/value` はフレーバー 0 の $G(\tau)$ です。`/simulation/results` には誤差棒付きのモンテカルロ観測量が入っており、その中には `g_0`（誤差付きで測定された $G(\tau)$）や密度があります。

```python
ar = hdf5.archive("sim.h5", "r")
print("top level:", ar.list_children("/"))
print("results:  ", ar.list_children("/simulation/results")[:10], "…")

G = (ar["/G_tau/0/mean/value"] + ar["/G_tau/1/mean/value"]) / 2          # 2 つのスピンについて平均
dG = np.hypot(ar["/simulation/results/g_0/mean/error"],
              ar["/simulation/results/g_1/mean/error"]) / 2
dG[0], dG[-1] = dG[1], dG[-2]       # 端点は密度で固定されるので、隣の点の誤差を使う
for f in (0, 1):
    n, dn = ar[f"/simulation/results/density_{f}/mean/value"], ar[f"/simulation/results/density_{f}/mean/error"]
    print(f"density of flavor {f}: {n:.4f} ± {dn:.4f}")
```

```text
top level: ['parameters', 'simulation', 'G_omega', 'F_omega', 'G_tau', 'S_omega']
results:   ['order_1', 'gw_re_1', 'density_0', 'density_1', 'g_1', 'gw_re_0', 'order_histogram_1', 'gw_im_0', 'g_0', 'order_histogram_total'] …
density of flavor 0: 0.5014 ± 0.0062
density of flavor 1: 0.4984 ± 0.0062
```

2 つの密度はいずれも誤差棒の範囲で $1/2$ であり、ソルバーは半充填にあります。その $G(\tau)$ を、最後の反復で `dmft` が自身のソルバー実行から得たものと比べてみます：

```python
tau, G_dmft = np.loadtxt(f"G_tau_{iterations}", usecols=(0, 1), unpack=True)
mid = len(tau) // 2
dev = (G - G_dmft) / dG
print(f"G(beta/2): by hand {G[mid]:.4f} ± {dG[mid]:.4f}   from dmft {G_dmft[mid]:.4f}")
print(f"points within 2 error bars: {np.mean(abs(dev) < 2):.0%}")

plt.figure(figsize=(5, 3.5))
plt.errorbar(tau, G, dG, fmt=".", ms=2, lw=0.5, label="ct-hyb-segment by hand")
plt.plot(tau, G_dmft, "r-", label=f"dmft, iteration {iterations}")
plt.xlabel(r"$\tau$"); plt.ylabel(r"$G(\tau)$"); plt.legend()
plt.show()
```

```text
G(beta/2): by hand -0.0766 ± 0.0042   from dmft -0.0735
points within 2 error bars: 96%
```

![](/figs/inside/inside-04-programs-feed-programs-2.png)

2 つはモンテカルロ誤差の範囲で一致しています。同じ $\Delta(\tau)$ を与えれば、`dmft` が起動してもあなたが起動しても、ソルバーは同じ $G(\tau)$ を計算します。（`dmft` の曲線のほうが滑らかなのは、`SYMMETRIZATION = 1` により `dmft` がスピン対称性と粒子正孔対称性について平均をとっているためです。）

ソルバーは別プロセスを使わずに Python の中からも利用できます。`pyalps.cthyb_segment.solve(parameters)` は、コンパイル済み拡張モジュール（コードマップの第 1 層）を通じて同じ C++ コードを呼び出します。パラメータは INI ファイルの場合と同じです。

## 6. `maxent` で $G(\tau)$ からスペクトルへ

$G(\tau)$ とスペクトル関数 $A(\omega)$ は次の関係で結ばれています。

$$G(\tau) = -\int d\omega\, \frac{e^{-\tau\omega}}{1 + e^{-\beta\omega}}\, A(\omega).$$

ノイズを含む $G(\tau)$ から $A(\omega)$ を復元するのは不良設定問題です。`maxent` は、データをその誤差棒の範囲で再現する、最も確からしい滑らかなスペクトルを選びます。そのためには誤差棒が必要であり、これが `dmft` のテキストファイルではなくソルバー自身の出力を使う理由です。`maxent` は、$0$ から $\beta$ までの等間隔な $N+1$ 点上で、インデックス、値、誤差の行としてデータを読み込みます。

```python
import pyalps.maxent

np.savetxt("Gtau_for_maxent.dat", np.column_stack([np.arange(len(G)), G, dG]),
           fmt=["%d", "%.12e", "%.12e"])

pyalps.maxent.AnalyticContinuation({
    "BETA": parms["BETA"],
    "NDAT": len(G),
    "DATA": "Gtau_for_maxent.dat",
    "OMEGA_MAX": 6.0,
    "NFREQ": 400,
    "TEXT_OUTPUT": True,
    "BASENAME": "spectrum",
})
print("maxent wrote:", sorted(f for f in os.listdir(".") if f.startswith("spectrum")))
```

```text
Using flat default model
using kernel fermionic in domain time without ph symmetry
# 0	9101.26
# 1	5747.34
# 2	3506.45
# 3	2100.18
# 4	1094.61
# 5	521.512
# 6	233.58
# 7	98.7564
# 8	39.0738
# 9	14.4982
# 10	5.0815
# 11	1.69688
# 12	0.531149
# 13	0.158095
minimal chi2: 0.9335
based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS maximum entropy analytic continuation         *
* (CQMP/Maxent):                                                               *
* Framework: [1]; Algorithm: [2], [3]; Implementation: [4]                     *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] R. K. Bryan, European Biophysics Journal 18, 165 (1990).                 *
* [3] M. Jarrell, J. E. Gubernatis, Physics Reports 269, 133 (1996).           *
* [4] R. Levy, J. P. F. LeBlanc, E. Gull, Computer Physics Communications 215, *
*     149 (2017).                                                              *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

posterior probability of the default model: 3.37625e-70
maxent wrote: ['spectrum.avspec.dat', 'spectrum.chi2.dat', 'spectrum.chispec.dat', 'spectrum.fits.dat', 'spectrum.maxspec.dat', 'spectrum.out.h5', 'spectrum.prob.dat', 'spectrum.spex.dat']
[... 47 more lines ...]
alpha it: 46	Q = 0.5chi^2-\alpha*entropy: 118.782	norm: 1.00321	
alpha it: 47	Q = 0.5chi^2-\alpha*entropy: 118.723	norm: 1.00296	
alpha it: 48	Q = 0.5chi^2-\alpha*entropy: 118.671	norm: 1.00274	
alpha it: 49	Q = 0.5chi^2-\alpha*entropy: 118.626	norm: 1.00255	
alpha it: 50	Q = 0.5chi^2-\alpha*entropy: 118.587	norm: 1.00239	
alpha it: 51	Q = 0.5chi^2-\alpha*entropy: 118.553	norm: 1.00226	
alpha it: 52	Q = 0.5chi^2-\alpha*entropy: 118.523	norm: 1.00214	
alpha it: 53	Q = 0.5chi^2-\alpha*entropy: 118.497	norm: 1.00205	
alpha it: 54	Q = 0.5chi^2-\alpha*entropy: 118.475	norm: 1.00197	
alpha it: 55	Q = 0.5chi^2-\alpha*entropy: 118.456	norm: 1.00191	
alpha it: 56	Q = 0.5chi^2-\alpha*entropy: 118.44	norm: 1.00187	
alpha it: 57	Q = 0.5chi^2-\alpha*entropy: 118.426	norm: 1.00183	
alpha it: 58	Q = 0.5chi^2-\alpha*entropy: 118.414	norm: 1.00181	
alpha it: 59	Q = 0.5chi^2-\alpha*entropy: 118.403	norm: 1.00179	
Ng: 9.22631
```

`maxent` は核の特異値と、各 $\alpha$ についての進行状況を表示します。これも独立したプログラムであり（ターミナルからは `maxent spectrum.in.h5`）、`pyalps.maxent.AnalyticContinuation` は同じコードを Python の中で実行します。`spectrum.avspec.dat` には正則化パラメータ $\alpha$ について平均したスペクトルが入っており、列は $\omega$、$A(\omega)$、デフォルトモデルです。

```python
w, A, default = np.loadtxt("spectrum.avspec.dat", unpack=True)
dw = w[1] - w[0]

plt.figure(figsize=(5, 3.5))
plt.plot(w, A, label="DMFT + MaxEnt, U = 3")
D = np.sqrt(2)
w0 = np.linspace(-D, D, 400)
plt.plot(w0, 2 / (np.pi * D**2) * np.sqrt(D**2 - w0**2), "k--", lw=1, label="U = 0 (semicircle)")
plt.xlabel(r"$\omega$"); plt.ylabel(r"$A(\omega)$"); plt.legend(loc="upper right", fontsize=8); plt.xlim(-5, 5)
plt.show()

print(f"total weight  ∫A dω = {A.sum() * dw:.3f}   (should be close to 1)")
```

![](/figs/inside/inside-04-programs-feed-programs-3.png)

```text
total weight  ∫A dω = 1.016   (should be close to 1)
```

相互作用のない半円と比べると、相互作用によって重みが $\omega = 0$ から 2 つの幅広いサイドピークへ移っています。$U = 3 \approx 2.1\,D$ でこの温度では、系はモット・クロスオーバーの近くにあります。細い準粒子ピークや鋭いハバードバンドのような細かい構造を見るには、より小さな誤差棒が必要です。MaxEnt はデータが裏付けるものしか示しません。

**スペクトルをデータと照合する。** スペクトルの良し悪しはフィットの良し悪しで決まります。$A(\omega)$ を核に代入し直すと、入力した $G(\tau)$ がその誤差棒の範囲で再現されなければなりません：

```python
K = -np.exp(-np.outer(tau, w)) / (1 + np.exp(-parms["BETA"] * w))
G_back = K @ A * dw
chi2 = np.mean(((G_back - G) / dG) ** 2)
print(f"G(beta/2): data {G[mid]:.4f} ± {dG[mid]:.4f}   from the spectrum {G_back[mid]:.4f}")
print(f"mean squared deviation in units of the error bars: {chi2:.2f}   (about 1 for a good fit)")
```

```text
G(beta/2): data -0.0766 ± 0.0042   from the spectrum -0.0724
mean squared deviation in units of the error bars: 0.98   (about 1 for a good fit)
```

## 7. まとめ

```text
 hubbard (text parameters)
   │  dmft  ──writes──▶ solver_in.h5 ──▶ ct-hyb-segment ──▶ solver_out.h5 ──reads──▶ dmft    × iterations
   │                                     (or: hybridization, or your own program)
   ▼
 G_tau_k, G_omega_k, selfenergy_k, Delta_itime.dat, hubbard.h5
   │  ct-hyb-segment impurity.ini   (one link of the chain, by hand)
   ▼
 sim.h5 : G(τ) with error bars
   │  maxent
   ▼
 spectrum.avspec.dat : A(ω)
```

- `dmft` はドライバーです。自己無撞着計算を行い、不純物問題は別のプログラムに任せます。両者は決まったパス（`/parameters`、`/Delta`、`/G_tau`）を持つ HDF5 ファイルだけでつながっています。
- 各環は単独で実行できます。これにより、ソルバーをテストしたり、計算を継続したり、連鎖の中の 1 つのプログラムを置き換えたりできます。
- 異なるフレームワークのプログラムが協調して動くのは、コードを共有しているからではなく、第 4 層のファイル形式（HDF5、ALPS パラメータ）を共有しているからです。
- 解析接続には誤差棒が必要です。そのため `maxent` にはソルバーのモンテカルロ出力を与え、スペクトルがデータを再現することを必ず確認してください。
