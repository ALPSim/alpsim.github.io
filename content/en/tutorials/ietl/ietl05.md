---
title: IETL-05 Complex matrices
math: true
toc: true
---

## An electron in a quantum dot

IETL is not limited to spins or to real numbers. We solve the Schrödinger equation of an electron in two dimensions, in a harmonic trap and a magnetic field $B$ perpendicular to the plane,

$$
H=\frac12\left(\mathbf p+\mathbf A\right)^2+\frac12\left(x^2+y^2\right),
$$

in units with $\hbar=m=e=\omega_0=1$. This is a standard model of a quantum dot. Fock (1928) and Darwin (1931) found its levels,

$$
E_{n,l}=(2n+|l|+1)\sqrt{1+\frac{B^2}4}-\frac{lB}2,\qquad n=0,1,\dots,\quad l=0,\pm1,\dots
$$

We put the plane on a grid with spacing $a$. The kinetic energy becomes a hopping $t=1/2a^2$ between neighboring points. In the gauge $\mathbf A=(-By,0)$ the field multiplies the hopping in the $x$ direction by the phase $e^{-iBya}$ (Peierls substitution). The matrix is complex and Hermitian, with at most five elements in each row.

## The program

The program is <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/fock_darwin.cpp" data-filename="fock_darwin.cpp" target="_blank" rel="noopener">`fock_darwin.cpp`</a>. Three things change for complex numbers: the vector type,

```cpp
using Scalar = std::complex<double>;
using Vector = Eigen::VectorXcd; // elements of type Scalar
```

the product, in which the two directions of a hop have conjugate phases,

```cpp
void multiply(Vector const& x, Vector& y) const
{
    y.resize(x.size());
    const double t = 1 / (2 * a * a);
    for (int j = 0; j < N; ++j)     // y direction
        for (int i = 0; i < N; ++i) { // x direction
            const int k = i + N * j;
            Scalar sum = (4 * t + (r2[i] + r2[j]) / 2) * x[k];
            if (i + 1 < N) sum -= t * phase[j] * x[k + 1];
            if (i > 0)     sum -= t * std::conj(phase[j]) * x[k - 1];
            if (j + 1 < N) sum -= t * x[k + N];
            if (j > 0)     sum -= t * x[k - N];
            y[k] = sum;
        }
}
```

and the generator, which returns complex numbers. Eigenvalues and tolerances stay real.

```cpp
// random numbers for complex vectors
struct ComplexGenerator {
    Random gen;
    Scalar operator()()
    {
        const double re = gen() - 0.5;
        return Scalar(re, gen() - 0.5);
    }
};

std::vector<double> lowest_levels(int N, double B, unsigned n, unsigned& steps)
{
    QuantumDot h(N, 12., B);
    Space space(N * N);
    ietl::lanczos<QuantumDot, Space> solver(h, space);
    const double tolerance = 1e-12;
    const unsigned check_each = 20; // the test costs more than a step: not after every one
    ietl::lanczos_nlowest_better<double> iter(5000, n, tolerance, tolerance, check_each);
    solver.calculate_eigenvalues(iter, ComplexGenerator());
    if (iter.error_code() != 0)
        throw std::runtime_error("the Lanczos algorithm did not converge");
    steps = iter.iterations();
    return {solver.eigenvalues().begin(), solver.eigenvalues().begin() + n};
}
```

The iteration object is new, too. In every step `lanczos_iteration_nlowest` diagonalizes $T$ to see if the levels have converged. After several hundred steps this takes longer than the product with our very sparse matrix. `lanczos_nlowest_better` does the test only every `check_each` steps; here that makes the program more than ten times faster.

## Results

```
# grid 63 x 63: lowest levels, exact levels in the second line
#   B  steps  E
  0.5    240  1.02815  1.80608  2.30128  2.58322
              1.03078  1.81155  2.31155  2.59233
  1.0    220  1.11408  1.73009  2.34583  2.71829
              1.11803  1.73607  2.35410  2.73607
  1.5    240  1.24366  1.74215  2.24055  2.73886
              1.25000  1.75000  2.25000  2.75000
  2.0    220  1.40435  1.81742  2.23046  2.64346
              1.41421  1.82843  2.24264  2.65685
  2.5    220  1.58624  1.93614  2.28602  2.63589
              1.60078  1.95156  2.30234  2.65312
  3.0    320  1.78241  2.08449  2.38657  2.68864
              1.80278  2.10555  2.40833  2.71110
```

![Fock-Darwin levels: exact lines and the levels computed on the grid](/figs/ietl/ietl05_fock_darwin.png)

The computed levels lie slightly below the exact ones. This is not an error of the solver, which has converged to $10^{-12}$, but of the grid:

```
# B = 1: grid error of the ground state
#  N  spacing  steps  error
  15  0.7500      80  0.063912
  31  0.3750     100  0.015845
  63  0.1875     160  0.003956
 127  0.0938     280  0.000989
```

Half the spacing gives a quarter of the error, as expected for the second-order difference formula. It also takes up to twice as many steps: the number of steps grows as the square root of the width of the spectrum, here $\approx4/a^2$, divided by the distance between the levels. Know which error dominates before you ask the solver for more digits. The numbers of steps can differ slightly on your computer.

For strong fields, the levels $l=0,1,2,\dots$ with $n=0$ come together at $E\approx B/2$: they form the lowest Landau level.

## Exercises

1. Set $B=0$. The levels $1,2,3,\dots$ of the two-dimensional oscillator have degeneracies $1,2,3,\dots$ What does Lanczos return for $n=4$? Why is the third level split on the grid? See [IETL-03](../ietl03).
2. Combine the results for two grids to eliminate the $a^2$ error (Richardson extrapolation). How many digits do you gain?
3. Replace the trap by hard walls: keep only the grid points inside a circle. Compare the levels at $B=0$ with the zeros of the Bessel functions. Why does the error now decrease more slowly with $a$?
4. Remove the trap and make the lattice periodic in $x$. With the flux $\alpha=Ba^2/2\pi$ through each plaquette you get the Hofstadter model. Which values of $\alpha$ can you use if the lattice is periodic in $y$ as well?
