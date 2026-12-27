---
title: IETL-07 Jacobi-Davidson
math: true
toc: true
---

## The Mott insulator

Bosons on a chain with hopping $t=1$ and repulsion $U$,

$$
H=-t\sum_i\left(b_i^\dagger b_{i+1}+b_{i+1}^\dagger b_i\right)+\frac U2\sum_i n_i(n_i-1),
$$

form a Mott insulator at one boson per site and large $U$: every boson stays on its site, and an excitation costs an energy of about $U$. The matrix is dominated by its diagonal. We know much about the solution before we start, and the Jacobi-Davidson algorithm can use this knowledge.

Like Lanczos, it diagonalizes $H$ in a small space that grows in every step. It chooses the new vector $z$ differently: as a correction to the current approximation $u$ with energy $\theta$, from the equation

$$
(1-uu^\dagger)(H-\theta)(1-uu^\dagger)\,z=-(H-\theta)u .
$$

This needs to be solved only roughly, with a few steps of a linear solver. A **preconditioner**, an approximate inverse of $H-\theta$ that is cheap to apply, makes these steps more effective.

## The program

The program is <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/bose_hubbard.cpp" data-filename="bose_hubbard.cpp" target="_blank" rel="noopener">`bose_hubbard.cpp`</a>, for seven sites with open ends and seven bosons (1716 states). As a preconditioner we take the inverse of the diagonal. IETL applies it, like the matrix, with `ietl::mult`:

```cpp
// Approximate inverse of H - theta: that of its diagonal
struct DiagonalPreconditioner {
    DiagonalPreconditioner(BoseHubbard const& h, double theta) : inverse(h.dimension())
    {
        for (unsigned k = 0; k < inverse.size(); ++k)
            inverse[k] = 1 / (h.diagonal[k] - theta);
    }
    Vector inverse;
};

// The products that the IETL solvers call. Declare them before including them.
namespace ietl {
inline void mult(BoseHubbard const& h, Vector const& x, Vector& y) { h.multiply(x, y); }
inline void mult(DiagonalPreconditioner const& k, Vector const& x, Vector& y)
{
    y = k.inverse.cwiseProduct(x);
}
}
```

The call asks for two levels, and for five steps of GMRES for each correction:

```cpp
ietl::jd<BoseHubbard, Space> jd(h, space);
ietl::jd_iteration<double> jd_iter(500);
DiagonalPreconditioner preconditioner(h, -1.);
jd.eigensystem(jd_iter, start, 2, preconditioner, ietl::ietl_gmres(5));
```

`ietl::jd_iteration<double>(500)` allows 500 steps; further arguments set the size of the space and the tolerances. Unlike Lanczos, `jd` throws an exception if it does not converge.

## Start vector and search space

`start` is not a random vector. It is the Mott state, with one boson on each site, plus $1\%$ of noise so that the excited states are present:

```cpp
// Start vector: one boson on each site, plus a little of all other states. IETL
// asks a generator for the elements one after the other.
class MottState {
public:
    explicit MottState(BoseHubbard const& h) : site(0), k(0)
    {
        for (unsigned i = 1; i < h.dimension(); ++i)
            if (h.diagonal[i] < h.diagonal[site])
                site = i;
    }
    double operator()() { const double r = 0.01 * random(); return k++ == site ? 1 : r; }
private:
    unsigned site, k;
    Random random;
};
```

A good start vector saves work if you only want the ground state: at $U=40$ with the preconditioner it takes 24 matrix-vector products, and about 38 from a random vector. For two levels it makes no difference.

A random start vector needs care for another reason. Its energy lies in the middle of the spectrum, and an accurate correction leads to the level closest to the current $\theta$, which is then an excited one. IETL therefore begins like Lanczos: it adds the residual $(H-\theta)u$ itself until the space has its smallest size, 10 vectors by default, and solves the correction equation only after that. With this default, `jd` found both levels from each of 40 random start vectors for every $U$ of the table below.

{{< callout type="warning" >}}
Keep the smallest size of the search space, the second argument of `jd_iteration`, near its default of 10. With 3 vectors, the preconditioner and $U=80$, `jd` missed the ground state in 23 of 40 runs with random start vectors and returned excited levels instead, without an error. Compare with Lanczos for a small system, as the program does.
{{< /callout >}}

## Results

```
# ground state and gap: matrix-vector products
#  U/t  E0             gap         Lanczos  JD  JD+preconditioner
    10  -2.362682844  6.002505      208   258   109
    20  -1.195458225  15.509914      266   343   123
    40  -0.599436191  35.284782      314   435   137
    80  -0.299929647  75.178147      353   513   173
```

The energies of the three methods agree, and for large $U$ they agree with $E_0\approx-4(L-1)t^2/U$ from second-order perturbation theory. The gap approaches $U$, reduced by the kinetic energy of the extra boson and the hole.

The last three columns are the numbers of matrix-vector products, which dominate the cost of a large problem. With the preconditioner, Jacobi-Davidson needs about half as many as Lanczos, and gives the eigenvectors as well. Without it, it needs more than Lanczos. It also has to store up to 20 basis vectors and their products with $H$, where Lanczos stores a few vectors. So for the lowest levels of a matrix without a good preconditioner, use Lanczos. The numbers can differ slightly on your computer.

## Interior levels

With $U\gg t$ the spectrum consists of bands around $U,2U,\dots$, for one, two and more pairs of an extra boson and a hole. `eigensystem_harmonic` finds levels directly above a target energy, anywhere in the spectrum. We put targets in the gaps at $U/2$ and $3U/2$:

```cpp
for (double target : {U / 2, 3 * U / 2}) {
    ietl::jd<BoseHubbard, Space> jd(h, space);
    ietl::jd_iteration<double> iter(1000, 20, 40); // steps, smallest and largest search space
    ietl::ietl_gmres gmres(30);
    jd.eigensystem_harmonic(iter, gen, 3, target, gmres);
```

```
# U/t = 40: first levels above a target in the gaps
# target  levels
     20  34.6853460  34.7015496  35.6182310
     60  73.3694799  73.4758455  73.4759230
```

The first line is the lower edge of the first band. Its first level is $E_0$ plus the gap $35.2848$ of the table above. The second line is the edge of the second band; Lanczos would first have to converge the 43 levels below it.

Interior levels are harder than the edges. Solve the correction equation well (here with 30 steps), and place the target in a gap. Very close to a level, the next one can be skipped, and `jd` throws an exception if it cannot compute a level accurately.

## Exercises

1. In the run with the preconditioner, replace `start` by `gen` and `jd_iter(500)` by `jd_iter(500, 3, 20)`, a smallest search space of 3 vectors. For which $U$ does `jd` miss the ground state? Try several seeds, `Random(2)` and so on. How does it depend on the number of GMRES steps?
2. Scan $U$ from 2 to 20 for $L=5,6,7$. Does the gap close in the infinite system? The transition to the superfluid is at $U/t\approx3.3$.
3. Find the upper edge of the first band with a target in the gap above it. Hint: use the levels of $-H$.
