---
title: IETL-04 本征向量
math: true
toc: true
---

## 海森堡链的自旋关联

要了解 [IETL-02](../ietl02) 的海森堡链中自旋如何排列，我们需要基态向量 $\psi$，由它计算关联函数和结构因子

$$
C(r)=\frac1L\sum_i\langle S^z_iS^z_{i+r}\rangle,\qquad
S(q)=\sum_r e^{iqr}\,C(r).
$$

## 程序

Lanczos 不存储递推过程中的向量，因此不能直接返回本征向量。它会再次运行递推，并在过程中对向量求和。<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/correlations.cpp" data-filename="correlations.cpp" target="_blank" rel="noopener">`correlations.cpp`</a> 中的调用为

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

- 前两个参数给出需要本征向量的本征值范围。请先复制这些本征值：该调用会改变求解器。
- 第三个参数接收向量。
- `info` 报告每个向量的残差 $|H\psi-E\psi|$ 以及计算是否成功。
- `gen` 必须产生与 `calculate_eigenvalues` 中**相同的初始向量**。我们在两次调用中传入同一生成器的副本。

在 $S^z$ 表象中对角的测量量是以 $\psi_k^2$ 为权重的平均值。对基矢循环一次即可得到所有距离的关联：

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

## 结果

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

前两行是检验。残差很小，并且可以由态重新得到能量：基态是单态，因此 $\langle\mathbf S_i\cdot\mathbf S_{i+1}\rangle=3C(1)$，它必须等于 $E_0/L$。结果全部九位数字都一致。这样的检验不花什么代价；每当计算一个可观测量时，都应加上一个。

![20 个格点的海森堡链的自旋关联与结构因子](/figs/ietl/ietl04_correlations.png)

关联的符号交替变化：相邻自旋倾向于指向相反方向。关联衰减缓慢，在无限长链中为

$$
C(r)\propto(-1)^r\,\frac{\sqrt{\ln r}}{r},
$$

没有长程序。结构因子在 $q=\pi$ 处有峰，峰高随链长增大，但仅按 $(\ln L)^{3/2}$ 增长；若有长程序，则会按 $L$ 增长。由于总 $S^z$ 为零，$S(0)=0$。

## 练习

1. 计算 $L=8,\dots,20$ 的 $S(\pi)$，分别对 $(\ln L)^{3/2}$ 和 $L$ 作图。
2. 计算 $\langle S^+_iS^-_{i+r}\rangle$。该算符不是对角的，因此需要找到翻转后状态的位置。旋转对称性将结果与 $C(r)$ 联系起来：是什么关系？
3. 将另一个种子的生成器传给 `eigenvectors`。`info` 给出什么？
