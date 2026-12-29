---
title: "Inside ALPS 2：ひとつの模型、たくさんのプログラム"
linkTitle: "Inside ALPS 2：ひとつの模型、たくさんのプログラム"
description: "すべての ALPS プログラムが共有する格子・模型ライブラリ：独自の模型を定義し、fulldiag、loop、dirloop_sse で解きます。"
toc: true
math: true
weight: 2
cascade:
    type: docs
---
[Inside ALPS 1](../inside01/) では、`loop` の 1 回の実行をパラメータから結果まで追いました。このノートブックでは、すべてのプログラムの下にある層、つまり **格子ライブラリと模型ライブラリ** を見ていきます。小さな XML ファイルで独自の模型を定義し、厳密対角化と 2 つの量子モンテカルロコードという 3 つの異なるプログラムで、C++ を一行も書かずに解きます。

**このノートブックで学ぶこと**

- `"chain lattice"` のような格子や `"spin"` のような模型がどこで定義されているか、そしてその定義が何を意味するか
- 独自の模型ファイルを書き、`MODEL_LIBRARY` パラメータで使う方法
- `fulldiag`、`loop`、`dirloop_sse` が同じ模型で一致する理由と、プログラムが模型を受け付けない場合

**必要なもの:** `pip install pyalps`。pyalps 3.1.0 で動作確認済みです。先に [Inside ALPS 1](../inside01/) を読んでおくと理解しやすくなります。

ノートブックをダウンロード: [inside-02-one-model-many-programs.ipynb](/codes/inside/ja/inside-02-one-model-many-programs.ipynb)

## 1. コードマップ上でのこのノートブックの位置

```text
                     parameters:  LATTICE, L, MODEL, J, D, …
                                       │
            ┌──────────────────────────┼──────────────────────────┐
            ▼                          ▼                          ▼
        fulldiag                     loop                    dirloop_sse        layer 2: programs
   (exact diagonalization)   (loop-cluster QMC)         (directed-loop SSE QMC)
       scheduler                  parapack                   scheduler          layer 3: frameworks
            └──────────────────────────┼──────────────────────────┘
                                       ▼
                 lattice library  ◀──  lattices.xml                             layer 4: core libraries
                 model library    ◀──  models.xml, or your own file
```

3 つのプログラムのどれにも、ハミルトニアンの式は書かれていません。各プログラムはサイトとボンドを格子ライブラリに、演算子とその行列要素を模型ライブラリに問い合わせます。そのため 1 つのパラメータセットが 3 つすべてで使え、新しい模型には新しい XML ファイルだけで済みます。

```python
import os
import pyalps

pkg = os.path.dirname(pyalps.__file__)
xmldir = os.path.join(pkg, "xml")
bindir = os.path.join(pkg, "bin")

workdir = "inside02"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)

def show(path, start, end):
    # start を含む行から end を含む行までのファイルの一部を表示する
    lines = open(path).read().splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i, len(lines)) if end in lines[k])
    print("\n".join(lines[i:j + 1]))
```

## 2. 格子ライブラリ

`LATTICE = "chain lattice"` は名前です。格子ライブラリはこの名前を `lattices.xml` から探します。このファイルは ALPS がプログラムと同じ場所にインストールします。格子は 3 つの部品から組み立てられます。

```python
lattices = os.path.join(xmldir, "lattices.xml")
show(lattices, '<LATTICE name="chain lattice"', "</LATTICE>")
print()
show(lattices, '<UNITCELL name="simple1d"', "</UNITCELL>")
print()
show(lattices, '<LATTICEGRAPH name = "chain lattice"', "</LATTICEGRAPH>")
```

```text
<LATTICE name="chain lattice" dimension="1">
  <PARAMETER name="a" default="1"/>
  <BASIS><VECTOR>a</VECTOR></BASIS>
  <RECIPROCALBASIS><VECTOR>2*pi/a</VECTOR></RECIPROCALBASIS>
</LATTICE>

<UNITCELL name="simple1d" dimension="1">
  <VERTEX/>
  <EDGE><SOURCE vertex="1" offset="0"/><TARGET vertex="1" offset="1"/></EDGE>
</UNITCELL>

<LATTICEGRAPH name = "chain lattice">
  <FINITELATTICE>
    <LATTICE ref="chain lattice"/>
    <EXTENT dimension="1" size ="L"/>
    <BOUNDARY type="periodic"/>
  </FINITELATTICE>
  <UNITCELL ref="simple1d"/>
</LATTICEGRAPH>
```

