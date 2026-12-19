---
title: IETL-02 Lanczos
math: true
toc: true
---

## 海森堡链

幂法只保留最后一个向量。Lanczos 算法则利用整个序列 $v, Hv, H^2v,\dots$：它将 $H$ 投影到这些向量张成的空间（Krylov 空间）上，$H$ 在其中成为三对角矩阵 $T$，然后对角化 $T$。即使矩阵有数百万行，$T$ 的最低和最高本征值也往往在一百步之内收敛到 $H$ 的本征值。只需存储少数几个向量。

我们计算具有周期边界的自旋 1/2 海森堡链的基态能量和自旋能隙，

$$
H=\sum_{i=1}^{L}\mathbf S_i\cdot\mathbf S_{i+1}
=\sum_{i=1}^{L}\left[S^z_iS^z_{i+1}+\tfrac12\left(S^+_iS^-_{i+1}+S^-_iS^+_{i+1}\right)\right].
$$

[ED-02](../../ed/ed02) 用 `sparsediag` 做同样的计算。这里我们自己编写程序。

## 程序

哈密顿量在 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/heisenberg.hpp" data-filename="heisenberg.hpp" target="_blank" rel="noopener">`heisenberg.hpp`</a> 中，主程序在 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/heisenberg_levels.cpp" data-filename="heisenberg_levels.cpp" target="_blank" rel="noopener">`heisenberg_levels.cpp`</a> 中。总 $S^z$ 守恒，因此我们在向上自旋数目固定的子空间中计算。一个状态是一个整数，其各个二进制位就是自旋；`states` 列出该子空间的状态，`index` 给出某个状态在列表中的位置。乘积将每个键作用于每个状态：

```cpp
void multiply(Vector const& x, Vector& y) const
{
    y.resize(x.size(), false);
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

与 [IETL-01](../ietl01) 一样，函数 `ietl::mult` 调用 `multiply`。求解器是一个类，由矩阵和向量空间构造，`calculate_eigenvalues` 接受一个迭代对象和一个生成器：

```cpp
Result lowest_level(int L, int n_up)
{
    HeisenbergChain h(L, n_up);
    Space space(h.dimension());
    ietl::lanczos<HeisenbergChain, Space> solver(h, space);
    ietl::lanczos_iteration_nlowest<double> iter(1000, 1); // steps, levels
    solver.calculate_eigenvalues(iter, boost::lagged_fibonacci607());
    if (iter.error_code() != 0)
        throw std::runtime_error("the Lanczos algorithm did not converge");
    return {solver.eigenvalues()[0], solver.errors()[0], h.dimension(), iter.iterations()};
}
```

`ietl::lanczos_iteration_nlowest<double> iter(1000, 1)` 在最低能级收敛（默认接近机器精度）或达到 1000 步时停止。`eigenvalues()` 和 `errors()` 按升序返回 $T$ 的**所有**本征值及其误差估计；其中只有您所要求的那些已经收敛。

{{< callout type="warning" >}}
生成器按值传递，IETL 通过复制它来再次产生同一个初始向量。请使用复制后仍给出相同数列的生成器，例如 Boost.Random 中的生成器，而不要使用引用全局随机数生成器的函数。
{{< /callout >}}

对于偶数 $L$，基态是自旋单态，位于有 $L/2$ 个向上自旋的子空间。第一激发态是三重态，其 $S^z=1$ 的成员是有 $L/2+1$ 个向上自旋的子空间中的最低态。能隙就是两个能量之差。

## 结果

```
#  L  dimension  steps  E0              error    E0/L       c        gap        L*gap
   4          6      4  -2.000000000  1e-15  -0.500000  1.1060  1.000000  4.0000
   6         20     13  -2.802775638  2e-16  -0.467129  1.0497  0.684742  4.1084
   8         70     32  -3.651093409  2e-14  -0.456387  1.0302  0.522674  4.1814
  10        252     40  -4.515446354  9e-14  -0.451545  1.0210  0.423239  4.2324
  12        924     51  -5.387390917  5e-14  -0.448949  1.0158  0.355848  4.2702
  14       3432     57  -6.263549534  8e-14  -0.447396  1.0126  0.307106  4.2995
  16      12870     67  -7.142296361  1e-13  -0.446394  1.0105  0.270190  4.3230
  18      48620     75  -8.022749087  1e-13  -0.445708  1.0089  0.241249  4.3425
  20     184756     81  -8.904386530  1e-13  -0.445219  1.0078  0.217946  4.3589
# exact for an infinite chain: E0/L = -0.443147, c = 1, gap = 0
```

从 $L=8$ 到 $L=20$，步数从 32 增加到 81，而维数增大到 2600 倍。

- 每个格点的能量趋近 Hulthén (1938) 的 Bethe 拟设结果 $\frac14-\ln2$。
- 该链是临界的，中心荷 $c=1$，自旋速度 $v=\pi/2$，因此与 IETL-01 的伊辛条带类似，长链满足 $E_0/L=e_\infty-\pi cv/6L^2$。`c` 一列给出由此得到的估计值：$L=20$ 时为 $1.008$。
- 能隙按 $1/L$ 闭合：无限长链是无能隙的。$L\Delta$ 应趋近 $\pi^2/2\approx4.93$，但非常缓慢，带有该链特有的 $\propto1/\ln L$ 的修正。

## 练习

1. 计算 $L=12$ 时 $S^z=0$ 子空间的十个最低能级。其中哪些也出现在 $S^z=1$ 子空间中？这说明它们的总自旋是多少？
2. 加入次近邻耦合 $J_2$。在 $J_2=1/2$（Majumdar-Ghosh 点）基态能量恰为 $-3L/8$。请验证。有多少个基态？[IETL-03](../ietl03) 有助于回答这个问题。
3. 测量运行时间随 $L$ 的变化。其中有多少花在 `multiply` 上？
