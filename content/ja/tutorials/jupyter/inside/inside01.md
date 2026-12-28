---
title: "Inside ALPS 1：1 回の実行を ALPS の中で追う"
linkTitle: "Inside ALPS 1：1 回の実行を ALPS の中で追う"
description: "1 回の loop シミュレーションを、パラメータから結果ファイルまで、ALPS コードの層に沿って順にたどります。"
toc: true
math: true
weight: 1
cascade:
    type: docs
---
ALPS のチュートリアルの多くは、シミュレーションプログラムをブラックボックスとして扱います。パラメータを入れると数値が出てくる、というものです。このノートブックではその箱を開けます。小さな量子モンテカルロシミュレーションを 1 回実行し、各ステップで立ち止まって、ALPS が何を書き出したか、コードのどの部分が仕事をしたか、最終的な数値がどこから来るのかを見ていきます。

**学ぶこと**

- ALPS のコードが 5 つの層で構成されていること、そして実行の各ステップがどの層を使うか
- `writeInputFiles`、`runApplication`、`loadMeasurements` が実際に何をしているか
- 実行で生成される各ファイルの中身と、結果ファイルを直接読む方法
- Python を使わずにシェルから同じ実行を行う方法

**必要なもの**は Python パッケージだけです：`pip install pyalps`。このノートブックは pyalps 3.1.0 で動作確認しています。

ノートブックをダウンロード: [inside-01-follow-a-run.ipynb](/codes/inside/ja/inside-01-follow-a-run.ipynb)

## 1. コードマップ

ALPS のソースツリーは層状に作られています。各層はその下の層を使います。

```text
 ┌────────────────────────────────────────────────────────────────────────────┐
 │ 1  How you call ALPS     Python package pyalps, command-line tools         │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 2  Simulation programs   loop, dirloop_sse, worm, spinmc, fulldiag,        │
 │                          sparsediag, dmrg, dmft, ct-hyb-segment, maxent …  │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 3  Frameworks            scheduler · parapack · mcbase                     │
 │                          (read parameters, run tasks, checkpoint, collect  │
 │                          measurements)                                     │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 4  Core libraries        lattice · model · alea · random · params · hdf5 · │
 │                          xml · numerics …                                  │
 ├────────────────────────────────────────────────────────────────────────────┤
 │ 5  External packages     Boost · HDF5 · BLAS/LAPACK …                      │
 └────────────────────────────────────────────────────────────────────────────┘
```

- **第 1 層**は利用者が直接触れる部分で、Python の関数と小さなコマンドラインツールです。
- **第 2 層**は手法ごとに 1 つの実行ファイルです。それぞれが独立した C++ プログラムです。
- **第 3 層**はプログラムの土台となる仕組みです。入力ファイルを読み、パラメータセットを順に処理し、チェックポイントを保存し、結果を評価します。ALPS にはこのようなフレームワークが 3 つあり、今回使うプログラム `loop` は **parapack** の上に作られています。
- **第 4 層**はすべてのプログラムで共有されます。同じ格子ライブラリが `loop`、`fulldiag`、`dmrg` のための鎖を作り、同じ ALEA ライブラリがモンテカルロ法のすべての誤差棒を計算します。

pip パッケージにはこれらがすべて、コンパイル済みの形で含まれています。それらを探してみましょう。

```python
import os
import pyalps

pkg = os.path.dirname(pyalps.__file__)
print("pyalps is installed in", pkg)
for sub in ["bin", "lib", "xml", "_ext"]:
    names = sorted(os.listdir(os.path.join(pkg, sub)))
    print(f"\n{sub}/  ({len(names)} files)")
    print("  " + "  ".join(n for n in names if not n.startswith("__")))
```