- `LATTICE` は幾何を与えます。1 次元で、格子定数は `a` です。
- `simple1d` という名前の `UNITCELL` は、1 つのサイト（`VERTEX`）と、そのサイトから隣の単位胞の同じサイトへ向かう 1 本のボンド（`EDGE`）を持ちます（`offset="1"`）。
- `LATTICEGRAPH` はこれらをまとめます。単位胞を `L` 回繰り返し（`EXTENT size="L"`）、周期境界条件を課します。

プログラム自身はこのファイルを読みません。パラメータを格子ライブラリに渡し、格子ライブラリがサイトとボンドからなる **グラフ** を返します。ツール `printgraph` を使うと、パラメータファイルに対するこのグラフを表示できます。

```python
import subprocess

with open("lattice_parms", "w") as f:
    f.write('LATTICE = "chain lattice"\nL = 6\n')
print(subprocess.run([os.path.join(bindir, "printgraph"), "lattice_parms"],
                     capture_output=True, text=True, check=True).stdout)
```

```text
<GRAPH dimension="1" vertices="6" edges="6">
  <VERTEX id="1" type="0"><COORDINATE>0</COORDINATE></VERTEX>
  <VERTEX id="2" type="0"><COORDINATE>1</COORDINATE></VERTEX>
  <VERTEX id="3" type="0"><COORDINATE>2</COORDINATE></VERTEX>
  <VERTEX id="4" type="0"><COORDINATE>3</COORDINATE></VERTEX>
  <VERTEX id="5" type="0"><COORDINATE>4</COORDINATE></VERTEX>
  <VERTEX id="6" type="0"><COORDINATE>5</COORDINATE></VERTEX>
  <EDGE source="1" target="2" id="1" type="0" vector="1"/>
  <EDGE source="2" target="3" id="2" type="0" vector="1"/>
  <EDGE source="3" target="4" id="3" type="0" vector="1"/>
  <EDGE source="4" target="5" id="4" type="0" vector="1"/>
  <EDGE source="5" target="6" id="5" type="0" vector="1"/>
  <EDGE source="6" target="1" id="6" type="0" vector="1"/>
</GRAPH>
```

6 つのサイトと 6 本のボンドがあり、最後のボンド（`6 → 1`）が環を閉じています。このノートブックのすべてのプログラムは、まさにこのグラフの上で計算します。`"open chain lattice"` なら同じサイトでボンドが 1 本少なくなり、`"square lattice"` に `L` と `W` を与えると 2 次元のグラフになります。独自の格子をファイルで定義し、`LATTICE_LIBRARY` で渡すこともできます。その方法は格子のチュートリアル（LM-00、LM-01）で説明しています。

## 3. 模型ライブラリ

`MODEL = "spin"` も名前で、`models.xml` から探されます。ALPS が `"spin"` に使うハミルトニアンは次のとおりです。

```python
models = os.path.join(xmldir, "models.xml")
show(models, '<HAMILTONIAN name="spin">', "</HAMILTONIAN>")
```

```text
<HAMILTONIAN name="spin">
  <PARAMETER name="J0" default="0"/>
  <PARAMETER name="J" default="J0"/>
  <PARAMETER name="Jz" default="J"/>
  <PARAMETER name="Jxy" default="J"/>
  <PARAMETER name="Jz0" default="Jz"/>
  <PARAMETER name="Jxy0" default="Jxy"/>
  <PARAMETER name="J1" default="0"/>
  <PARAMETER name="J'" default="J1"/>
  <PARAMETER name="Jz'" default="J'"/>
  <PARAMETER name="Jxy'" default="J'"/>
  <PARAMETER name="Jz1" default="Jz'"/>
  <PARAMETER name="Jxy1" default="Jxy'"/>
  <PARAMETER name="h" default="0"/>
  <PARAMETER name="Gamma" default="0"/>
  <PARAMETER name="D" default="0"/>
  <PARAMETER name="K" default="0"/>
  <PARAMETER name="K0" default="K"/>
  <BASIS ref="spin"/>
  <SITETERM site="i">
  <PARAMETER name="h#" default="h"/>
  <PARAMETER name="Gamma#" default="Gamma"/>
  <PARAMETER name="D#" default="D"/>
    -h#*Sz(i)-Gamma#*Sx(i)+D#*Sz(i)*Sz(i)
  </SITETERM> 
  <BONDTERM source="i" target="j">
    <PARAMETER name="J#" default="0"/>
    <PARAMETER name="Jz#" default="J#"/>
    <PARAMETER name="Jxy#" default="J#"/>
    <PARAMETER name="K#" default="0"/>
    Jz#*Sz(i)*Sz(j)+Jxy#*exchange_xy(i,j)+K#*biquadratic(i,j)
  </BONDTERM>
</HAMILTONIAN>
```

