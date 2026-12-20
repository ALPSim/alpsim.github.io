---
title: IETL-08 Arnoldi
math: true
toc: true
---

## Particles that cannot pass each other

Not every matrix of physics is Hermitian. Put $N$ particles on a ring of $L$ sites. Each hops to the right with rate $p$ and to the left with rate $q$, if the site is empty. The probabilities $P$ of the configurations obey the master equation

$$
\frac{dP}{dt}=MP .
$$

For $p=q$, the symmetric exclusion process, $M$ is symmetric and the particles diffuse. For $q=0$, the totally asymmetric exclusion process (TASEP), there is a current, detailed balance is broken, and $M$ is not symmetric. It is a model of traffic, of ribosomes on RNA and of growing surfaces.

The eigenvalue 0 of $M$ belongs to the stationary state; all others have negative real parts. The one with the next largest real part decays last, and sets the relaxation rate $\Delta=-\mathrm{Re}\,\lambda_1$.

## The program

The Arnoldi algorithm is the counterpart of Lanczos for non-Hermitian matrices. It projects $M$ on the Krylov space, but the projected matrix is no longer tridiagonal, so all vectors must be kept and each new one orthogonalized to all others. In <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/tasep.cpp" data-filename="tasep.cpp" target="_blank" rel="noopener">`tasep.cpp`</a>:

```cpp
// The two eigenvalues with the largest real part: 0 (steady state) and the slowest decay
std::vector<std::complex<double>> slowest_modes(int L, double p, double q, unsigned& steps)
{
    ExclusionProcess m(L, L / 2, p, q);
    Space space(m.dimension());
    boost::lagged_fibonacci607 gen;
    ietl::simple_arnoldi<ExclusionProcess, Space, boost::lagged_fibonacci607> solver(m, space, gen);
    ietl::arnoldi_iteration<double> iter(400, 2, 1e-8, 1e-8); // steps, levels, tolerances
    solver.calculate_eigenvalues(iter);
    if (iter.error_code() != 0)
        throw std::runtime_error("the Arnoldi algorithm did not converge");
    steps = iter.iterations();
    return {solver.get_eigenvalue(0), solver.get_eigenvalue(1)};
}
```

`ietl::simple_arnoldi` finds the eigenvalues with the **largest real part**, in descending order, as complex numbers. This is what we need here; for those with the smallest real part, use $-M$. The arguments of `arnoldi_iteration` are the largest number of steps, the number of eigenvalues and the relative and absolute tolerance. The solver does not restart, so it stores one vector for each step: about 245 vectors for $L=16$.

The eigenvalue 0 is a useful check: it must be there because probability is conserved.

## Results

```
# p = 0.5, q = 0.5, half filling
#  L  steps  steady state  gap       exponent  1-cos(2 pi/L)
   6     12         2e-15  0.500000            0.500000
   8     35         4e-15  0.292893  1.8590    0.292893
  10     55         1e-14  0.190983  1.9164    0.190983
  12     74         7e-15  0.133975  1.9446    0.133975
  14     92         7e-15  0.099031  1.9605    0.099031
  16    113         1e-14  0.076120  1.9705    0.076120

# p = 1.0, q = 0.0, half filling
#  L  steps  steady state  gap       exponent  gap*L^(3/2)
   6     13         4e-15  0.534429            7.854467
   8     40         2e-15  0.337173  1.6011    7.629355
  10     81         5e-15  0.235678  1.6049    7.452781
  12    128         1e-14  0.176086  1.5988    7.319739
  14    179         4e-15  0.137790  1.5909    7.217859
  16    245         1e-14  0.111531  1.5834    7.137961

# exact for p = 1, q = 0, large L: gap*L^(3/2) = 6.509189
```

The column `exponent` compares neighboring sizes, $\Delta\propto L^{-z}$.

![Relaxation rates of the symmetric and the totally asymmetric exclusion process against the size of the ring](/figs/ietl/ietl08_relaxation.png)

- **Symmetric.** $\Delta=1-\cos(2\pi/L)$ is exact, the same as for a single particle, and the program reproduces it. For large $L$, $\Delta\propto L^{-2}$: diffusion, $z=2$.
- **Totally asymmetric.** The relaxation rate decreases more slowly, with an exponent that approaches $z=3/2$, that of the Kardar-Parisi-Zhang universality class of growing surfaces. [Gwa and Spohn (1992)](https://doi.org/10.1103/PhysRevA.46.844) obtained it from the Bethe ansatz. At half filling $\Delta L^{3/2}\to6.509$ ([Golinelli and Mallick 2005](https://doi.org/10.1088/0305-4470/38/7/001)). Our values, $7.22$ for $L=14$ and $7.14$ for $L=16$, extrapolate linearly in $1/L$ to $6.58$.

We get a dynamical exponent from small matrices, without random numbers and their statistical errors.

## Exercises

1. Change the density to $\rho=N/L=1/4$. $\lambda_1$ is now complex. What does its imaginary part mean? Compare it with $2\pi(1-2\rho)/L$, its value for large $L$.
2. Interpolate between the two cases with $q=0.4$. Which exponent do small systems show, and which one do you expect for large ones?
3. Replace the ring by an open chain, where particles enter on the left with rate $\alpha$ and leave on the right with rate $\beta$. The stationary state now has phase transitions. How does the relaxation rate depend on $L$ at $\alpha=\beta=1$, and how at $\alpha=1$, $\beta=1/4$?
