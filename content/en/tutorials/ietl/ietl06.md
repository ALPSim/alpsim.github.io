---
title: IETL-06 Inverse iteration
math: true
toc: true
---

## Localized states of the Anderson model

Lanczos finds the edges of a spectrum. Some questions are about the middle. An electron in a disordered chain,

$$
H=\sum_i\varepsilon_i|i\rangle\langle i|-\sum_i\left(|i\rangle\langle i+1|+|i+1\rangle\langle i|\right),\qquad
\varepsilon_i\in[-W/2,W/2],
$$

has only localized states ([Anderson 1958](https://doi.org/10.1103/PhysRev.109.1492)). How large are they at a given energy $E$?

**Inverse iteration** answers this. The eigenvalue $E_n$ of $H$ closest to $\sigma$ gives the eigenvalue $1/(E_n-\sigma)$ of $(H-\sigma)^{-1}$ with the largest magnitude, which the power method finds. Each step solves the linear system $(H-\sigma)y=v$. **Rayleigh quotient iteration** goes further and replaces $\sigma$ after each step by the best current estimate $\langle v|H|v\rangle$. Close to the solution, the number of correct digits triples in every step.

## The program

In <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/anderson.cpp" data-filename="anderson.cpp" target="_blank" rel="noopener">`anderson.cpp`</a>, `ietl::inverse` and `ietl::rayleigh` get the linear solver from us, as a function object `solver(matrix, sigma, v, y)`. That is their strength: use the best solver for your matrix. The chain is tridiagonal, so Gaussian elimination takes only $O(L)$ operations (`TridiagonalSolver` in the program).

For matrices without such a structure, IETL has iterative linear solvers: `ietl_cg` for positive definite matrices, `ietl_gmres` and `ietl_bicgstabl` for others. $H-\sigma$ is positive definite if $\sigma$ lies below the spectrum, so conjugate gradients give the ground state:

```cpp
// The same with conjugate gradients, for sigma below the spectrum
struct CgSolver {
    void operator()(AndersonChain const& h, double sigma, Vector const& v, Vector& y) const
    {
        const Shifted m{h, sigma};
        y = ietl::ietl_cg(10000)(m, v, v, 1e-12);
        Vector r;
        ietl::mult(m, y, r);
        if ((r - v).norm() > 1e-10)
            throw std::runtime_error("the conjugate gradient solver did not converge");
    }
};
```

`ietl_cg` does not report failure, so we check its solution. An exception that the solver throws ends the iteration and reaches our program.

## Results

```
# L = 1000, W = 2
# method               target    energy          residual  steps
inverse, elimination   1.0000  +0.9978077035  1e-13     50
inverse, CG           -3.1000  -2.6496727799  4e-11    258
Rayleigh quotient        none  -1.4762387124  2e-16      4
```

- The first line is the state closest to $E=1$, in the middle of the spectrum.
- The second is the ground state of the chain. Its 258 steps show the weakness of inverse iteration: in each step the error shrinks by $|E_0-\sigma|/|E_1-\sigma|$, and this ratio is close to 1 because $\sigma=-3.1$ is far from both levels.
- Rayleigh iteration converges in four steps, but to *some* state. It has no target.

The two methods complement each other. A few steps of inverse iteration move the vector into the neighborhood of $E$, then Rayleigh iteration converges fast. To hand over the vector, we use a generator that returns its elements:

```cpp
// A generator that returns the elements of a vector: starts a solver from it
struct StartFrom {
    Vector const& v;
    int i;
    double operator()() { return v[i++]; }
};

// An eigenstate close to the energy E: a few steps of inverse iteration to get into
// its neighborhood, then Rayleigh quotient iteration to converge fast.
Vector state_near(AndersonChain const& h, double E, ietl::vectorspace<Vector> const& space)
{
    Random gen(0); // the chains use the seeds 1, 2, ...
    ietl::basic_iteration<double> few(5);
    const Vector v = ietl::inverse(h, gen, TridiagonalSolver(), few, E, space).second;

    StartFrom start{v, 0};
    TridiagonalSolver solver;
    ietl::basic_iteration<double> iter(100, 0., 1e-20);
    const Vector psi = ietl::rayleigh(h, start, solver, iter, space).second;
    if (iter.error_code() != 0)
        throw std::runtime_error("Rayleigh iteration did not converge");
    return psi;
}
```

We do not insist on the state *closest* to $E$. This makes the method robust: some chains have two levels at almost the same distance on either side of $E$, and inverse iteration alone would hardly converge.

With this, we take 500 chains for each $W$ and measure how many sites a state near $E=1$ occupies, the participation number $P=1/\sum_i\psi_i^4$:

```
# E = 1, L = 4000, average over 500 chains
#  W      P    error     xi   P/xi
 0.5   303.1    5.6   288.0  1.05
 0.7   166.9    3.0   146.9  1.14
 1.0    80.3    1.5    72.0  1.12
 1.4    41.8    0.8    36.7  1.14
 2.0    21.9    0.4    18.0  1.22
```

For weak disorder, perturbation theory gives the localization length $\xi=24(4-E^2)/W^2$, over which the state decays as $e^{-|i-i_0|/\xi}$. $P$ follows it: while $P$ shrinks by a factor of 14, $P/\xi$ stays between $1.05$ and $1.22$. Even weak disorder localizes all states, with a size that diverges as $W^{-2}$.

## Exercises

1. Print $|\psi_i|$ for one state with $W=1$ on a logarithmic scale. Is the decay exponential? How large are the fluctuations?
2. Measure $P$ at $E=0$. The formula gives $\xi=96/W^2$, the correct value is about $105/W^2$, because this perturbation theory breaks down at the band center ([Kappus and Wegner 1981](https://doi.org/10.1007/BF01294272)). Can you see the difference?
3. Use a better $\sigma$ for the ground state, such as $-2.67$. How many steps of inverse iteration are needed, and what happens to the number of CG steps in each?
4. Replace `TridiagonalSolver` by `ietl_gmres` for $\sigma=1$. How many steps does GMRES need for an indefinite matrix of this size?
