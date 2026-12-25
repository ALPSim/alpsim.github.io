---
title: n-Site Terms
description: "Hamiltonian terms acting on three or more sites: <NSITE> groups in the lattice, <NSITETERM> in the model, and export to FCIDUMP."
math: true
toc: true
weight: 7
---

Site terms act on one site and bond terms on two. Some Hamiltonians have terms that act on more sites at once: ring exchange on a plaquette, correlated or pair hopping, three-body interactions, or the general two-body interaction $(pq|rs)$ of a molecule. Since ALPS 3.1.0 such terms can be written as **n-site terms**. They take two pieces:

- an `<NSITE>` in the lattice, an ordered group of sites the term acts on, and
- an `<NSITETERM>` in the Hamiltonian, the operator acting on each such group.

n-site terms are supported by the exact diagonalization programs `fulldiag` and `sparsediag`, and by `dmrg`. The other programs stop with an error when a model with n-site terms runs on a lattice that has n-site groups, rather than leaving the terms out. Inputs without `<NSITE>` and `<NSITETERM>` behave as before.

## n-site groups in the lattice

An `<NSITE>` is an ordered group of distinct sites. It does not add bonds to the lattice: it is stored next to the graph.

In a [unit cell](../../latticehowtos/unitcell), each `<SITE>` is a vertex of the cell plus a cell offset, in the same way as the `<SOURCE>` and `<TARGET>` of an `<EDGE>`. This group is the plaquette between two neighboring rungs of a two-leg ladder:

```xml
<UNITCELL name="ladder cell" dimension="1" vertices="2">
  <VERTEX id="1"><COORDINATE>0</COORDINATE></VERTEX>
  <VERTEX id="2"><COORDINATE>0.5</COORDINATE></VERTEX>
  <EDGE type="1"><SOURCE vertex="1" offset="0"/><TARGET vertex="2" offset="0"/></EDGE>
  <EDGE type="0"><SOURCE vertex="1" offset="0"/><TARGET vertex="1" offset="1"/></EDGE>
  <EDGE type="0"><SOURCE vertex="2" offset="0"/><TARGET vertex="2" offset="1"/></EDGE>
  <NSITE type="0">
    <SITE vertex="1" offset="0"/>   <!-- role i -->
    <SITE vertex="2" offset="0"/>   <!-- role j -->
    <SITE vertex="2" offset="1"/>   <!-- role k -->
    <SITE vertex="1" offset="1"/>   <!-- role l -->
  </NSITE>
</UNITCELL>
```

With open boundary conditions, groups that would reach past the boundary are dropped, so a ladder of $L$ rungs has $L-1$ plaquettes.

In a [graph](../../latticehowtos/simplegraph), the sites of a group are vertex ids, counted from 1:

```xml
<GRAPH name="triangle" vertices="3">
  <EDGE source="1" target="2"/>
  <EDGE source="2" target="3"/>
  <EDGE source="3" target="1"/>
  <NSITE type="0"><SITE id="1"/><SITE id="2"/><SITE id="3"/></NSITE>
</GRAPH>
```

Groups can have 2, 3, 4 or more sites, and a lattice can have groups of several types.

## n-site terms in the Hamiltonian

An `<NSITETERM>` gives the operator for the groups of one type. Its `sites` attribute names the roles, which are bound to the sites of each group in order. This term moves an up electron from site $i$ to $l$ and a down electron from $j$ to $k$, a correlated hopping across the plaquette, plus its Hermitian conjugate:

```xml
<NSITETERM type="0" sites="i j k l">
  K*(cdag_up(l)*cdag_down(k)*c_down(j)*c_up(i) + cdag_up(i)*cdag_down(j)*c_down(k)*c_up(l))
</NSITETERM>
```

The term is written like a [bond term](../hamiltonian):

- It can use the site operators of the basis and the site and bond operators of the model library, with any parameters. The number of roles must equal the size of the group.
- Without a `type` attribute, the term applies to groups of every type, and `#` in parameter names is replaced by the type, as for site and bond terms. Groups of a type with no term contribute nothing.
- A power of site operators with a nonnegative integer exponent is the repeated product in the written order: `(A+B)^2` is `A*A + A*B + B*A + B*B`, and `n(i)^0` is 1. Other exponents, and site operators inside functions such as `sqrt(n(i))`, are refused with an error.
- Dividing by a site operator, as in `1/n(i)`, is refused with an error; this also holds for site and bond terms. Dividing by numbers and parameters works.
- Fermion signs follow the operator order in the term and the ALPS site order: Jordan-Wigner over the sites in index order, with up before down on each site. This is the same convention as for bond terms.
- n-site terms cannot carry disorder: `random()`, `gaussian_random()`, `normal_random()` and `integer_random()` are refused, also when they enter through a parameter, because one draw would be shared by every group.
- Terms need not conserve particle number. If a term takes a basis state out of the sector set by `CONSERVED_QUANTUMNUMBERS`, the run stops with an error rather than dropping the matrix element. Leave such quantum numbers out of `CONSERVED_QUANTUMNUMBERS`.

## Example: a Hubbard ladder with correlated hopping

This example adds the term above to the Hubbard model on a ladder of three rungs. Save the lattice as `lattices.xml`:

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

The model needs the `fermion` basis and its operators, so copy the model library `models.xml` that comes with ALPS and add this Hamiltonian before its closing `</MODELS>`:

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