```text
pyalps is installed in /path/to/site-packages/pyalps

bin/  (26 files)
  alps2fcidump  checksign  convert2xml  ct-hyb-segment  dca  dirloop_sse  dmft  dmrg  fulldiag  fulldiag_evaluate  hirschfye  hybridization  interaction  loop  maxent  parameter2xml  printgraph  qwl  qwl_evaluate  simplemc  snap2vtk  sparsediag  spinmc  spinmc_evaluate  worm  worm_evaluate

lib/  (11 files)
  libalps.3.1.dylib  libalps_accumulators.3.1.dylib  libalps_cli.3.1.dylib  libalps_gf.3.1.dylib  libalps_hdf5.3.1.dylib  libalps_mc.3.1.dylib  libalps_osiris.3.1.dylib  libalps_params.3.1.dylib  libalps_utilities.3.1.dylib  libalps_xml.3.1.dylib  libpyalps_nanobind.dylib

xml/  (12 files)
  ALPS.xsl  QMCXML2text.xsl  archive2plot.xsl  changestylesheet.xsl  helpers.xsl  lattices.xml  models.xml  plot2gp.xsl  plot2mpl.xsl  plot2text.xsl  plot2xmgr.xsl  plot2xsl.xsl

_ext/  (18 files)
  cthyb.abi3.so  cthyb_segment.abi3.so  ctint.abi3.so  maxent_c.abi3.so  pyalea_c.abi3.so  pymcdata_c.abi3.so  pyngsapi_c.abi3.so  pyngsbase_c.abi3.so  pyngshdf5_c.abi3.so  pyngsobservable_c.abi3.so  pyngsobservables_c.abi3.so  pyngsparams_c.abi3.so  pyngsrandom01_c.abi3.so  pyngsresult_c.abi3.so  pyngsresults_c.abi3.so  pytools_c.abi3.so
```

各フォルダはコードマップのいずれかの層に対応します。

| フォルダ | 層 | 内容 |
| :--- | :--- | :--- |
| `bin/` | 2、一部は 1 | シミュレーションプログラム（`loop`、`fulldiag`、…）と `parameter2xml` などのツール |
| `lib/` | 3 と 4 | C++ ライブラリ：`libalps`（フレームワーク、格子、模型、ALEA など）と、別ライブラリの `libalps_hdf5`、`libalps_params`、`libalps_xml` など |
| `xml/` | 4 | ライブラリが実行時に読むデータ：`lattices.xml` と `models.xml` は名前付きの格子と模型を定義し、`.xsl` ファイルは XML 出力をブラウザ向けに整形する |
| `_ext/` | 1 | Python から C++ ライブラリを直接呼ぶためのコンパイル済み Python 拡張 |

以下で呼び出す Python 関数は、パッケージ内の通常の `.py` ファイルにあります。主に `tools.py`（入力の書き出し、プログラムの実行）と `load.py`（結果の読み込み）です。

## 2. 実行の全体像

これからたどる道筋は次のとおりです。各矢印が以下の 1 ステップに対応します。

```text
 parms  (a Python dict)
   │   pyalps.writeInputFiles                                    layer 1
   ▼
 chain.in.xml  +  chain.task1.in.xml        job file and task file
   │   pyalps.runApplication("loop", …)                          layer 1 → 2
   ▼
 loop                                                            layer 2
   │   parapack scheduler: reads the job, runs each task          layer 3
   │   lattice library + lattices.xml → the chain                 layer 4
   │   model library   + models.xml   → the Hamiltonian           layer 4
   │   loop-cluster updates, ALEA measurements, HDF5 checkpoint   layers 2, 4
   ▼
 chain.task1.out.h5   (results)     chain.task1.clone1.h5  (checkpoint)
 chain.task1.out.xml, chain.out.xml (summaries)
   │   pyalps.loadMeasurements                                   layer 1
   ▼
 Energy Density = mean ± error
```

ファイルを見やすくするため、新しいフォルダで作業します。

```python
workdir = "inside01"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)
print("working in", os.getcwd())
```

```text
working in /home/user/inside01
```

## 3. ステップ 1：パラメータ

