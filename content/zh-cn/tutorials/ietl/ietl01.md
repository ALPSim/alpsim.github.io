---
title: IETL-01 幂法
math: true
toc: true
---

## 条带上的二维伊辛模型

用一个矩阵反复乘一个向量，该向量就会趋于模最大的本征值所对应的本征向量。这就是幂法，最简单的迭代本征值求解方法。我们用它来学习 IETL 的工作方式，所选的问题正适合使用幂法：经典模型的转移矩阵。

考虑伊辛模型 $E=-J\sum_{\langle ij\rangle}s_is_j$，其中 $K=J/k_BT$，条带的周长为 $L$ 个自旋（周期性），长度无限。每增加一圈自旋，配分函数就乘以转移矩阵 $T = D^{1/2}FD^{1/2}$，其中

$$
D_{ss} = e^{K\sum_i s_is_{i+1}},\qquad F_{ss'}=e^{K\sum_i s_is'_i},
$$

$s$ 和 $s'$ 是相邻两圈的 $2^L$ 个状态。它的两个最大本征值 $\Lambda_0>\Lambda_1$ 给出每个格点的自由能 $f$ 以及沿条带方向的关联长度 $\xi$：

$$
-\frac{f}{k_BT} = \frac{\ln\Lambda_0}{L},\qquad \frac1\xi=\ln\frac{\Lambda_0}{\Lambda_1}.
$$

所有矩阵元均为正，因此 $\Lambda_0$ 为正且非简并（Perron-Frobenius 定理），满足幂法的要求。

## 程序

程序为 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/ising_strip.cpp" data-filename="ising_strip.cpp" target="_blank" rel="noopener">`ising_strip.cpp`</a>。一个 IETL 程序包含四个要素。

**1. 矩阵。** IETL 从不查看矩阵元，只调用 `ietl::mult(matrix, x, y)`，它必须计算 $y=Ax$。因此矩阵可以是任意的类。我们的类并不存储 $2^L\times2^L$ 个数：$D$ 是对角的，$F$ 是 $2\times2$ 矩阵的乘积，每个自旋对应一个，因此一次乘积需要 $O(L\,2^L)$ 次运算：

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

函数 `ietl::mult` 将该类与库连接起来。它必须出现在求解器头文件**之前**，并在 `ietl/interface/eigen.h` 之后，后者使 IETL 能够对 Eigen 向量进行运算：

```cpp
// The product that the IETL solvers call. Declare it before including them.
namespace ietl {
inline void mult(TransferMatrix const& t, Vector const& x, Vector& y) { t.multiply(x, y); }
}

#include <ietl/iteration.h>
#include <ietl/power.h>
#include <ietl/vectorspace.h>
```

**2. 向量空间** `ietl::vectorspace<Vector>`，它知道维数并创建新向量。

**3. 生成器**，用于产生初始向量，可以是任何返回数值的函数对象。所有教程都使用 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/random.hpp" data-filename="random.hpp" target="_blank" rel="noopener">`random.hpp`</a> 中的生成器：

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


**4. 迭代对象**，它对步数计数并决定何时停止。`ietl::basic_iteration` 接受最大步数以及残差 $|Ax-\lambda x|$ 的相对容差。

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

务必检查 `error_code()`：如果求解器因步数用尽而放弃，它就不为零。

## 结果

在临界点 $K_c=\frac12\ln(1+\sqrt2)$：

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

第二列和第三列有十位数字一致；精确值取自 [Kaufman (1949)](https://doi.org/10.1103/PhysRev.76.1232)。最后一列体现了物理内容。共形场论预言了临界条带的自由能如何趋近无限平面的值，

$$
\frac{\ln\Lambda_0}{L} = -\frac{f_\infty}{k_BT}+\frac{\pi c}{6L^2}+\dots,
$$

其中 $c$ 是中心荷，对伊辛普适类为 $1/2$。周长为 14 个自旋的条带给出的结果精确到 $0.3\%$。

![由宽度 4 到 14 的条带得到的临界伊辛模型中心荷估计值与 1/L 平方的关系](/figs/ietl/ietl01_central_charge.png)

再来看计算代价。每一步误差缩小为原来的 $\Lambda_1/\Lambda_0=e^{-1/\xi}$，因此步数与关联长度成正比：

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

在 $T_c$ 以下，$\xi$ 随 $L$ 指数增长，因为 $\Lambda_0$ 和 $\Lambda_1$ 趋于对应两种磁化方向的简并态，幂法便不再可用。[IETL-02](../ietl02) 的 Lanczos 算法收敛快得多。

## 练习

1. $T$ 与所有自旋的翻转对易，$\Lambda_1$ 对应奇的本征向量。从偶向量出发，例如使用始终返回 1 的生成器。现在 $T=0.9\,T_c$ 需要多少步？为什么？
2. 用 `ietl::lanczos` 和迭代对象 `ietl::lanczos_iteration_nhighest` 验证 $\xi$，它们在一次运行中同时给出 $\Lambda_0$ 和 $\Lambda_1$。
3. 将沿条带方向的耦合改为 $K'\neq K$。临界线为 $\sinh 2K\,\sinh2K'=1$。上面的公式在那里仍给出 $c=1/2$ 吗？缺少了什么？