模型の定義は、紙の上で書くハミルトニアンと同じ部分からなります。

| XML | 意味 |
| :--- | :--- |
| `<PARAMETER name="J" default="J0"/>` | 結合定数とその既定値。パラメータで与えた値が優先される |
| `<BASIS ref="spin"/>` | 局所状態と演算子。スピン $S$ なら状態 $S^z = -S, …, S$ と演算子 `Sz`、`Splus`、`Sminus` |
| `<SITETERM>` | 各サイト $i$ の項。ここでは $-h S^z_i - \Gamma S^x_i + D (S^z_i)^2$ |
| `<BONDTERM>` | グラフの各ボンド $(i, j)$ の項。ここでは $J_z S^z_i S^z_j + J_{xy}(S^x_i S^x_j + S^y_i S^y_j) + K(\ldots)^2$ |

模型ライブラリは、これらの項を格子ライブラリのグラフと組み合わせて、全ハミルトニアンを構成します。プログラムの要求に応じて、演算子の式として、あるいは行列として構成します。

## 4. 独自の模型を書く

単一イオン異方性を持つスピン 1 のハイゼンベルク鎖

$$H = J \sum_{\langle i,j \rangle} \mathbf{S}_i\cdot\mathbf{S}_j + D \sum_i (S^z_i)^2 ,$$

を独自のファイルで定義します（組み込みの `"spin"` 模型はこの場合をすでに含んでいますが、書き出すとすべての部品が見えます）。`MODEL_LIBRARY` で渡した模型ファイルは、その実行では `models.xml` の代わりに使われます。そのため、使う基底もこのファイルの中で定義しなければなりません。

```python
my_models = """<MODELS>
  <SITEBASIS name="spin">
    <PARAMETER name="local_S" default="1"/>
    <QUANTUMNUMBER name="S" min="local_S" max="local_S"/>
    <QUANTUMNUMBER name="Sz" min="-S" max="S"/>
    <OPERATOR name="Splus" matrixelement="sqrt(S*(S+1)-Sz*(Sz+1))">
      <CHANGE quantumnumber="Sz" change="1"/>
    </OPERATOR>
    <OPERATOR name="Sminus" matrixelement="sqrt(S*(S+1)-Sz*(Sz-1))">
      <CHANGE quantumnumber="Sz" change="-1"/>
    </OPERATOR>
    <OPERATOR name="Sz" matrixelement="Sz"/>
  </SITEBASIS>

  <BASIS name="spin">
    <SITEBASIS ref="spin"/>
    <CONSTRAINT quantumnumber="Sz" value="Sz_total"/>
  </BASIS>

  <HAMILTONIAN name="anisotropic spin chain">
    <PARAMETER name="J" default="1"/>
    <PARAMETER name="D" default="0"/>
    <BASIS ref="spin"/>
    <SITETERM site="i">
      D*Sz(i)*Sz(i)
    </SITETERM>
    <BONDTERM source="i" target="j">
      J*(Sz(i)*Sz(j) + 1/2*(Splus(i)*Sminus(j) + Sminus(i)*Splus(j)))
    </BONDTERM>
  </HAMILTONIAN>
</MODELS>
"""
with open("my_models.xml", "w") as f:
    f.write(my_models)
```

下から順に読んでいきます。