シミュレーションはパラメータの辞書で記述します。ここでは、スピン 1/2 ハイゼンベルク鎖

$$H = J \sum_{i=1}^{L} \mathbf{S}_i \cdot \mathbf{S}_{i+1}$$

を、$L = 8$ サイトのリング上、温度 $T = 0.5$ でループアルゴリズムによりシミュレートします。

| パラメータ | 使う部分 | 意味 |
| :--- | :--- | :--- |
| `LATTICE`, `L` | 格子ライブラリ（第 4 層） | `lattices.xml` 中の格子の名前と、その長さ |
| `MODEL`, `local_S`, `J` | 模型ライブラリ（第 4 層） | `models.xml` 中の模型の名前と、そのパラメータ |
| `T`, `SWEEPS`, `THERMALIZATION`, `ALGORITHM` | `loop`（第 2 層） | 温度、モンテカルロステップ数、ループアルゴリズムのどの変種を使うか |
| `SEED` | 乱数ライブラリ（第 4 層） | 乱数のシード |

このノートブックに表示されている数値をそのまま再現できるよう、`SEED` を固定しています。指定しない場合、`writeInputFiles` はランダムなシードを選びます。

```python
parms = [{
    "LATTICE": "chain lattice",
    "L": 8,
    "MODEL": "spin",
    "local_S": 0.5,
    "J": 1,
    "T": 0.5,
    "ALGORITHM": "loop",
    "THERMALIZATION": 5000,
    "SWEEPS": 50000,
    "SEED": 42,
}]
```

## 4. ステップ 2：入力ファイル

`writeInputFiles(prefix, parms)` は辞書のリストを XML ファイルに変換します。戻り値は**ジョブファイル**の名前です。

```python
job = pyalps.writeInputFiles("chain", parms)
print("job file:", job)
print("files now:", sorted(os.listdir(".")))
```

```text
job file: chain.in.xml
files now: ['ALPS.xsl', 'chain.in.xml', 'chain.task1.in.xml']
```

```python
print(open("chain.in.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="ALPS.xsl"?>
<JOB xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/job.xsd">
  <OUTPUT file="chain.out.xml"/>
  <TASK status="new">
    <INPUT file="chain.task1.in.xml"/>
    <OUTPUT file="chain.task1.out.xml"/>
  </TASK>
</JOB>
```

ジョブファイルには**タスク**がパラメータセットごとに 1 つずつ並んでいます。各タスクには、その入力ファイルと、プログラムが書き出すべき出力ファイルの名前が書かれています。`parms` に辞書が 3 つあれば、タスクは 3 つになります。パラメータそのものはタスクファイルに入っています。

```python
print(open("chain.task1.in.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="ALPS.xsl"?>
<SIMULATION xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/QMCXML.xsd">
  <PARAMETERS>
<PARAMETER name="LATTICE">chain lattice</PARAMETER>
<PARAMETER name="L">8</PARAMETER>
<PARAMETER name="MODEL">spin</PARAMETER>
<PARAMETER name="local_S">0.5</PARAMETER>
<PARAMETER name="J">1</PARAMETER>
<PARAMETER name="T">0.5</PARAMETER>
<PARAMETER name="ALGORITHM">loop</PARAMETER>
<PARAMETER name="THERMALIZATION">5000</PARAMETER>
<PARAMETER name="SWEEPS">50000</PARAMETER>
<PARAMETER name="SEED">42</PARAMETER>
  </PARAMETERS>
</SIMULATION>
```

`ALPS.xsl` は XML ファイルの隣にコピーされるスタイルシートで、ウェブブラウザで XML ファイルを表として表示できるようにします。この XML 形式は、古くからのプログラム（第 2 層と第 3 層）が読む形式です。scheduler や parapack の上に作られたプログラムはすべて、このようなジョブファイルを受け付けます。

## 5. ステップ 3：プログラムの実行

