---
title: n 格点项
description: "作用于三个或更多格点的哈密顿量项：晶格中的 <NSITE> 格点组、模型中的 <NSITETERM>，以及导出为 FCIDUMP。"
math: true
toc: true
weight: 7
---

格点项作用于一个格点，键项作用于两个格点。有些哈密顿量含有同时作用于更多格点的项：方格上的环交换、关联跃迁或对跃迁、三体相互作用，或分子的一般两体相互作用 $(pq|rs)$。从 ALPS 3.1.0 起，这类项可以写成 **n 格点项**。它由两部分组成：

- 晶格中的 `<NSITE>`：该项作用的一个有序格点组；
- 哈密顿量中的 `<NSITETERM>`：作用于每个这样的格点组的算符。

n 格点项由精确对角化程序 `fulldiag` 和 `sparsediag` 以及 `dmrg` 支持。其他程序在带有 n 格点项的模型运行于含有 n 格点组的晶格上时，会报错停止，而不是忽略这些项。不含 `<NSITE>` 和 `<NSITETERM>` 的输入，行为与以前相同。

## 晶格中的 n 格点组

`<NSITE>` 是由互不相同的格点组成的有序组。它不会给晶格增加键，而是与图分开存储。

在[原胞](../../latticehowtos/unitcell)中，每个 `<SITE>` 是原胞的一个顶点加上一个原胞偏移，写法与 `<EDGE>` 的 `<SOURCE>` 和 `<TARGET>` 相同。下面这个格点组是两腿梯子相邻两根横档之间的方格：

```xml
<UNITCELL name="ladder cell" dimension="1" vertices="2">
  <VERTEX id="1"><COORDINATE>0</COORDINATE></VERTEX>
  <VERTEX id="2"><COORDINATE>0.5</COORDINATE></VERTEX>
  <EDGE type="1"><SOURCE vertex="1" offset="0"/><TARGET vertex="2" offset="0"/></EDGE>
  <EDGE type="0"><SOURCE vertex="1" offset="0"/><TARGET vertex="1" offset="1"/></EDGE>
  <EDGE type="0"><SOURCE vertex="2" offset="0"/><TARGET vertex="2" offset="1"/></EDGE>
  <NSITE type="0">
    <SITE vertex="1" offset="0"/>   <!-- 角色 i -->
    <SITE vertex="2" offset="0"/>   <!-- 角色 j -->
    <SITE vertex="2" offset="1"/>   <!-- 角色 k -->
    <SITE vertex="1" offset="1"/>   <!-- 角色 l -->
  </NSITE>
</UNITCELL>
```

在开放边界条件下，越出边界的格点组会被舍去，因此有 $L$ 根横档的梯子有 $L-1$ 个方格。

在[图](../../latticehowtos/simplegraph)中，格点组的格点用从 1 开始计数的顶点编号表示：

```xml
<GRAPH name="triangle" vertices="3">
  <EDGE source="1" target="2"/>
  <EDGE source="2" target="3"/>
  <EDGE source="3" target="1"/>
  <NSITE type="0"><SITE id="1"/><SITE id="2"/><SITE id="3"/></NSITE>
</GRAPH>
```

格点组可以有 2、3、4 个或更多格点，一个晶格也可以有多种类型的格点组。

## 哈密顿量中的 n 格点项

`<NSITETERM>` 给出某一类型格点组上的算符。其 `sites` 属性给出角色的名称，它们按顺序对应到每个格点组的格点上。下面的项把一个自旋向上的电子从格点 $i$ 移到 $l$，同时把一个自旋向下的电子从 $j$ 移到 $k$，即穿过方格的关联跃迁，再加上其厄米共轭：

```xml
<NSITETERM type="0" sites="i j k l">
  K*(cdag_up(l)*cdag_down(k)*c_down(j)*c_up(i) + cdag_up(i)*cdag_down(j)*c_down(k)*c_up(l))
</NSITETERM>
```

该项的写法与[键项](../hamiltonian)相同：