- `HAMILTONIAN` は、基底の演算子を使って $H$ を書きます。$\mathbf{S}_i\cdot\mathbf{S}_j = S^z_i S^z_j + \tfrac12(S^+_i S^-_j + S^-_i S^+_j)$ です。
- `BASIS` は、サイト基底から多サイトの状態を作ります。その `CONSTRAINT` は、全 $S^z$ を $H$ が保存する量子数として指定します。これを利用できるプログラムは、問題を全 $S^z$ が一定のセクターに分割できます。
- `SITEBASIS` は、1 サイトの量子数（$S$ と $S^z$）と各演算子の行列要素を列挙します。`Splus` は行列要素 $\sqrt{S(S+1) - S^z(S^z+1)}$ で $S^z$ を 1 だけ上げます。

次のパラメータで、ファイル、その中の模型、格子、結合定数を選びます。これを 3 つのプログラムすべてで共有します。

```python
common = {
    "LATTICE": "chain lattice",
    "L": 6,
    "MODEL_LIBRARY": "my_models.xml",
    "MODEL": "anisotropic spin chain",
    "local_S": 1,
    "J": 1,
    "D": 0.5,
}
T = 0.5
```

## 5. プログラム 1：`fulldiag` による厳密対角化

スピン 1 が 6 個あると状態数は $3^6 = 729$ で、すべての固有値を計算できるほど少数です。`fulldiag` は模型ライブラリにハミルトニアンの **行列** を問い合わせます。`CONSERVED_QUANTUMNUMBERS = "Sz"` を設定したので、全 $S^z$ の値ごとに 1 つのブロックを受け取り、各ブロックを対角化します。

```python
ed_parms = dict(common, CONSERVED_QUANTUMNUMBERS="Sz")
job = pyalps.writeInputFiles("ed", [ed_parms])
status, _ = pyalps.runApplication("fulldiag", job)
print("exit status", status)
```

```text
/path/to/site-packages/pyalps/bin/fulldiag ed.in.xml
ALPS full diagonalization application version 1.1
  available from http://alps.comp-phys.org/
  copyright (c) 2003-2007 by Matthias Troyer <troyer@comp-phys.org>
                          and Andreas Honecker <ahoneck@uni-goettingen.de>

using the ALPS parallelizing scheduler
  copyright (c) 1994-2006 by Matthias Troyer <troyer@comp-phys.org>.

based on the ALPS libraries version 3.1.0
  available from https://alps.comp-phys.org/
  copyright (c) 1994-2026 by the ALPS collaboration.
  Licensed under the MIT License.
  License text: https://github.com/ALPSim/ALPS/blob/master/LICENSE.txt

********************************************************************************
* Recommended citations for ALPS full diagonalization:                         *
* Framework: [1]; Implementation: [1], [2]                                     *
* [1] F. Alet et al., The ALPS project release 3.0: open source software for   *
*     strongly correlated systems, arXiv:2610.03884 (2026); preprint.          *
* [2] M. Troyer, B. Ammon, E. Heeb, Computing in Object-Oriented Parallel      *
*     Environments 1505, 191 (1998).                                           *
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

parsing task files ... 
Starting task 1.
Quantumnumber Sz going from -6 to 6 with increment 1
Checking if it is finished: not yet, next check in 60 seconds ( 0% done).
Halted Simulation 1
This task took 2 seconds.
Checkpointing Simulation 1
Finished with everything.
exit status 0
```

`fulldiag` は **scheduler** フレームワークの上に作られているため、そのログはノートブック 1 の `loop` の parapack のログとは見た目が異なります（`using the ALPS parallelizing scheduler`、`Starting task 1.`）。しかし、ファイルは同じパターンに従います。`ed.in.xml`、`ed.task1.in.xml`、そして結果は `ed.task1.out.h5` に入ります。

結果ファイルにはスペクトルが、セクターごとにエネルギーのリストとして保存されています。`loadSpectra` でこれを読み込みます。各セクターは `props` に自身の量子数を持っています。

```python
import numpy as np

sectors = pyalps.loadSpectra(pyalps.getResultFiles(prefix="ed"))[0]
energies = np.concatenate([s.y for s in sectors])
sz = np.concatenate([np.full(len(s.y), float(s.props["Sz"])) for s in sectors])
print(len(sectors), "sectors,", len(energies), "eigenvalues in total")
for s in sectors[:3]:
    print(f"  Sz = {float(s.props['Sz']):+.0f}, momentum {s.props['TOTAL_MOMENTUM']}: "
          f"{len(s.y)} states, lowest {min(s.y):.5f}")
print("ground-state energy:", energies.min())
```

