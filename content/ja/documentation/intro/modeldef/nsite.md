---
title: n サイト項
description: "3 つ以上のサイトに作用するハミルトニアンの項：格子の <NSITE> グループ、模型の <NSITETERM>、FCIDUMP への書き出し。"
math: true
toc: true
weight: 7
---

サイト項は 1 つのサイトに、ボンド項は 2 つのサイトに作用します。ハミルトニアンによっては、もっと多くのサイトに同時に作用する項があります。プラケット上のリング交換、相関ホッピングや対ホッピング、3 体相互作用、分子の一般的な 2 体相互作用 $(pq|rs)$ などです。ALPS 3.1.0 からは、このような項を **n サイト項**として書くことができます。必要なものは 2 つです：

- 格子の `<NSITE>`：項が作用する、順序付きのサイトのグループ。
- ハミルトニアンの `<NSITETERM>`：そのような各グループに作用する演算子。

n サイト項は厳密対角化のプログラム `fulldiag` と `sparsediag`、および `dmrg` で使えます。それ以外のプログラムは、n サイト項をもつ模型が n サイトグループをもつ格子上で実行されると、項を無視せずにエラーで停止します。`<NSITE>` と `<NSITETERM>` を含まない入力の動作は従来どおりです。

## 格子の n サイトグループ

`<NSITE>` は、互いに異なるサイトの順序付きグループです。格子にボンドを加えるものではなく、グラフとは別に保持されます。

[単位胞](../../latticehowtos/unitcell)の中では、各 `<SITE>` は単位胞の頂点とセルのオフセットの組で、`<EDGE>` の `<SOURCE>` や `<TARGET>` と同じ書き方です。次のグループは、2 本足ラダーの隣り合う 2 つの横木の間のプラケットです：

```xml
<UNITCELL name="ladder cell" dimension="1" vertices="2">
  <VERTEX id="1"><COORDINATE>0</COORDINATE></VERTEX>
  <VERTEX id="2"><COORDINATE>0.5</COORDINATE></VERTEX>
  <EDGE type="1"><SOURCE vertex="1" offset="0"/><TARGET vertex="2" offset="0"/></EDGE>
  <EDGE type="0"><SOURCE vertex="1" offset="0"/><TARGET vertex="1" offset="1"/></EDGE>
  <EDGE type="0"><SOURCE vertex="2" offset="0"/><TARGET vertex="2" offset="1"/></EDGE>
  <NSITE type="0">
    <SITE vertex="1" offset="0"/>   <!-- 役割 i -->
    <SITE vertex="2" offset="0"/>   <!-- 役割 j -->
    <SITE vertex="2" offset="1"/>   <!-- 役割 k -->
    <SITE vertex="1" offset="1"/>   <!-- 役割 l -->
  </NSITE>
</UNITCELL>
```

開放境界条件では、境界の外に出るグループは除かれます。そのため、$L$ 本の横木をもつラダーのプラケットは $L-1$ 個です。

[グラフ](../../latticehowtos/simplegraph)の中では、グループのサイトは 1 から数えた頂点の番号です：

```xml
<GRAPH name="triangle" vertices="3">
  <EDGE source="1" target="2"/>
  <EDGE source="2" target="3"/>
  <EDGE source="3" target="1"/>
  <NSITE type="0"><SITE id="1"/><SITE id="2"/><SITE id="3"/></NSITE>
</GRAPH>
```

グループのサイト数は 2、3、4 またはそれ以上でもよく、1 つの格子が複数のタイプのグループをもつこともできます。

## ハミルトニアンの n サイト項

`<NSITETERM>` は、1 つのタイプのグループに対する演算子を与えます。`sites` 属性は役割の名前で、各グループのサイトに順番に割り当てられます。次の項は、上向き電子をサイト $i$ から $l$ へ、下向き電子を $j$ から $k$ へ同時に移す、プラケットを横切る相関ホッピングとそのエルミート共役です：

