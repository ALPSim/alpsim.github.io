---
title: IETL-02 Lanczos
math: true
toc: true
---

## The Heisenberg chain

The power method forgets everything but its last vector. The Lanczos algorithm uses the whole sequence $v, Hv, H^2v,\dots$: it projects $H$ on the space that these vectors span (the Krylov space), where $H$ becomes a tridiagonal matrix $T$, and diagonalizes $T$. The lowest and highest eigenvalues of $T$ often converge to those of $H$ within a hundred steps, even for matrices with millions of rows. Only a few vectors have to be stored.

We compute the ground state energy and the spin gap of the spin-1/2 Heisenberg chain with periodic boundaries,

$$
H=\sum_{i=1}^{L}\mathbf S_i\cdot\mathbf S_{i+1}
=\sum_{i=1}^{L}\left[S^z_iS^z_{i+1}+\tfrac12\left(S^+_iS^-_{i+1}+S^-_iS^+_{i+1}\right)\right].
$$

[ED-02](../../ed/ed02) does the same with `sparsediag`. Here we write the program ourselves.

## The program

The Hamiltonian is in <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/heisenberg.hpp" data-filename="heisenberg.hpp" target="_blank" rel="noopener">`heisenberg.hpp`</a>, the main program in <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/heisenberg_levels.cpp" data-filename="heisenberg_levels.cpp" target="_blank" rel="noopener">`heisenberg_levels.cpp`</a>. The total $S^z$ is conserved, so we work in a sector with a fixed number of up spins. A state is an integer whose bits are the spins; `states` lists those of the sector, and `index` finds the position of a state in the list. The product applies every bond to every state:

```cpp
void multiply(Vector const& x, Vector& y) const
{
    y.resize(x.size());
    for (unsigned k = 0; k < states.size(); ++k) {
        const unsigned s = states[k];
        double sum = 0;
        for (int i = 0; i < L; ++i) {
            const unsigned bond = 1u << i | 1u << ((i + 1) % L);
            const unsigned spins = s & bond;
            if (spins == 0 || spins == bond)
                sum += x[k] / 4;                              // parallel
            else
                sum += x[index[s ^ bond]] / 2 - x[k] / 4;     // antiparallel: flip both
        }
        y[k] = sum;
    }
}
```

As in [IETL-01](../ietl01), a function `ietl::mult` calls `multiply`. The solver is a class. It is constructed from the matrix and the vector space, and `calculate_eigenvalues` takes an iteration object and a generator:

```cpp
Result lowest_level(int L, int n_up)
{
    HeisenbergChain h(L, n_up);
    Space space(h.dimension());
    ietl::lanczos<HeisenbergChain, Space> solver(h, space);
    ietl::lanczos_iteration_nlowest<double> iter(1000, 1); // steps, levels
    solver.calculate_eigenvalues(iter, Random());
    if (iter.error_code() != 0)
        throw std::runtime_error("the Lanczos algorithm did not converge");
    return {solver.eigenvalues()[0], solver.errors()[0], h.dimension(), iter.iterations()};
}
```

`ietl::lanczos_iteration_nlowest<double> iter(1000, 1)` stops when the lowest level has converged, to nearly machine precision by default, or after 1000 steps. `eigenvalues()` and `errors()` return **all** eigenvalues of $T$ in ascending order with their error estimates; only those that you asked for have converged.

{{< callout type="warning" >}}
The generator is passed by value, and IETL copies it to create the same start vector again. Use one that gives the same numbers after it is copied, such as `Random` above or the engines of `<random>`, not a function that refers to a global random number generator.
{{< /callout >}}

The ground state for even $L$ is a singlet, in the sector with $L/2$ up spins. The first excited state is a triplet, whose $S^z=1$ member is the lowest state of the sector with $L/2+1$ up spins. The gap is the difference of the two energies.

## Results

```
#  L  dimension  steps  E0              error    E0/L       c        gap        L*gap
   4          6      4  -2.000000000  1e-15  -0.500000  1.1060  1.000000  4.0000
   6         20     13  -2.802775638  1e-16  -0.467129  1.0497  0.684742  4.1084
   8         70     32  -3.651093409  1e-14  -0.456387  1.0302  0.522674  4.1814
  10        252     41  -4.515446354  3e-14  -0.451545  1.0210  0.423239  4.2324
  12        924     51  -5.387390917  8e-14  -0.448949  1.0158  0.355848  4.2702
  14       3432     57  -6.263549534  1e-13  -0.447396  1.0126  0.307106  4.2995
  16      12870     66  -7.142296361  2e-13  -0.446394  1.0105  0.270190  4.3230
  18      48620     75  -8.022749087  1e-13  -0.445708  1.0089  0.241249  4.3425
  20     184756     87  -8.904386530  2e-13  -0.445219  1.0078  0.217946  4.3589
# exact for an infinite chain: E0/L = -0.443147, c = 1, gap = 0
```

From $L=8$ to $L=20$ the number of steps grows from 32 to 87, while the dimension grows by a factor of 2600. The numbers of steps can differ slightly on your computer.

- The energy per site approaches the Bethe ansatz result of Hulthén (1938), $\frac14-\ln2$.
- The chain is critical, with central charge $c=1$ and spin velocity $v=\pi/2$, so $E_0/L=e_\infty-\pi cv/6L^2$ for long chains, as for the Ising strip of IETL-01. The column `c` shows this estimate: $1.008$ for $L=20$.
- The gap closes as $1/L$: the infinite chain is gapless. $L\Delta$ should approach $\pi^2/2\approx4.93$, but it gets there very slowly, with corrections $\propto1/\ln L$ that are typical of this chain.

## Exercises

1. Compute the ten lowest levels of the $S^z=0$ sector for $L=12$. Which of them also appear in the sector $S^z=1$, and what does that say about their total spin?
2. Add a next-nearest-neighbor coupling $J_2$. At $J_2=1/2$ (Majumdar-Ghosh) the ground state energy is exactly $-3L/8$. Check it. How many ground states are there? [IETL-03](../ietl03) helps with this question.
3. Measure the run time as a function of $L$. How much of it is spent in `multiply`?
