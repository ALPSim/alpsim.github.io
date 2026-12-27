---
title: IETL-03 Ghosts and degenerate levels
math: true
toc: true
---

## Two ways to count levels wrongly

Lanczos gives reliable energies, but the *number* of levels needs care, in two opposite ways:

- **Ghosts.** In exact arithmetic the Lanczos vectors are orthogonal. With rounding errors they lose their orthogonality when a level converges, and the solver finds that level again. Copies of it appear in the spectrum of $T$.
- **Degenerate levels.** In exact arithmetic one start vector contains only one combination of the states of a degenerate level. Lanczos finds the level once, however large its degeneracy.

Both matter in physics: a degeneracy signals a symmetry, and a ghost looks exactly like a degeneracy. The program <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/ghosts.cpp" data-filename="ghosts.cpp" target="_blank" rel="noopener">`ghosts.cpp`</a> shows both for the Heisenberg chain of [IETL-02](../ietl02) with $L=12$.

## Ghosts

`ietl::fixed_lanczos_iteration` runs a fixed number of steps, whatever has converged. `eigenvalues(false)` and `multiplicities(false)` return the distinct eigenvalues of $T$ with all ghosts, and how often each occurs:

```cpp
// Run a fixed number of steps and count the copies of the lowest levels in T.
std::printf("\n# steps   E0             copies   E1             copies   all levels  without ghosts\n");
for (unsigned steps : {20, 40, 80, 160, 320, 640}) {
    ietl::lanczos<HeisenbergChain, Space> solver(h, space);
    ietl::fixed_lanczos_iteration<double> iter(steps);
    solver.calculate_eigenvalues(iter, gen);
    const auto& levels = solver.eigenvalues(false); // false: keep the ghosts
    const auto& copies = solver.multiplicities(false);
    std::printf("%7u  %.9f  %6d   %.9f  %6d   %10zu  %14zu\n", steps, levels[0], copies[0],
                levels[1], copies[1], levels.size(), solver.eigenvalues(true).size());
}
```

```
# steps   E0             copies   E1             copies   all levels  without ghosts
     20  -5.387335793       1   -4.995071470       1           20              20
     40  -5.387390917       1   -5.031543404       1           40              40
     80  -5.387390917       2   -5.031543404       1           79              78
    160  -5.387390917       4   -5.031543404       3          149             143
    320  -5.387390917       7   -5.387379604       0          264             247
    640  -5.387390917      15   -5.256014383       0          438             390
```

The ground state converges in 40 steps. After 80 steps there are two copies, after 640 steps fifteen: a new one arrives about every 40 steps, the time that it takes to converge from scratch. None of this harms the energies. The exact numbers of copies depend on rounding errors and can differ on your computer.

Sometimes the table catches a ghost being born, as in the row for 320 steps here. The second level, $-5.387379604$, is not an eigenvalue of $H$: it is an eighth copy of the ground state on its way down. Its value depends on rounding errors as well, and on your computer it can appear in another row or not at all. IETL recognizes it with the test of Cullum and Willoughby: delete the first row and column of $T$ and diagonalize again. An eigenvalue of $T$ that occurs once and does not change does not depend on the start vector, so it is spurious. IETL marks it with multiplicity 0 and leaves it out of `eigenvalues()`, which discards the ghosts by default.

So use `eigenvalues()`, and do not read `multiplicities()` as degeneracies: they count copies.

## Degenerate levels

The band Lanczos algorithm starts from $p$ vectors at once and finds up to $p$ states of each level. Its iteration object has more parameters:

```cpp
// Copies of the lowest n distinct levels in the T matrix of band Lanczos
std::vector<int> band_lanczos(HeisenbergChain const& h, unsigned n, unsigned& steps)
{
    Space space(h.dimension());
    ietl::bandlanczos<HeisenbergChain, Space> solver(h, space, 3); // three start vectors
    ietl::bandlanczos_iteration_nlowest<double> iter(
        1000,  // largest number of steps
        1e-8,  // deflation: drop a start vector below this norm
        1e-10, // convergence
        1e-10, // two levels closer than this are copies
        true,  // discard ghosts
        n);    // number of distinct levels
    solver.calculate_eigenvalues(iter, Random());
    steps = iter.iterations();
    return solver.multiplicities();
}
```

We ask for five levels, then for ten. The columns are the Lanczos energies, and the copies that band Lanczos finds in the two runs:

```
# copies in band Lanczos with three start vectors, after 169 and 255 steps
 0  -5.387390917  1  2
 1  -5.031543404  1  2
 2  -4.777389334  1  2
 3  -4.569374411  2  4
 4  -4.297688547  2  2
 5  -4.070529326  -  1
 6  -4.000600430  -  2
 7  -3.944334244  -  2
 8  -3.874179328  -  2
 9  -3.791446752  -  2
```

Levels 3 and 4 are doubly degenerate. They are states with momenta $+k$ and $-k$, which have the same energy because the chain looks the same from both ends. Lanczos alone gives no hint of this.

But look at the second, longer run. It finds the ground state twice, although it is unique, and level 3 four times (the numbers of steps and extra copies can differ on your computer). These are ghosts again: band Lanczos discards unconverged ghosts, but it cannot tell a copy of a converged level from another state. Two rules help:

1. Ask for no more levels than you need. The extra copies come when the run goes on after a level has converged.
2. Repeat the run with another number of levels or start vectors, and trust the smallest count: ghosts only add copies. Use at least as many start vectors as the degeneracy you expect, since a run with fewer can miss states.

The surest way is to use the symmetry: in a sector of fixed momentum these two states do not occur together. `sparsediag` can do this, see [ED-03](../../ed/ed03).

## Exercises

1. Run band Lanczos with $p=1$, 2 and 4 start vectors. Which degeneracies does $p=1$ find?
2. The level $-5.031543404$ is the $S^z=0$ state of a triplet. Why does it appear only once here? In which sectors are the other two states?
3. At $J_2=1/2$ the chain with next-nearest-neighbor coupling has two exact ground states. Find both.