```xml
<NSITETERM type="0" sites="i j k l">
  K*(cdag_up(l)*cdag_down(k)*c_down(j)*c_up(i) + cdag_up(i)*cdag_down(j)*c_down(k)*c_up(l))
</NSITETERM>
```

項の書き方は[ボンド項](../hamiltonian)と同じです：

- 基底のサイト演算子と、模型ライブラリのサイト演算子・ボンド演算子を、任意のパラメータとともに使えます。役割の数はグループのサイト数と等しくなければなりません。
- `type` 属性がなければ、項はすべてのタイプのグループに適用され、サイト項やボンド項と同様に、パラメータ名の `#` はタイプに置き換えられます。対応する項のないタイプのグループは何も寄与しません。
- サイト演算子の、負でない整数を指数とするべきは、書かれた順の積の繰り返しです：`(A+B)^2` は `A*A + A*B + B*A + B*B`、`n(i)^0` は 1 です。それ以外の指数や、`sqrt(n(i))` のように関数の中に置いたサイト演算子はエラーになります。
- `1/n(i)` のようにサイト演算子で割ることはエラーになります。これはサイト項とボンド項でも同じです。数やパラメータで割ることはできます。
- フェルミオンの符号は、項の中の演算子の順序と ALPS のサイトの順序に従います：サイトの番号順のジョルダン・ウィグナー変換で、各サイトでは上向きが下向きより先です。ボンド項と同じ規約です。
- n サイト項は乱れをもてません。`random()`、`gaussian_random()`、`normal_random()`、`integer_random()` は、パラメータを通して入る場合も含めてエラーになります。1 回の抽選がすべてのグループで共有されてしまうためです。
- 項は粒子数を保存しなくても構いません。項が基底状態を `CONSERVED_QUANTUMNUMBERS` で決まるセクターの外に移す場合、行列要素を捨てるのではなく、実行がエラーで停止します。そのような量子数は `CONSERVED_QUANTUMNUMBERS` に含めないでください。

## 例：相関ホッピングのあるハバード・ラダー

この例では、上の項を横木 3 本のラダー上のハバード模型に加えます。格子を `lattices.xml` として保存します：

```xml
<LATTICES>
  <LATTICE name="chain lattice" dimension="1">
    <PARAMETER name="a" default="1"/>
    <BASIS><VECTOR>a</VECTOR></BASIS>
    <RECIPROCALBASIS><VECTOR>2*pi/a</VECTOR></RECIPROCALBASIS>
  </LATTICE>
  <UNITCELL name="ladder cell" dimension="1" vertices="2">
    <VERTEX id="1"><COORDINATE>0</COORDINATE></VERTEX>
    <VERTEX id="2"><COORDINATE>0.5</COORDINATE></VERTEX>
    <EDGE type="1"><SOURCE vertex="1" offset="0"/><TARGET vertex="2" offset="0"/></EDGE>
    <EDGE type="0"><SOURCE vertex="1" offset="0"/><TARGET vertex="1" offset="1"/></EDGE>
    <EDGE type="0"><SOURCE vertex="2" offset="0"/><TARGET vertex="2" offset="1"/></EDGE>
    <NSITE type="0">
      <SITE vertex="1" offset="0"/>
      <SITE vertex="2" offset="0"/>
      <SITE vertex="2" offset="1"/>
      <SITE vertex="1" offset="1"/>
    </NSITE>
  </UNITCELL>
  <LATTICEGRAPH name="plaquette ladder">
    <FINITELATTICE>
      <LATTICE ref="chain lattice"/>
      <EXTENT dimension="1" size="L"/>
      <BOUNDARY type="open"/>
    </FINITELATTICE>
    <UNITCELL ref="ladder cell"/>
  </LATTICEGRAPH>
</LATTICES>
```

模型には `fermion` 基底とその演算子が必要なので、ALPS に付属の模型ライブラリ `models.xml` をコピーし、最後の `</MODELS>` の前に次のハミルトニアンを加えます：

