---
title: Eigensolvers in C++ (IETL)
description: "Tutorials for ALPS"
toc: true
weight: 7
math: true
---

Many problems in physics need a few eigenvalues of a matrix that is too large to store: the ground state of a quantum Hamiltonian, the largest eigenvalue of a transfer matrix, the slowest mode of a stochastic process. Iterative eigensolvers find them from matrix-vector products alone. The Iterative Eigensolver Template Library (IETL), part of ALPS, provides such solvers as C++ templates; `sparsediag` ([ED tutorials](../ed)) uses its Lanczos solver.

These tutorials are for readers who want to solve their own eigenvalue problem in C++. Each one introduces a solver with a short program for a model of physics, and compares the results with exact ones where they are known. All programs run in seconds.

## First steps

- [IETL-01 Power method](ietl01) — how to connect a matrix to IETL; free energy and central charge of the 2D Ising model from its transfer matrix.
- [IETL-02 Lanczos](ietl02) — ground state energy and spin gap of the Heisenberg chain with up to 20 sites.

## Lanczos in practice

- [IETL-03 Ghosts and degenerate levels](ietl03) — why converged levels reappear, how IETL discards the copies, and how band Lanczos finds degenerate states.
- [IETL-04 Eigenvectors](ietl04) — the ground state vector, spin correlations and the structure factor.
- [IETL-05 Complex matrices](ietl05) — an electron in a quantum dot in a magnetic field, on a grid.

## Other solvers

- [IETL-06 Inverse iteration](ietl06) — levels at a given energy; localized states of the Anderson model.
- [IETL-07 Jacobi-Davidson](ietl07) — preconditioning and interior levels; Mott gap and Hubbard bands of the Bose-Hubbard chain.
- [IETL-08 Arnoldi](ietl08) — non-symmetric matrices; relaxation of exclusion processes.

## Which solver?

| Problem | Solver |
| :------ | :----- |
| lowest or highest levels of a Hermitian matrix | `ietl::lanczos` |
| the same, with degeneracies | `ietl::bandlanczos` |
| levels near a given energy, if $(H-\sigma)y=v$ is easy to solve | `ietl::inverse`, `ietl::rayleigh` |
| levels of a Hermitian matrix with a good preconditioner, or in the interior of the spectrum | `ietl::jd` |
| eigenvalues with the largest real part of a non-Hermitian matrix | `ietl::simple_arnoldi` |
| one dominant eigenvalue, simplest code | `ietl::power` |

## Building the programs

The programs are in <a href="https://github.com/ALPSim/ALPS/tree/master/tutorials/ietl" target="_blank" rel="noopener">`tutorials/ietl`</a> of the ALPS source. They need an installed ALPS SDK:

```sh
cd tutorials/ietl
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=/path/to/alps
cmake --build build
export OPENBLAS_NUM_THREADS=1
build/ising_strip
```

With OpenBLAS, set `OPENBLAS_NUM_THREADS=1`: the solvers diagonalize small matrices in every step, and threads can make that much slower. The Python script `plot.py` runs the programs and draws the figures.

{{< callout type="info" >}}
The tutorials need an ALPS version later than 3.1.0. Earlier versions have errors in several of the solvers; the ALPS changelog lists them.
{{< /callout >}}