- 可以使用基的格点算符，以及模型库中的格点算符和键算符，并带任意参数。角色的数目必须等于格点组的大小。
- 若没有 `type` 属性，该项作用于所有类型的格点组，参数名中的 `#` 会被替换为类型，与格点项和键项相同。没有对应项的格点组类型不产生贡献。
- 以非负整数为指数的格点算符的幂，是按书写顺序的重复乘积：`(A+B)^2` 即 `A*A + A*B + B*A + B*B`，`n(i)^0` 为 1。其他指数，以及放在函数中的格点算符（如 `sqrt(n(i))`），都会报错。
- 除以格点算符（如 `1/n(i)`）会报错，在格点项和键项中也是如此。除以数或参数则可以。
- 费米子符号由项中算符的顺序和 ALPS 的格点顺序决定：按格点编号顺序做 Jordan-Wigner 变换，每个格点上自旋向上在自旋向下之前。这与键项的约定相同。
- n 格点项不能带无序：`random()`、`gaussian_random()`、`normal_random()` 和 `integer_random()` 都会报错，即使是通过参数引入的，因为一次抽样会被所有格点组共用。
- 项不必守恒粒子数。若某项把一个基矢移出 `CONSERVED_QUANTUMNUMBERS` 所定的扇区，运行会报错停止，而不是丢弃该矩阵元。对这类量子数，请不要把它们放进 `CONSERVED_QUANTUMNUMBERS`。

## 例子：带关联跃迁的 Hubbard 梯子

这个例子把上面的项加到三根横档的梯子上的 Hubbard 模型中。把晶格保存为 `lattices.xml`：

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

模型需要 `fermion` 基及其算符，因此请复制 ALPS 自带的模型库 `models.xml`，并在其末尾的 `</MODELS>` 之前加入下面的哈密顿量：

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

参数文件 `parm` 计算半满的梯子，即六个格点上有三个自旋向上和三个自旋向下的电子：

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

基态能量为 $E_0 = -3.5076197343$；没有 n 格点项（`K = 0`）时为 $-3.6193213240$。`sparsediag` 给出相同的 $E_0$；在同样的文件中加上 `SWEEPS = 4` 和 `MAXSTATES = 200` 后，`dmrg` 的结果在 $10^{-10}$ 内一致。`fulldiag` 的全部 400 个能级与同一哈密顿量的稠密 Jordan-Wigner 对角化在 $10^{-13}$ 内一致。

## 玻色子与截断

玻色子的格点基同样可用，且没有符号问题。每个格点的占据数取格点基自身的范围 $0 \le N \le N_\text{max}$，并且必须设定 `Nmax`：若取默认值 `infinity`，基无法构造，运行会停止。

每个算符都会被截断：$N = N_\text{max}$ 上的 `bdag` 给出零，因此任何会使某格点超过 $N_\text{max}$ 的矩阵元（即使只是在中间步骤）都会被丢弃。例如，$N = N_\text{max}$ 上的 `b(i)*bdag(i)` 给出 0，而不是 $N_\text{max}+1$。

如果某个 n 格点项改变了一个范围由这种截断决定的量子数（例如 `K*(bdag(i)*bdag(k) + b(k)*b(i))` 改变总粒子数 $N$），结果就依赖于截断，ALPS 会打印一次警告：

```
Warning: an <NSITETERM> changes the total N, whose local range is cut off at
N <= Nmax = 2. ... check convergence in Nmax.
```

对于这类项，请不要把 `N` 放进 `CONSERVED_QUANTUMNUMBERS`，并检查结果随 `Nmax` 的收敛。固定的范围（如费米子和硬核玻色子），以及由另一个量子数决定的范围（如从 $-S$ 到 $S$ 的 `Sz`），都不是截断，不会产生警告。

## DMRG

`dmrg` 接受相同的输入。项中的每个算符乘积成为一个 DMRG 项，每个格点上一个算符；落在同一块中的算符会被合并，并像远距离格点之间的键项那样作为块算符携带。