`runApplication(name, job)` はパッケージの `bin/` フォルダから実行ファイルを探し、ジョブファイルを引数として別プロセスで起動します。Python はプログラムが終了するまで待ち、プログラムのメッセージはセルの下に表示されます。戻り値は終了ステータスと、ジョブの出力ファイルの名前です。

```python
print("executable:", pyalps.check_existence("loop"))
status, out = pyalps.runApplication("loop", job)
print("exit status:", status, " output:", out)
```

```text
executable: /path/to/site-packages/pyalps/bin/loop
/path/to/site-packages/pyalps/bin/loop chain.in.xml
ALPS/looper version 3.2b12-20100128 (2010/01/28)
  multi-cluster quantum Monte Carlo algorithms for spin systems
  available from http://wistaria.comp-phys.org/alps-looper/
  copyright (c) 1997-2010 by Synge Todo <wistaria@comp-phys.org>


using ALPS/parapack scheduler
  a Monte Carlo scheduler for multiple-level parallelization
  copyright (c) 1997-2026 by Synge Todo <wistaria@comp-phys.org>

based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS loop-cluster quantum Monte Carlo:             *
* Framework: [1]; Algorithm: [2], [3], [4]; Implementation: [5]                *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] H. G. Evertz, G. Lana, M. Marcu, Physical Review Letters 70, 875 (1993). *
* [3] B. B. Beard, U.-J. Wiese, Physical Review Letters 77, 5130 (1996).       *
* [4] H. G. Evertz, Advances in Physics 52, 1 (2003).                          *
* [5] S. Todo, K. Kato, Physical Review Letters 87, 047203 (2001).             *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

[2026-Dec-20 11:23:52]: starting scheduler on localhost
  master input file  = /home/user/inside01/chain.in.xml
  master output file = /home/user/inside01/chain.out.xml
  termination file   = [disabled]
  total number of thread(s) = 1
  thread(s) per clone       = 1
  number of thread group(s) = 1
  auto evaluation = yes
[... 6 more lines ...]
  worker dump policy = running workers only
[2026-Dec-20 11:23:52]: task status: total number of tasks = 1
  new = 1, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 0, skipped = 0
[2026-Dec-20 11:23:52]: starting 1 threadgroup(s)
[2026-Dec-20 11:23:52]: dispatching a new clone[1,1] on threadgroup[1]
[2026-Dec-20 11:23:52]: clone[1,1] finished on threadgroup[1]
[2026-Dec-20 11:23:52]: all tasks have been finished
[2026-Dec-20 11:23:52]: task status: total number of tasks = 1
  new = 0, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 1, skipped = 0
[2026-Dec-20 11:23:52]: all threads halted
[2026-Dec-20 11:23:52]: starting evaluation on localhost
evaluating chain.task1.out.xml
  loading clones: 1 
[2026-Dec-20 11:23:52]: all tasks evaluated
exit status: 0  output: chain.out.xml
```

ログをコードマップと照らし合わせて読んでみましょう。

| ログの行 | 何が起きているか | 層 |
| :--- | :--- | :--- |
| コマンドライン（`…/bin/loop chain.in.xml`） | `runApplication` が実行するコマンドを表示 | 1 |
| `ALPS/looper version …` | プログラム本体：`loop` は **looper** のコードからビルドされている | 2 |
| `using ALPS/parapack scheduler` | プログラムの土台となるフレームワーク | 3 |
| `based on the ALPS libraries version …`、引用文献の枠 | 共有ライブラリのバージョンと、引用すべき論文 | 4, 2 |
| `starting scheduler`, `master input file`, `worker dump format = hdf5`, `task status` | **parapack** がジョブファイルを読み、タスクの計画を立てる | 3 |
| `dispatching a new clone[1,1]` … `clone[1,1] finished` | タスク 1 の**クローン**（独立なモンテカルロ実行）が 1 つ走る。その中で格子ライブラリと模型ライブラリが鎖とハミルトニアンを作り、ループアルゴリズムが配位を更新し、ALEA が各測定を記録する | 2, 4 |
| `starting evaluation`, `evaluating chain.task1.out.xml` | parapack がクローンをまとめ、平均と誤差棒を計算する | 3, 4 |