```text
68 sectors, 729 eigenvalues in total
  Sz = -6, momentum 0.0: 1 states, lowest 9.00000
  Sz = +2, momentum 2.0943951023931953: 16 states, lowest -2.56303
  Sz = +4, momentum 1.0471975511965976: 3 states, lowest 2.22661
ground-state energy: -6.816205955097558
```

すべての固有値 $E_n$ とその全 $S^z_n$ がわかれば、熱平均は和で求まります。

$$\frac{E}{N} = \frac{1}{N}\frac{\sum_n E_n e^{-E_n/T}}{\sum_n e^{-E_n/T}},\qquad \chi = \frac{1}{NT}\frac{\sum_n (S^z_n)^2 e^{-E_n/T}}{\sum_n e^{-E_n/T}} .$$

```python
w = np.exp(-(energies - energies.min()) / T)
N = common["L"]
exact = {
    "Energy Density": (w * energies).sum() / w.sum() / N,
    "Susceptibility": (w * sz**2).sum() / w.sum() / (N * T),
}
for k, v in exact.items():
    print(f"{k:15s} {v:.5f}")
```

```text
Energy Density  -1.06335
Susceptibility  0.15832
```

## 6. プログラム 2 と 3：`loop` と `dirloop_sse` による量子モンテカルロ

2 つのモンテカルロプログラムは、模型ライブラリを別の形で使います。729 × 729 の行列は一切作りません。代わりに、各ボンド項とサイト項の行列要素を問い合わせ、それを使って分配関数をサンプリングします。

- `loop`（**parapack** の上に構築）は、ボンド項をループクラスター更新の重みに変換します。
- `dirloop_sse`（**scheduler** の上に構築）は、確率級数展開のバーテックスを構成し、有向ループでその間を移動します。

モンテカルロ計算に必要なものだけを追加します。温度、スイープ数、乱数のシードです。

```python
mc = dict(common, T=T, THERMALIZATION=5000, SWEEPS=50000, SEED=7)

results = {}
for program, extra in [("loop", {"ALGORITHM": "loop"}), ("dirloop_sse", {})]:
    job = pyalps.writeInputFiles(program, [dict(mc, **extra)])
    pyalps.runApplication(program, job)
    data = pyalps.loadMeasurements(pyalps.getResultFiles(prefix=program),
                                   ["Energy Density", "Susceptibility"])
    results[program] = {d.props["observable"]: d.y[0] for d in data[0]}
print("done")
```

```text
/path/to/site-packages/pyalps/bin/loop loop.in.xml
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

[2026-Dec-20 11:23:57]: starting scheduler on localhost
  master input file  = /home/user/inside02/loop.in.xml
  master output file = /home/user/inside02/loop.out.xml
  termination file   = [disabled]
  total number of thread(s) = 1
  thread(s) per clone       = 1
  number of thread group(s) = 1
  auto evaluation = yes
  time limit = unlimited
[... 44 more lines ...]
* This is a request for scientific credit, separate from the MIT license       *
* terms.                                                                       *
* Full references: --citations                                                 *
********************************************************************************

parsing task files ... 
Created run 1 locally
Starting task 1.
NUMBER_OF_WORMS_PER_SWEEP: 4
Checking if it is finished: not yet, next check in 60 seconds ( 0% done).
Halted Simulation 1
This task took 0 seconds.
Checkpointing Simulation 1
Finished with everything.
done
```

`loop` はメッセージの中で `WARNING: model is classically frustrated` と表示しますが、この鎖はフラストレートしていません。`loop` は各スピン 1 を 2 つのスピン 1/2 で表し、$D > 0$ は同じサイトの 2 つを反強磁性的に結合するので、ボンドと合わせて三角形ができます。そのため `loop` は更新のエルゴード性を保つように `FORCE_SCATTER = 0.1` に設定します。結果には影響しません。

## 7. 比較

```python
print(f"{'':15s} {'fulldiag (exact)':>17s} {'loop':>22s} {'dirloop_sse':>22s}")
for name in ["Energy Density", "Susceptibility"]:
    row = f"{name:15s} {exact[name]:17.5f}"
    for program in ["loop", "dirloop_sse"]:
        r = results[program][name]
        row += f"   {r.mean:8.5f} ± {r.error:.5f}"
    print(row)
print()
for program in ["loop", "dirloop_sse"]:
    dev = [(results[program][n].mean - exact[n]) / results[program][n].error for n in exact]
    print(f"{program:12s} differs from exact by {dev[0]:+.1f} and {dev[1]:+.1f} error bars")
```

