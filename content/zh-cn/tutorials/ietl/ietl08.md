---
title: IETL-08 Arnoldi
math: true
toc: true
---

## 不能相互越过的粒子

物理中的矩阵并不都是厄米的。将 $N$ 个粒子放在有 $L$ 个格点的环上。如果目标格点为空，每个粒子以速率 $p$ 向右跳、以速率 $q$ 向左跳。各构型的概率 $P$ 满足主方程

$$
\frac{dP}{dt}=MP .
$$

当 $p=q$ 时为对称排斥过程，$M$ 是对称的，粒子作扩散运动。当 $q=0$ 时为完全非对称排斥过程（TASEP），存在流，细致平衡被破坏，$M$ 不对称。它是交通、RNA 上的核糖体以及表面生长的模型。

$M$ 的本征值 0 对应稳态；其余本征值的实部均为负。实部次大的本征值衰减最慢，决定了弛豫速率 $\Delta=-\mathrm{Re}\,\lambda_1$。

## 程序

Arnoldi 算法是 Lanczos 算法在非厄米矩阵情形下的对应。它将 $M$ 投影到 Krylov 空间上，但投影后的矩阵不再是三对角的，因此必须保存所有向量，并将每个新向量与所有其他向量正交化。在 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/tasep.cpp" data-filename="tasep.cpp" target="_blank" rel="noopener">`tasep.cpp`</a> 中：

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

`ietl::simple_arnoldi` 求出**实部最大**的本征值，按降序以复数形式返回。这正是我们这里所需要的；若要求实部最小的本征值，请使用 $-M$。`arnoldi_iteration` 的参数依次为最大步数、本征值个数以及相对和绝对容差。该求解器不重启，因此每一步存储一个向量：$L=16$ 时约为 245 个。

本征值 0 是一个有用的检验：由于概率守恒，它必定存在。

## 结果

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

`exponent` 一列通过比较相邻尺寸得到，$\Delta\propto L^{-z}$。

![对称与完全非对称排斥过程的弛豫速率与环的大小的关系](/figs/ietl/ietl08_relaxation.png)

- **对称。** $\Delta=1-\cos(2\pi/L)$ 是精确的，与单个粒子的结果相同，程序重现了它。对于大的 $L$，$\Delta\propto L^{-2}$：扩散，$z=2$。
- **完全非对称。** 弛豫速率减小得更慢，指数趋近 $z=3/2$，即表面生长的 Kardar-Parisi-Zhang 普适类的指数。[Gwa and Spohn (1992)](https://doi.org/10.1103/PhysRevA.46.844) 由 Bethe 拟设得到了它。在半满时 $\Delta L^{3/2}\to6.509$（[Golinelli and Mallick 2005](https://doi.org/10.1088/0305-4470/38/7/001)）。我们的值在 $L=14$ 时为 $7.22$，在 $L=16$ 时为 $7.14$，按 $1/L$ 线性外推得到 $6.58$。

我们由小矩阵得到了动力学指数，没有使用随机数，也就没有统计误差。

## 练习

1. 将密度改为 $\rho=N/L=1/4$。现在 $\lambda_1$ 是复数。它的虚部有什么含义？将其与大 $L$ 时的值 $2\pi(1-2\rho)/L$ 比较。
2. 取 $q=0.4$，介于两种情形之间。小系统显示出哪个指数？对于大系统，您预期是哪一个？
3. 用开放链代替环，粒子以速率 $\alpha$ 从左端进入，以速率 $\beta$ 从右端离开。此时稳态存在相变。在 $\alpha=\beta=1$ 时弛豫速率如何依赖于 $L$？在 $\alpha=1$、$\beta=1/4$ 时又如何？