物理（第 2 層）はプログラムの一部にすぎません。入力の読み込み、スケジューリング、チェックポイント、誤差解析はすべて共有の層から来ています。そのため、ALPS のどのプログラムも同じ入力ファイルと出力ファイルを持ちます。

## 6. ステップ 4：実行後に残るファイル

```python
for f in sorted(os.listdir(".")):
    print(f"{os.path.getsize(f):>9,d}  {f}")
```

```text
   18,836  ALPS.xsl
      374  chain.in.xml
      871  chain.out.xml
  460,361  chain.task1.clone1.h5
      692  chain.task1.in.xml
  499,399  chain.task1.out.h5
    1,646  chain.task1.out.xml
```

| ファイル | 書き出すもの | 内容 |
| :--- | :--- | :--- |
| `chain.in.xml`, `chain.task1.in.xml` | `writeInputFiles` | ジョブとそのパラメータ（ステップ 2） |
| `chain.task1.clone1.h5` | parapack（実行中） | クローン 1 の**チェックポイント**：シミュレーションの完全な状態で、中断した実行を再開できる |
| `chain.task1.out.h5` | parapack（評価時） | タスク 1 の HDF5 形式の**結果**：パラメータと、各観測量の平均、誤差など |
| `chain.task1.out.xml` | parapack | タスク 1 の読みやすい要約：パラメータ、シード、実行時間、平均値 |
| `chain.out.xml` | parapack | ジョブファイルを再度書いたもので、各タスクの出力と状態を指す |

解析で重要なのは HDF5 の結果ファイルです。HDF5 は科学データ用のバイナリ形式で、ファイルシステムのように構成されています。**グループ**（フォルダ）が**データセット**（配列や数値）を含みます。ALPS は hdf5 ライブラリ（第 4 層）を通してこれを読み書きし、このライブラリは Python からも `pyalps.hdf5` として使えます。

```python
import pyalps.hdf5 as hdf5

ar = hdf5.archive("chain.task1.out.h5", "r")
print("top level:          ", ar.list_children("/"))
print("parameters:         ", ar.list_children("/parameters"))
obs = ar.list_children("/simulation/results")
print(f"observables ({len(obs)}):", obs[:8], "…")
```

```text
top level:           ['parameters', 'simulation']
parameters:          ['local_S', 'THERMALIZATION', 'T', 'SWEEPS', 'SEED', 'MODEL', 'J', 'L', 'ALGORITHM', 'LATTICE']
observables (42): ['|Magnetization Density|', '|Staggered Magnetization Density|', 'Volume', 'Staggered Magnetization Density^2', 'Magnetization^2', 'Susceptibility', 'Generalized Staggered Magnetization^2', 'Energy^2'] …
```

観測量はすべて同じ構成のグループです。`mean/value` と `mean/error` が結果とその誤差棒、`count` が測定回数、`timeseries` が誤差解析に使われたビン化データです。

```python
base = "/simulation/results/Energy Density"
print(base, "→", ar.list_children(base))
print("count      =", ar[base + "/count"])
print("mean/value =", ar[base + "/mean/value"])
print("mean/error =", ar[base + "/mean/error"])
```

```text
/simulation/results/Energy Density → ['count', 'variance', 'tau', 'timeseries', 'mean', 'sum', 'sum2']
count      = 50000
mean/value = -0.344275
mean/error = 0.00183665066552657
```

## 7. ステップ 5：Python で結果を読み込む

`loadMeasurements(files, observables)` はまさにこれらの数値を読みます。ファイルごとに 1 つのリストを返し、その各要素は `DataSet` で、`props` にパラメータが、`y` に値とその誤差が入っています。

