---
title: IETL-01 Power method
math: true
toc: true
---

## The 2D Ising model on a strip

Multiply a vector by a matrix again and again, and it turns into the eigenvector of the eigenvalue of largest magnitude. This is the power method, the simplest iterative eigensolver. We use it to learn how IETL works, on a problem where it is a natural choice: the transfer matrix of a classical model.

Take the Ising model, $E=-J\sum_{\langle ij\rangle}s_is_j$ with $K=J/k_BT$, on a strip that is $L$ spins around (periodic) and infinitely long. Adding one ring of spins multiplies the partition function by the transfer matrix $T = D^{1/2}FD^{1/2}$ with

$$
D_{ss} = e^{K\sum_i s_is_{i+1}},\qquad F_{ss'}=e^{K\sum_i s_is'_i},
$$

where $s$ and $s'$ are the $2^L$ states of neighboring rings. Its two largest eigenvalues $\Lambda_0>\Lambda_1$ give the free energy per site $f$ and the correlation length $\xi$ along the strip:

$$
-\frac{f}{k_BT} = \frac{\ln\Lambda_0}{L},\qquad \frac1\xi=\ln\frac{\Lambda_0}{\Lambda_1}.
$$

All matrix elements are positive, so $\Lambda_0$ is positive and not degenerate (Perron-Frobenius), as the power method requires.

## The program

The program is <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/ising_strip.cpp" data-filename="ising_strip.cpp" target="_blank" rel="noopener">`ising_strip.cpp`</a>. An IETL program has four ingredients.

**1. A matrix.** IETL never looks at the elements of a matrix; it only calls `ietl::mult(matrix, x, y)`, which has to compute $y=Ax$. The matrix can therefore be any class. Ours does not store the $2^L\times2^L$ numbers: $D$ is diagonal, and $F$ is a product of $2\times2$ matrices, one for each spin, so a product takes $O(L\,2^L)$ operations:

```cpp
void multiply(Vector const& x, Vector& y) const
{
    y.resize(x.size());
    for (unsigned s = 0; s < x.size(); ++s)
        y[s] = sqrt_d[s] * x[s];
    // F is a product of 2x2 matrices, one for each spin
    const double same = std::exp(K), flipped = std::exp(-K);
    for (int i = 0; i < L; ++i)
        for (unsigned s = 0; s < x.size(); ++s)
            if (!((s >> i) & 1)) {
                const double down = y[s], up = y[s | 1u << i];
                y[s] = same * down + flipped * up;
                y[s | 1u << i] = flipped * down + same * up;
            }
    for (unsigned s = 0; s < x.size(); ++s)
        y[s] *= sqrt_d[s];
}
```

The function `ietl::mult` connects the class to the library. It must come **before** the solver headers, and after `ietl/interface/eigen.h`, which teaches IETL the operations on Eigen vectors:

```cpp
// The product that the IETL solvers call. Declare it before including them.
namespace ietl {
inline void mult(TransferMatrix const& t, Vector const& x, Vector& y) { t.multiply(x, y); }
}

#include <ietl/iteration.h>
#include <ietl/power.h>
#include <ietl/vectorspace.h>
```

**2. A vector space**, `ietl::vectorspace<Vector>`, which knows the dimension and creates new vectors.

**3. A generator** for the start vector, any function object that returns numbers. All tutorials use the one in <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/random.hpp" data-filename="random.hpp" target="_blank" rel="noopener">`random.hpp`</a>:

```cpp
// Numbers in [0,1). IETL passes the generator by value and copies it to create
// the same start vector again: a copy of a std::mt19937 continues with the same
// numbers. Dividing by 2^32 gives the same numbers on every platform, which
// std::uniform_real_distribution does not promise.
class Random {
public:
    explicit Random(unsigned seed = 1) : engine(seed) {}
    double operator()() { return engine() / 4294967296.; }
private:
    std::mt19937 engine;
};
```


**4. An iteration object**, which counts the steps and decides when to stop. `ietl::basic_iteration` takes the largest number of steps and a relative tolerance for the residual $|Ax-\lambda x|$.

```cpp
Result largest_eigenvalue(int L, double K)
{
    TransferMatrix t(L, K);
    ietl::vectorspace<Vector> space(1u << L);
    Random gen;
    ietl::basic_iteration<double> iter(100000, 1e-10); // steps, relative tolerance
    const auto result = ietl::power(t, gen, iter, space);
    if (iter.error_code() != 0)
        throw std::runtime_error("the power method did not converge");
    return {result.first, iter.iterations()};
}
```

Always look at `error_code()`: it is not zero if the solver gave up because it ran out of steps.

## Results

At the critical point $K_c=\frac12\ln(1+\sqrt2)$:

```
# critical point, K = 0.44068679
#  L  ln(lambda)/L    exact           steps    c
   4  0.9467841410  0.9467841410     97  0.52219
   6  0.9370953534  0.9370953534    142  0.50878
   8  0.9338245734  0.9338245734    174  0.50471
  10  0.9323288953  0.9323288953    209  0.50296
  12  0.9315208580  0.9315208580    252  0.50204
  14  0.9310350874  0.9310350874    268  0.50149
```

The second and third columns agree to ten digits; the exact values are those of [Kaufman (1949)](https://doi.org/10.1103/PhysRev.76.1232). The last column is physics. Conformal field theory predicts how the free energy of a critical strip approaches that of the infinite plane,

$$
\frac{\ln\Lambda_0}{L} = -\frac{f_\infty}{k_BT}+\frac{\pi c}{6L^2}+\dots,
$$

with the central charge $c$, which is $1/2$ for the Ising universality class. Strips of fourteen spins give it to $0.3\%$.

![Central charge estimates of the critical Ising model from strips of width 4 to 14, against 1/L squared](/figs/ietl/ietl01_central_charge.png)

Now the cost. In each step the error shrinks by $\Lambda_1/\Lambda_0=e^{-1/\xi}$, so the number of steps is proportional to the correlation length:

```
# L = 10, steps and correlation length
#  T/Tc   steps        xi   steps/xi
   2.00      18     0.919      19.58
   1.50      28     1.502      18.64
   1.20      56     3.145      17.81
   1.10      92     5.290      17.39
   1.00     209    12.679      16.48
   0.95     378    23.726      15.93
   0.90     776    50.758      15.29
```

Below $T_c$, $\xi$ grows exponentially with $L$, because $\Lambda_0$ and $\Lambda_1$ become the degenerate states of the two magnetizations, and the power method becomes useless. The Lanczos algorithm of [IETL-02](../ietl02) converges much faster.

## Exercises

1. $T$ commutes with the flip of all spins, and $\Lambda_1$ belongs to an odd eigenvector. Start from an even vector, for example with a generator that always returns 1. How many steps does $T=0.9\,T_c$ take now, and why?
2. Verify $\xi$ with `ietl::lanczos` and the iteration object `ietl::lanczos_iteration_nhighest`, which give $\Lambda_0$ and $\Lambda_1$ in one run.
3. Change the couplings along the strip to $K'\neq K$. The critical line is $\sinh 2K\,\sinh2K'=1$. Does the formula above still give $c=1/2$ there? What is missing?
