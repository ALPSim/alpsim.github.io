---
title: IETL-05 复矩阵
math: true
toc: true
---

## 量子点中的电子

IETL 并不局限于自旋或实数。我们求解二维电子的薛定谔方程，电子处于简谐势阱和垂直于平面的磁场 $B$ 中，

$$
H=\frac12\left(\mathbf p+\mathbf A\right)^2+\frac12\left(x^2+y^2\right),
$$

采用 $\hbar=m=e=\omega_0=1$ 的单位。这是量子点的标准模型。Fock (1928) 和 Darwin (1931) 求出了它的能级，

$$
E_{n,l}=(2n+|l|+1)\sqrt{1+\frac{B^2}4}-\frac{lB}2,\qquad n=0,1,\dots,\quad l=0,\pm1,\dots
$$

我们用间距为 $a$ 的格点离散化平面。动能变为相邻格点之间的跃迁 $t=1/2a^2$。在规范 $\mathbf A=(-By,0)$ 下，磁场使 $x$ 方向的跃迁乘以相位 $e^{-iBya}$（Peierls 替换）。矩阵是复的厄米矩阵，每行最多有五个非零元。

## 程序

程序为 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/fock_darwin.cpp" data-filename="fock_darwin.cpp" target="_blank" rel="noopener">`fock_darwin.cpp`</a>。对于复数有三处改变：向量类型，

```cpp
using Scalar = std::complex<double>;
using Vector = boost::numeric::ublas::vector<Scalar>;
```

乘积，其中一次跃迁的两个方向具有共轭的相位，

```cpp
void multiply(Vector const& x, Vector& y) const
{
    y.resize(x.size(), false);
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

以及返回复数的生成器。本征值和容差仍为实数。

```cpp
// random numbers for complex vectors
struct ComplexGenerator {
    boost::lagged_fibonacci607 gen;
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

迭代对象也是新的。`lanczos_iteration_nlowest` 在每一步都对角化 $T$，以检查能级是否收敛。几百步之后，这比我们这个非常稀疏的矩阵的乘积更费时。`lanczos_nlowest_better` 每隔 `check_each` 步才检查一次；在这里这使程序快了十倍以上。

## 结果

```
# grid 63 x 63: lowest levels, exact levels in the second line
#   B  steps  E
  0.5    220  1.02815  1.80608  2.30128  2.58322
              1.03078  1.81155  2.31155  2.59233
  1.0    280  1.11408  1.73009  2.34583  2.71829
              1.11803  1.73607  2.35410  2.73607
  1.5    260  1.24366  1.74215  2.24055  2.73886
              1.25000  1.75000  2.25000  2.75000
  2.0    260  1.40435  1.81742  2.23046  2.64346
              1.41421  1.82843  2.24264  2.65685
  2.5    260  1.58624  1.93614  2.28602  2.63589
              1.60078  1.95156  2.30234  2.65312
  3.0    220  1.78241  2.08449  2.38657  2.68864
              1.80278  2.10555  2.40833  2.71110
```

![Fock-Darwin 能级：精确曲线与格点上计算的能级](/figs/ietl/ietl05_fock_darwin.png)

计算得到的能级略低于精确值。这不是求解器的误差（它已收敛到 $10^{-12}$），而是格点离散化的误差：

```
# B = 1: grid error of the ground state
#  N  spacing  steps  error
  15  0.7500      80  0.063912
  31  0.3750     100  0.015845
  63  0.1875     160  0.003956
 127  0.0938     300  0.000989
```

间距减半，误差变为四分之一，与二阶差分公式的预期一致。步数也随之增加，最多增加一倍：步数按谱宽（这里 $\approx4/a^2$）与能级间距之比的平方根增长。在要求求解器给出更多位数之前，先弄清哪种误差占主导。

在强磁场下，$n=0$ 的能级 $l=0,1,2,\dots$ 汇聚到 $E\approx B/2$：它们形成最低朗道能级。

## 练习

1. 令 $B=0$。二维谐振子的能级 $1,2,3,\dots$ 的简并度为 $1,2,3,\dots$。$n=4$ 时 Lanczos 返回什么？为什么第三个能级在格点上发生劈裂？参见 [IETL-03](../ietl03)。
2. 结合两种格点间距的结果以消除 $a^2$ 误差（Richardson 外推）。精度提高了多少位？
3. 用硬壁代替势阱：只保留圆内的格点。将 $B=0$ 的能级与贝塞尔函数的零点比较。为什么误差随 $a$ 减小得更慢？
4. 去掉势阱，并使格点在 $x$ 方向具有周期性。每个元胞的磁通为 $\alpha=Ba^2/2\pi$ 时，就得到 Hofstadter 模型。如果 $y$ 方向也是周期性的，可以使用哪些 $\alpha$ 值？