```python
data = pyalps.loadMeasurements(["chain.task1.out.h5"],
                               ["Energy Density", "Susceptibility"])
for d in data[0]:
    print(f"{d.props['observable']:15s} {d.y[0]}    (T = {d.props['T']:g}, L = {d.props['L']:g})")
```

```text
Energy Density  -0.344275 +/- 0.00183665066552657    (T = 0.5, L = 8)
Susceptibility  0.143055 +/- 0.0006223995575776266    (T = 0.5, L = 8)
```

エネルギーはファイル中の `mean/value ± mean/error` と一致しています。`loadMeasurements` はさらにパラメータを付けてくれるので、多数のタスクの結果をまとめてプロットするのに便利です。たとえば `pyalps.collectXY` と `pyalps.plot` を使います。

## 8. 答えの確認

8 スピンのリングには $2^8 = 256$ 個の状態しかないので、NumPy で $H$ を対角化して厳密な熱平均を計算できます。

$$\frac{E}{N} = \frac{1}{N}\frac{\operatorname{Tr} H e^{-H/T}}{Z},\qquad \chi = \frac{1}{N T}\,\frac{\operatorname{Tr} M_z^2 e^{-H/T}}{Z},\qquad M_z = \sum_i S^z_i .$$

`loop` は `Susceptibility` を $\langle M_z^2\rangle/(NT)$ と定義しています。ここでは $\langle M_z\rangle = 0$ なので、これは一様帯磁率です。

```python
import numpy as np

def heisenberg_ring(L):
    sz = np.diag([0.5, -0.5])
    sp = np.array([[0.0, 1.0], [0.0, 0.0]])
    def site_op(o, i):
        m = np.ones((1, 1))
        for k in range(L):
            m = np.kron(m, o if k == i else np.eye(2))
        return m
    H = sum(site_op(sz, i) @ site_op(sz, (i + 1) % L)
            + 0.5 * (site_op(sp, i) @ site_op(sp.T, (i + 1) % L)
                     + site_op(sp.T, i) @ site_op(sp, (i + 1) % L))
            for i in range(L))
    M = sum(site_op(sz, i) for i in range(L))
    return H, M

L, T = 8, 0.5
H, M = heisenberg_ring(L)
E, V = np.linalg.eigh(H)
w = np.exp(-(E - E[0]) / T)
m2 = np.einsum("ji,jk,ki->i", V, M @ M, V)
exact = {"Energy Density": (w * E).sum() / w.sum() / L,
         "Susceptibility": (w * m2).sum() / w.sum() / (L * T)}

for d in data[0]:
    name = d.props["observable"]
    qmc = d.y[0]
    print(f"{name:15s} QMC {qmc.mean:.5f} ± {qmc.error:.5f}   exact {exact[name]:.5f}"
          f"   difference {(qmc.mean - exact[name]) / qmc.error:+.1f} error bars")
```

```text
Energy Density  QMC -0.34427 ± 0.00184   exact -0.34321   difference -0.6 error bars
Susceptibility  QMC 0.14305 ± 0.00062   exact 0.14305   difference +0.0 error bars
```

どちらの結果も、誤差棒の範囲内で厳密値と一致しています。モンテカルロの結果は、およそ 3 回に 2 回は誤差棒 1 つ分以内に、およそ 20 回に 19 回は誤差棒 2 つ分以内に入ると期待されます。

## 9. シェルから同じ実行を行う

Python は第 1 層にすぎません。プログラム自体は Python を必要としません。上の各ステップにはコマンドラインでの対応手順があり、クラスタ上ではこの方法で ALPS を実行します。

1. パラメータをプレーンテキストのファイルに書きます。
2. `parameter2xml` ツールでそれを XML のジョブに変換します。
3. ジョブファイルを指定してプログラムを実行します。

ここでは 3 つのステップを Python から `subprocess` で行います。同じコマンドをターミナルで入力するには、シェルがパッケージの 2 つのフォルダを知っている必要があります。