- 只要某项改变了任一量子数的总和，无论该量子数是否在 `CONSERVED_QUANTUMNUMBERS` 中，`dmrg` 都会拒绝该项。
- DMRG 的格点顺序就是 ALPS 的格点顺序。格点组可以跨越任意格点，但远距离格点之间的项需要保留更多的态才能达到同样的精度。
- 每个不同的乘积都是一个单独的项，各有自己的块算符，因此计算量随乘积的数目增长。对于分子的哈密顿量，它随轨道数 $N$ 以 $O(N^4)$ 增长。
- 对任何模型，`dmrg` 都至少需要 4 个格点。

## 导出为 FCIDUMP

FCIDUMP 是做精确对角化、组态相互作用和 DMRG 的量子化学程序（如 PySCF、Molpro、Block2、Dice、NECI）读取的积分格式。`alps2fcidump` 把一个每个格点有一个自旋 1/2 轨道的 ALPS 费米子模型（如 `fermion` 基）连同其格点项、键项和 n 格点项写成 FCIDUMP 文件：

```ShellSession
alps2fcidump parm FCIDUMP
```

`parm` 是如上所示的普通参数文件。`Nup_total` 和 `Ndown_total` 给出 `NELEC` 和 `MS2`；对于 `alternative fermion` 这样的基，则由 `N_total` 和 `Sz_total` 给出。若都没有给出，则写出半满。同样的导出也可以作为 `fulldiag` 和 `sparsediag` 的参数 `FCIDUMP="file"` 使用，它会在对角化之前把模型写入 `file`。在含有多个任务的作业中，每个任务需要各自的文件。

- 积分 $h_{pq}$、$(pq|rs)$ 和 $E_\text{core}$ 是从 ALPS 构造的哈密顿矩阵中读出的，因此遵循 ALPS 的算符定义和费米子符号。轨道 $p$ 就是按 ALPS 顺序、从 1 开始计数的格点 $p$。模型的常数项成为 $E_\text{core}$，`ORBSYM` 全为 1。
- 即使给出 `TOTAL_MOMENTUM`，文件仍是实空间的哈密顿量。
- 导出时会为它构造的每个扇区自动设定 `Nup_total`、`Ndown_total`、`N_total` 和 `Sz_total`，因此耦合不能依赖这些参数。

FCIDUMP 只能容纳与自旋无关、且 $(pq|rs)$ 具有实轨道八重对称性的两体哈密顿量。该工具会用积分重建所有电子数不超过四的扇区，并与 ALPS 的矩阵比较；若不一致或某个对称性不成立，它不写出任何内容并说明原因。例如，自旋模型、塞曼场、三体项，以及像上面的关联跃迁那样对自旋向上和向下的电子区别对待的项，都会被拒绝：

```
alps2fcidump: (1 3|2 4) changes when up and down are swapped; FCIDUMP needs a spin-independent interaction: 0.5 vs 0
```

当 `K = 0` 时，梯子就是普通的 Hubbard 模型，可以导出：

```
Wrote FCIDUMP: 6 orbitals, NELEC=6, MS2=0, E_core=0
Checked all sectors with up to 4 electrons against ALPS: max |difference| = 0
```

检查需要构造四电子扇区，对 $n$ 个轨道约有 $n^4/4$ 个态，在轨道数超过约 30 时占据大部分运行时间。`--check 3` 仍能发现三体项；`--check 2` 只检查读取积分所用的扇区。

## 更多例子

ALPS 仓库的 [`src/alps/model/docs/n_body_terms`](https://github.com/ALPSim/ALPS/tree/v3.1.0/src/alps/model/docs/n_body_terms) 中有 n 格点项的基准测试：与 CASCI 比较的分子、带对跃迁的梯子、随机的两体和三体项、由三体接触相互作用得到的玻色子 Moore-Read 态、配对项、`dmrg`，以及用 PySCF、block2、QuSpin 和 XDiag 求解的 FCIDUMP 文件。语法参考见 [`nsite_terms.md`](https://github.com/ALPSim/ALPS/blob/v3.1.0/src/alps/model/docs/nsite_terms.md)。