The parameter file `parm` runs the half-filled ladder, three up and three down electrons on six sites:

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

The ground-state energy is $E_0 = -3.5076197343$, and $-3.6193213240$ without the n-site term (`K = 0`). `sparsediag` gives the same $E_0$, and `dmrg` with the same files plus `SWEEPS = 4` and `MAXSTATES = 200` agrees to $10^{-10}$. All 400 levels of `fulldiag` agree to $10^{-13}$ with a dense Jordan-Wigner diagonalization of the same Hamiltonian.

## Bosons and cutoffs

Boson site bases work as well, without signs. The local occupation runs over the site basis's own range $0 \le N \le N_\text{max}$, and `Nmax` must be set: with its default of `infinity` the basis cannot be built and the run stops.

Each operator is truncated: `bdag` on $N = N_\text{max}$ gives zero, so a matrix element that would take a site above $N_\text{max}$, even in an intermediate step, is dropped. For example, `b(i)*bdag(i)` on $N = N_\text{max}$ gives 0, not $N_\text{max}+1$.

If an n-site term changes a quantum number whose range is set by such a cutoff, for example `K*(bdag(i)*bdag(k) + b(k)*b(i))` changes the total $N$, the results depend on the cutoff, and ALPS prints a warning once:

```
Warning: an <NSITETERM> changes the total N, whose local range is cut off at
N <= Nmax = 2. ... check convergence in Nmax.
```

Leave `N` out of `CONSERVED_QUANTUMNUMBERS` for such terms, and check that the results converge in `Nmax`. Fixed ranges, as for fermions and hard-core bosons, and ranges set by another quantum number, such as `Sz` from $-S$ to $S$, are not cutoffs and give no warning.

## DMRG

`dmrg` takes the same input. Each product of operators in the term becomes one DMRG term with one operator per site; operators that fall into the same block are combined and carried along as block operators, as for bond terms between distant sites.

- `dmrg` refuses a term that changes the total of any quantum number, whether or not it is in `CONSERVED_QUANTUMNUMBERS`.
- The DMRG site order is the ALPS site order. Groups may span any sites, but terms between distant sites need more states for the same accuracy.
- Every distinct product is a separate term with its own block operators, so the cost grows with the number of products. For a molecular Hamiltonian it grows as $O(N^4)$ in the number of orbitals.
- `dmrg` needs at least 4 sites, for any model.

## Export to FCIDUMP

FCIDUMP is the integral format read by quantum chemistry codes for exact diagonalization, configuration interaction and DMRG, such as PySCF, Molpro, Block2, Dice and NECI. `alps2fcidump` writes an ALPS fermion model with one spin-1/2 orbital per site, such as the `fermion` basis, with its site, bond and n-site terms, as an FCIDUMP file:

```ShellSession
alps2fcidump parm FCIDUMP
```

`parm` is an ordinary parameter file as above. `Nup_total` and `Ndown_total` give `NELEC` and `MS2`; with a basis such as `alternative fermion`, `N_total` and `Sz_total` do. Without them, half filling is written. The same export is available as the `fulldiag` and `sparsediag` parameter `FCIDUMP="file"`, which writes the model to `file` before diagonalizing it. In a job with several tasks, each task needs its own file.

- The integrals $h_{pq}$, $(pq|rs)$ and $E_\text{core}$ are read off the Hamiltonian matrix ALPS builds, so they follow the ALPS operator definitions and fermion signs. Orbital $p$ is site $p$ in the ALPS order, counted from 1. A constant term of the model becomes $E_\text{core}$, and `ORBSYM` is all 1.
- With `TOTAL_MOMENTUM` the file is still the real-space Hamiltonian.
- The export sets `Nup_total`, `Ndown_total`, `N_total` and `Sz_total` itself for each sector it builds, so couplings must not depend on them.

FCIDUMP holds only a spin-independent two-body Hamiltonian whose $(pq|rs)$ has the eightfold symmetry of real orbitals. The tool rebuilds every sector with up to four electrons from the integrals and compares it with the ALPS matrix. If they differ, or a symmetry fails, it writes nothing and says why. This refuses, for example, spin models, a Zeeman field, three-body terms, and terms that treat up and down electrons differently, such as the correlated hopping above:

```
alps2fcidump: (1 3|2 4) changes when up and down are swapped; FCIDUMP needs a spin-independent interaction: 0.5 vs 0
```

With `K = 0` the ladder is an ordinary Hubbard model and is exported:

```
Wrote FCIDUMP: 6 orbitals, NELEC=6, MS2=0, E_core=0
Checked all sectors with up to 4 electrons against ALPS: max |difference| = 0
```

The check builds the four-electron sectors, about $n^4/4$ states for $n$ orbitals, which dominates the run time beyond about 30 orbitals. `--check 3` still catches three-body terms; `--check 2` checks only the sectors the integrals are read from.

## More examples

The ALPS repository has benchmarks of n-site terms in [`src/alps/model/docs/n_body_terms`](https://github.com/ALPSim/ALPS/tree/v3.1.0/src/alps/model/docs/n_body_terms): molecules against CASCI, ladders with pair hopping, random two- and three-body terms, the bosonic Moore-Read state from a three-body contact interaction, pairing terms, `dmrg`, and FCIDUMP files solved by PySCF, block2, QuSpin and XDiag. The syntax reference is [`nsite_terms.md`](https://github.com/ALPSim/ALPS/blob/v3.1.0/src/alps/model/docs/nsite_terms.md).