- `PATH` に、プログラムのある `bin/` を含める必要があります。
- `ALPS_XML_PATH` は `xml/` を指す必要があります。格子ライブラリと模型ライブラリ（第 4 層）は、ここで `lattices.xml`、`models.xml` とスタイルシートを探します。これがないと、プログラムは `Cannot find file ALPS.xsl` と表示して止まります。

`import pyalps` は Python プロセスに `ALPS_XML_PATH` を設定し、Python から起動したプログラムはそれを引き継ぎます。次のセルは、ターミナルに貼り付ける 2 行を表示します。

```python
print(f'export PATH="{os.path.join(pkg, "bin")}:$PATH"')
print(f'export ALPS_XML_PATH="{os.environ["ALPS_XML_PATH"]}"')
```

```text
export PATH="/path/to/site-packages/pyalps/bin:$PATH"
export ALPS_XML_PATH="/path/to/site-packages/pyalps/xml"
```

```python
import subprocess

with open("shellparms", "w") as f:
    f.write('LATTICE = "chain lattice"\n'
            'L = 8\n'
            'MODEL = "spin"\n'
            'local_S = 0.5\n'
            'J = 1\n'
            'T = 0.5\n'
            'ALGORITHM = "loop"\n'
            'THERMALIZATION = 5000\n'
            'SWEEPS = 50000\n'
            'SEED = 42\n')

bindir = os.path.join(pkg, "bin")
for cmd in [["parameter2xml", "shellparms"], ["loop", "shellparms.in.xml"]]:
    print("$", " ".join(cmd))
    subprocess.run([os.path.join(bindir, cmd[0])] + cmd[1:],
                   capture_output=True, check=True)

print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("shellparms")))
shell = pyalps.loadMeasurements(["shellparms.task1.out.h5"], ["Energy Density"])[0][0].y[0]
print("Energy Density from the shell run:", shell)
```

```text
$ parameter2xml shellparms
$ loop shellparms.in.xml

files: ['shellparms', 'shellparms.in.xml', 'shellparms.out.xml', 'shellparms.task1.clone1.h5', 'shellparms.task1.in.xml', 'shellparms.task1.out.h5', 'shellparms.task1.out.xml']
Energy Density from the shell run: -0.344275 +/- 0.00183665
```

`parameter2xml shellparms` は、`writeInputFiles` と同じように `shellparms.in.xml` と `shellparms.task1.in.xml` を書き出します。パラメータとシードが同じなので、`loop` は Python での実行と同じエネルギーを出します。パラメータファイルでは、波括弧の外の行はすべてのタスクに適用され、`{ … }` のブロックはそれぞれ固有の値を持つタスクを 1 つ追加します。

## 10. まとめ

```text
 You write          Layer 1 does                  Layer 2–4 do                       You get
 ─────────          ─────────────                 ────────────                       ───────
 parms dict    ──▶  writeInputFiles  ──▶ .in.xml ─▶ loop: parapack runs the task,  ─▶ .out.h5 ──▶ loadMeasurements
 or parm file  ──▶  parameter2xml                   lattice + model build H,                         ──▶ value ± error
                                                    loop updates, ALEA error bars,
                                                    HDF5 checkpoint and results
```

- `writeInputFiles` と `parameter2xml` は XML ファイルを書き出すだけです。何も実行しません。
- `runApplication` はプログラムを起動するだけです。物理、スケジューリング、統計処理はすべて C++（第 2〜4 層）で行われます。
- `.out.h5` ファイルが完全な結果です。`loadMeasurements` はこれを読みますが、`pyalps.hdf5`、`h5py`、その他の HDF5 ツールでも読めます。

**次へ：** [Inside ALPS 2：ひとつの模型、たくさんのプログラム](../inside02/) では、1 つの独自模型を厳密対角化と 2 種類の量子モンテカルロコードで解くことで、格子ライブラリと模型ライブラリがすべてのプログラムで共有されていることを示します。
