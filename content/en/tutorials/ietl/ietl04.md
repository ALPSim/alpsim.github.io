---
title: IETL-04 Eigenvectors
math: true
toc: true
---

## Spin correlations of the Heisenberg chain

To see how the spins of the Heisenberg chain of [IETL-02](../ietl02) are arranged we need the ground state vector $\psi$, from which we compute the correlation function and the structure factor

$$
C(r)=\frac1L\sum_i\langle S^z_iS^z_{i+r}\rangle,\qquad
S(q)=\sum_r e^{iqr}\,C(r).
$$

## The program

Lanczos does not store the vectors of its recursion, so it cannot return the eigenvector right away. It runs the recursion a second time and sums up the vectors as it goes. The call in <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/correlations.cpp" data-filename="correlations.cpp" target="_blank" rel="noopener">`correlations.cpp`</a> is

```cpp
ietl::lanczos<HeisenbergChain, Space> solver(h, space);
ietl::lanczos_iteration_nlowest<double> iter(1000, 1);
solver.calculate_eigenvalues(iter, gen);
if (iter.error_code() != 0)
    throw std::runtime_error("the Lanczos algorithm did not converge");
const std::vector<double> levels = solver.eigenvalues();

std::vector<Vector> vectors;
ietl::Info<double> info;
solver.eigenvectors(levels.begin(), levels.begin() + 1, std::back_inserter(vectors), info, gen);
if (info.error_info(0) != ietl::Info<double>::ok)
    throw std::runtime_error("no eigenvector");
const Vector& psi = vectors[0];
```

- The first two arguments are the range of eigenvalues whose vectors we want. Copy them first: the call changes the solver.
- The third receives the vectors.
- `info` reports for each vector the residual $|H\psi-E\psi|$ and whether the calculation succeeded.
- `gen` must create the **same start vector** as in `calculate_eigenvalues`. We pass a copy of the same generator in both calls.

Measurements that are diagonal in $S^z$ are averages with the weights $\psi_k^2$. The correlations for all distances take one loop over the basis:

```cpp
// C(r) = <S^z_i S^z_(i+r)>, averaged over i
std::vector<double> c(L);
for (unsigned k = 0; k < h.dimension(); ++k)
    for (int r = 0; r < L; ++r) {
        const unsigned s = h.state(k);
        const unsigned shifted = s >> r | s << (L - r);
        int sum = 0;
        for (int i = 0; i < L; ++i)
            sum += ((s >> i) & 1) == ((shifted >> i) & 1) ? 1 : -1;
        c[r] += psi[k] * psi[k] * sum / (4. * L);
    }
```

## Results

```
# L = 20, E0 = -8.904386530, |H psi - E0 psi| = 2e-10
# 3 C(1) = -0.445219326, E0/L = -0.445219326

#  r  C(r)
   0  +0.250000
   1  -0.148406
   2  +0.061351
   3  -0.051949
   4  +0.036504
   5  -0.033933
   6  +0.027741
   7  -0.027215
   8  +0.024069
   9  -0.024672
  10  +0.023023

# q/pi  S(q)
  0.00  0.000000
  0.10  0.028285
  0.20  0.058610
  0.30  0.091343
  0.40  0.127773
  0.50  0.169940
  0.60  0.221262
  0.70  0.288168
  0.80  0.385119
  0.90  0.557148
  1.00  1.144705
```

The first two lines are checks. The residual is small, and the energy is recovered from the state: the ground state is a singlet, so $\langle\mathbf S_i\cdot\mathbf S_{i+1}\rangle=3C(1)$, which must be $E_0/L$. It is, to all nine digits. Such a check costs nothing; add one whenever you compute an observable.

![Spin correlations and structure factor of the Heisenberg chain with 20 sites](/figs/ietl/ietl04_correlations.png)

The correlations alternate in sign: neighboring spins tend to point in opposite directions. They decay slowly, in the infinite chain as

$$
C(r)\propto(-1)^r\,\frac{\sqrt{\ln r}}{r},
$$

without long-range order. The structure factor has its peak at $q=\pi$, which grows with the size of the chain, but only as $(\ln L)^{3/2}$; with long-range order it would grow as $L$. $S(0)=0$, because the total $S^z$ is zero.

## Exercises

1. Compute $S(\pi)$ for $L=8,\dots,20$ and plot it against $(\ln L)^{3/2}$ and against $L$.
2. Compute $\langle S^+_iS^-_{i+r}\rangle$. This operator is not diagonal, so you need to find the position of the flipped state. Rotational symmetry relates the result to $C(r)$: how?
3. Pass a generator with another seed to `eigenvectors`. What does `info` say?