```text
                 fulldiag (exact)                   loop            dirloop_sse
Energy Density           -1.06335   -1.06233 ± 0.00476   -1.06159 ± 0.00331
Susceptibility            0.15832    0.15881 ± 0.00221    0.15880 ± 0.00136

loop         differs from exact by +0.2 and +0.2 error bars
dirloop_sse  differs from exact by +0.5 and +0.4 error bars
```

アルゴリズムもフレームワークも異なる 3 つのプログラムが、モンテカルロ誤差の範囲内で同じエネルギーと磁化率を与えます。一致するのは、3 つとも格子ライブラリから同じグラフを、模型ライブラリから同じハミルトニアンを読み込んでいるからです。

自分で確かめるには、`common` の `D` を変えて 4 節から 7 節までを再実行してください。3 つのプログラムすべてが追従し、再コンパイルは一切必要ありません。

## 8. プログラムが模型を受け付けない場合

ライブラリを共有していても、すべてのプログラムがすべての模型を解けるわけではありません。各プログラムは起動時に、模型ライブラリから渡された項を扱えるかどうかを確認し、扱えなければメッセージを出して停止します。例を挙げます。

| プログラム | 受け付けないもの | 理由 |
| :--- | :--- | :--- |
| `dirloop_sse` | 横磁場（$\Gamma S^x_i$） | SSE のバーテックスに非対角のサイト項が実装されていない |
| `loop`（`ALGORITHM = "loop; sse"`） | 縦磁場 $h$ | この表示では扱えない。経路積分版（`"loop"`）を使う |
| `loop`、`dirloop_sse` | 低 $T$ でのフラストレートした結合 | 実行はできるが、負符号問題のため結果が信頼できない |
| `fulldiag` | 大きな系 | スピン 1 では行列が $3^L$ で大きくなる。`sparsediag` か `dmrg` を使う |

最初の例を試してみましょう。組み込みの `"spin"` 模型に横磁場を加え、`dirloop_sse` を実行します。

```python
bad = {"LATTICE": "chain lattice", "L": 6, "MODEL": "spin", "local_S": 0.5,
       "J": 1, "Gamma": 0.3, "T": T, "SWEEPS": 1000, "SEED": 1}
job = pyalps.writeInputFiles("refused", [bad])
run = subprocess.run([pyalps.check_existence("dirloop_sse"), job],
                     capture_output=True, text=True)
print("exit status", run.returncode)
for line in (run.stdout + run.stderr).splitlines():
    if "Offdiagonal" in line:
        print(line.rsplit(": ", 1)[-1])
```

```text
exit status 2
Offdiagonal site terms are not implemented in this SSE code.
```

このメッセージは、模型ライブラリ（第 4 層）がプログラムでサンプリングできない項を報告した後に、`dirloop_sse`（第 2 層）が出したものです。同じパラメータは `fulldiag` や `sparsediag` では問題なく動きます。`loop` も動きますが、負符号問題があります。このパラメータでは平均符号は 0.69、`T = 0.1` では 0.02 で、さらに `Gamma = 1` にするとエネルギーは `nan` になります。

## 9. まとめ

- `LATTICE` と `MODEL` は `lattices.xml` と `models.xml` の中の名前で、第 4 層の格子ライブラリと模型ライブラリが読み込みます。`LATTICE_LIBRARY` と `MODEL_LIBRARY` を使うと、代わりに独自のファイルを指定できます。
- 模型ファイルは、基底の演算子で書かれたハミルトニアンです。`SITEBASIS` → `BASIS` → `HAMILTONIAN`（`SITETERM` と `BONDTERM` を含む）という構成です。
- プログラムは必要なものをライブラリに問い合わせます。行列（`fulldiag`）、ループクラスターの重み（`loop`）、SSE のバーテックス（`dirloop_sse`）です。物理は同じなので、答えも一致します。
- どの模型に対応するかは各プログラムが決め、実行できない場合はそう伝えます。

**次へ：** [Inside ALPS 3：どのフレームワークがプログラムを動かしているのか](../inside03/) では、scheduler と parapack の 2 つのフレームワークを、ファイル、チェックポイントと再開、並列実行の観点から比較します。
