---
title: IETL-06 反迭代
math: true
toc: true
---

## Anderson 模型的局域态

Lanczos 求出谱的边缘，而有些问题涉及谱的中部。无序链中的电子，

$$
H=\sum_i\varepsilon_i|i\rangle\langle i|-\sum_i\left(|i\rangle\langle i+1|+|i+1\rangle\langle i|\right),\qquad
\varepsilon_i\in[-W/2,W/2],
$$

只有局域态（[Anderson 1958](https://doi.org/10.1103/PhysRev.109.1492)）。在给定能量 $E$ 处，它们有多大？

**反迭代**可以回答这个问题。$H$ 最接近 $\sigma$ 的本征值 $E_n$ 给出 $(H-\sigma)^{-1}$ 模最大的本征值 $1/(E_n-\sigma)$，而幂法可以求出它。每一步求解线性方程组 $(H-\sigma)y=v$。**Rayleigh 商迭代**更进一步，在每一步之后用当前的最佳估计 $\langle v|H|v\rangle$ 代替 $\sigma$。在接近解时，每一步正确的位数增至三倍。

## 程序

在 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/anderson.cpp" data-filename="anderson.cpp" target="_blank" rel="noopener">`anderson.cpp`</a> 中，`ietl::inverse` 和 `ietl::rayleigh` 使用由我们提供的线性求解器，它是一个函数对象 `solver(matrix, sigma, v, y)`。这正是它们的优势：可以为自己的矩阵选用最好的求解器。该链是三对角的，因此高斯消元只需 $O(L)$ 次运算（程序中的 `TridiagonalSolver`）。

对于没有这种结构的矩阵，IETL 提供迭代线性求解器：`ietl_cg` 用于正定矩阵，`ietl_gmres` 和 `ietl_bicgstabl` 用于其他矩阵。如果 $\sigma$ 低于谱的下界，$H-\sigma$ 就是正定的，因此共轭梯度法可以给出基态：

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

`ietl_cg` 不报告失败，因此我们检查它的解。求解器抛出的异常会终止迭代并传到我们的程序。

## 结果

```
# L = 1000, W = 2
# method               target    energy          residual  steps
inverse, elimination   1.0000  +0.9978077035  1e-13     50
inverse, CG           -3.1000  -2.6496727799  4e-11    258
Rayleigh quotient        none  -1.4762387124  2e-16      4
```

- 第一行是最接近 $E=1$ 的态，位于谱的中部。
- 第二行是该链的基态。它的 258 步显示了反迭代的弱点：每一步误差缩小为原来的 $|E_0-\sigma|/|E_1-\sigma|$，而由于 $\sigma=-3.1$ 离两个能级都很远，这个比值接近 1。
- Rayleigh 迭代在四步内收敛，但收敛到*某个*态。它没有目标。

这两种方法互为补充。先用几步反迭代将向量移到 $E$ 附近，然后 Rayleigh 迭代快速收敛。为了传递向量，我们使用一个依次返回其各分量的生成器：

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

我们并不要求得到*最接近* $E$ 的态。这使方法更稳健：有些链在 $E$ 两侧几乎相同的距离处各有一个能级，单用反迭代几乎不会收敛。

这样，我们对每个 $W$ 取 500 条链，测量 $E=1$ 附近的态占据多少个格点，即参与数 $P=1/\sum_i\psi_i^4$：

```
# E = 1, L = 4000, average over 500 chains
#  W      P    error     xi   P/xi
 0.5   303.1    5.6   288.0  1.05
 0.7   166.9    3.0   146.9  1.14
 1.0    80.3    1.5    72.0  1.12
 1.4    41.8    0.8    36.7  1.14
 2.0    21.9    0.4    18.0  1.22
```

对于弱无序，微扰论给出局域化长度 $\xi=24(4-E^2)/W^2$，态按 $e^{-|i-i_0|/\xi}$ 衰减。$P$ 与之一致：当 $P$ 缩小到十四分之一时，$P/\xi$ 始终在 $1.05$ 到 $1.22$ 之间。即使很弱的无序也会使所有态局域化，其大小按 $W^{-2}$ 发散。

## 练习

1. 在对数坐标下画出 $W=1$ 时一个态的 $|\psi_i|$。衰减是指数的吗？涨落有多大？
2. 在 $E=0$ 处测量 $P$。公式给出 $\xi=96/W^2$，而正确值约为 $105/W^2$，因为这种微扰论在能带中心失效（[Kappus and Wegner 1981](https://doi.org/10.1007/BF01294272)）。您能看出差别吗？
3. 为基态选用更好的 $\sigma$，例如 $-2.67$。需要多少步反迭代？每一步中的 CG 步数如何变化？
4. 对 $\sigma=1$，用 `ietl_gmres` 代替 `TridiagonalSolver`。对于这样大小的不定矩阵，GMRES 需要多少步？