```xml
<HAMILTONIAN name="Hubbard ladder with pair hopping">
  <PARAMETER name="t" default="1"/>
  <PARAMETER name="U" default="0"/>
  <PARAMETER name="K" default="0"/>
  <BASIS ref="fermion"/>
  <SITETERM site="i">U*n_up(i)*n_down(i)</SITETERM>
  <BONDTERM source="i" target="j">-t*fermion_hop(i,j)</BONDTERM>
  <NSITETERM type="0" sites="i j k l">
    K*(cdag_up(l)*cdag_down(k)*c_down(j)*c_up(i) + cdag_up(i)*cdag_down(j)*c_down(k)*c_up(l))
  </NSITETERM>
</HAMILTONIAN>
```

パラメータファイル `parm` は、6 サイトに上向き 3 個・下向き 3 個の電子がいるハーフフィリングのラダーを計算します：

```
LATTICE_LIBRARY = "lattices.xml"
MODEL_LIBRARY = "models.xml"
LATTICE = "plaquette ladder"
L = 3
MODEL = "Hubbard ladder with pair hopping"
t = 1
U = 4
K = 0.5
CONSERVED_QUANTUMNUMBERS = "Nup,Ndown"
Nup_total = 3
Ndown_total = 3
{ }
```

```ShellSession
parameter2xml parm
fulldiag --write-xml parm.in.xml
```

基底エネルギーは $E_0 = -3.5076197343$ で、n サイト項がない場合（`K = 0`）は $-3.6193213240$ です。`sparsediag` も同じ $E_0$ を与え、同じファイルに `SWEEPS = 4` と `MAXSTATES = 200` を加えた `dmrg` は $10^{-10}$ の精度で一致します。`fulldiag` の 400 個の準位はすべて、同じハミルトニアンの密行列によるジョルダン・ウィグナー対角化と $10^{-13}$ の精度で一致します。

## ボソンとカットオフ

ボソンのサイト基底も使えます（符号はありません）。各サイトの占有数はサイト基底自身の範囲 $0 \le N \le N_\text{max}$ を動き、`Nmax` は必ず設定してください。デフォルトの `infinity` では基底を作れず、実行が停止します。

各演算子は打ち切られます。$N = N_\text{max}$ での `bdag` はゼロを与えるので、途中の段階も含めてサイトを $N_\text{max}$ より上に持ち上げる行列要素は捨てられます。たとえば $N = N_\text{max}$ での `b(i)*bdag(i)` は $N_\text{max}+1$ ではなく 0 です。

n サイト項が、このようなカットオフで範囲が決まる量子数を変える場合（たとえば `K*(bdag(i)*bdag(k) + b(k)*b(i))` は全粒子数 $N$ を変えます）、結果はカットオフに依存し、ALPS は一度だけ警告を表示します：

```
Warning: an <NSITETERM> changes the total N, whose local range is cut off at
N <= Nmax = 2. ... check convergence in Nmax.
```

このような項では `N` を `CONSERVED_QUANTUMNUMBERS` に含めず、結果が `Nmax` について収束していることを確かめてください。フェルミオンやハードコアボソンのような固定された範囲や、$-S$ から $S$ までの `Sz` のように別の量子数で決まる範囲はカットオフではなく、警告は出ません。

## DMRG

`dmrg` も同じ入力を受け付けます。項の中の演算子の各積は、サイトごとに 1 つの演算子をもつ 1 つの DMRG の項になります。同じブロックに入る演算子はまとめられ、離れたサイト間のボンド項と同様にブロック演算子として持ち運ばれます。

- `dmrg` は、`CONSERVED_QUANTUMNUMBERS` に含まれているかどうかにかかわらず、いずれかの量子数の総和を変える項を受け付けません。
- DMRG のサイトの順序は ALPS のサイトの順序です。グループはどのサイトにまたがってもよいですが、離れたサイト間の項は同じ精度を得るのにより多くの状態を必要とします。
- 異なる積はそれぞれ独自のブロック演算子をもつ別の項になるので、コストは積の数とともに増えます。分子のハミルトニアンでは、軌道の数 $N$ に対して $O(N^4)$ で増えます。
- `dmrg` には、どの模型でも少なくとも 4 サイトが必要です。

## FCIDUMP への書き出し

FCIDUMP は、厳密対角化、配置間相互作用、DMRG を行う量子化学コード（PySCF、Molpro、Block2、Dice、NECI など）が読み込む積分の形式です。`alps2fcidump` は、`fermion` 基底のようにサイトごとにスピン 1/2 の軌道を 1 つもつ ALPS のフェルミオン模型を、サイト項・ボンド項・n サイト項を含めて FCIDUMP ファイルに書き出します：

```ShellSession
alps2fcidump parm FCIDUMP
```

`parm` は上のような通常のパラメータファイルです。`Nup_total` と `Ndown_total` が `NELEC` と `MS2` を与えます。`alternative fermion` のような基底では `N_total` と `Sz_total` が与えます。これらがなければハーフフィリングが書き出されます。同じ書き出しは `fulldiag` と `sparsediag` のパラメータ `FCIDUMP="file"` としても使え、対角化の前に模型を `file` に書き出します。複数のタスクからなるジョブでは、タスクごとに別のファイルが必要です。

- 積分 $h_{pq}$、$(pq|rs)$、$E_\text{core}$ は ALPS が作るハミルトニアン行列から読み取られるので、ALPS の演算子の定義とフェルミオンの符号に従います。軌道 $p$ は、1 から数えた ALPS の順序でのサイト $p$ です。模型の定数項は $E_\text{core}$ になり、`ORBSYM` はすべて 1 です。
- `TOTAL_MOMENTUM` を指定しても、ファイルは実空間のハミルトニアンのままです。
- 書き出しでは、作る各セクターについて `Nup_total`、`Ndown_total`、`N_total`、`Sz_total` が自動的に設定されるので、結合をこれらに依存させてはいけません。

FCIDUMP が保持できるのは、$(pq|rs)$ が実軌道の 8 重対称性をもつ、スピンに依存しない 2 体ハミルトニアンだけです。このツールは電子数 4 以下のすべてのセクターを積分から作り直して ALPS の行列と比較し、一致しない場合や対称性が成り立たない場合は何も書き出さずに理由を示します。たとえば、スピン模型、ゼーマン磁場、3 体項、そして上の相関ホッピングのように上向きと下向きの電子を異なって扱う項は受け付けられません：

```
alps2fcidump: (1 3|2 4) changes when up and down are swapped; FCIDUMP needs a spin-independent interaction: 0.5 vs 0
```

`K = 0` ではラダーは通常のハバード模型なので、書き出されます：

```
Wrote FCIDUMP: 6 orbitals, NELEC=6, MS2=0, E_core=0
Checked all sectors with up to 4 electrons against ALPS: max |difference| = 0
```

この確認では電子数 4 のセクター（軌道数 $n$ に対して約 $n^4/4$ 状態）を作るので、軌道が約 30 を超えると実行時間の大部分を占めます。`--check 3` でも 3 体項は検出され、`--check 2` は積分を読み取るセクターだけを確認します。

## その他の例

ALPS のリポジトリの [`src/alps/model/docs/n_body_terms`](https://github.com/ALPSim/ALPS/tree/v3.1.0/src/alps/model/docs/n_body_terms) には、n サイト項のベンチマークがあります：CASCI と比較した分子、対ホッピングのあるラダー、ランダムな 2 体・3 体項、3 体の接触相互作用によるボソンの Moore-Read 状態、対形成項、`dmrg`、そして PySCF、block2、QuSpin、XDiag で解いた FCIDUMP ファイルです。構文のリファレンスは [`nsite_terms.md`](https://github.com/ALPSim/ALPS/blob/v3.1.0/src/alps/model/docs/nsite_terms.md) です。
