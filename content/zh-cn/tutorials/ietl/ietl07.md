---
title: IETL-07 Jacobi-Davidson
math: true
toc: true
---

## Mott 绝缘体

链上的玻色子，跃迁为 $t=1$，排斥作用为 $U$，

$$
H=-t\sum_i\left(b_i^\dagger b_{i+1}+b_{i+1}^\dagger b_i\right)+\frac U2\sum_i n_i(n_i-1),
$$

在每个格点一个玻色子且 $U$ 很大时形成 Mott 绝缘体：每个玻色子都停留在自己的格点上，激发需要约 $U$ 的能量。矩阵由对角元主导。在开始计算之前我们就已经对解有很多了解，而 Jacobi-Davidson 算法可以利用这些知识。

与 Lanczos 一样，它在一个每步增大的小空间中对角化 $H$，但选择新向量 $z$ 的方式不同：$z$ 是对能量为 $\theta$ 的当前近似 $u$ 的修正，由下列方程得到

$$
(1-uu^\dagger)(H-\theta)(1-uu^\dagger)\,z=-(H-\theta)u .
$$

该方程只需粗略求解，用线性求解器走几步即可。**预条件子**是 $H-\theta$ 的一个易于计算的近似逆，它使这些步骤更加有效。

## 程序

程序为 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/bose_hubbard.cpp" data-filename="bose_hubbard.cpp" target="_blank" rel="noopener">`bose_hubbard.cpp`</a>，计算两端开放的七个格点上的七个玻色子（1716 个状态）。我们取对角部分的逆作为预条件子。与矩阵一样，IETL 通过 `ietl::mult` 来应用它：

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

下面的调用要求两个能级，每次修正使用五步 GMRES：

```cpp
ietl::jd<BoseHubbard, Space> jd(h, space);
ietl::jd_iteration<double> jd_iter(500);
DiagonalPreconditioner preconditioner(h, -1.);
jd.eigensystem(jd_iter, start, 2, preconditioner, ietl::ietl_gmres(5));
```

`ietl::jd_iteration<double>(500)` 允许 500 步；更多参数可设置空间的大小和容差。与 Lanczos 不同，`jd` 在不收敛时抛出异常。

## 初始向量与搜索空间

`start` 不是随机向量。它是每个格点一个玻色子的 Mott 态，加上 $1\%$ 的噪声，使激发态也包含在内：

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

如果只求基态，好的初始向量可以节省计算量：在 $U=40$ 并使用预条件子时，它需要 24 次矩阵与向量乘积，而从随机向量出发约需 38 次。求两个能级时则没有差别。

随机初始向量需要注意的是另一个问题。它的能量位于谱的中部，而精确计算的修正会导向最接近当前 $\theta$ 的能级，这时就是某个激发能级。因此 IETL 开始时与 Lanczos 类似：它直接加入残差 $(H-\theta)u$，直到空间达到其最小尺寸（默认为 10 个向量），此后才求解修正方程。使用这一默认值时，对下表中的每个 $U$，`jd` 从 40 个随机初始向量出发，每次都找到了两个能级。

{{< callout type="warning" >}}
请让搜索空间的最小尺寸，即 `jd_iteration` 的第二个参数，保持在默认值 10 附近。若取 3 个向量，在使用预条件子且 $U=80$ 时，`jd` 在 40 次随机初始向量的运行中有 23 次漏掉基态而返回激发能级，且不报错。请像程序中那样，在小系统上与 Lanczos 比较。
{{< /callout >}}

## 结果

```
# ground state and gap: matrix-vector products
#  U/t  E0             gap         Lanczos  JD  JD+preconditioner
    10  -2.362682844  6.002505      208   258   109
    20  -1.195458225  15.509914      266   343   123
    40  -0.599436191  35.284782      314   435   137
    80  -0.299929647  75.178147      353   513   173
```

三种方法得到的能量一致，并且在 $U$ 很大时与二阶微扰论的 $E_0\approx-4(L-1)t^2/U$ 相符。能隙趋近 $U$，但因多余玻色子和空穴的动能而减小。

最后三列是矩阵与向量乘积的次数，对于大问题它决定了计算代价。使用预条件子时，Jacobi-Davidson 所需的次数约为 Lanczos 的一半，并且同时给出本征向量。不用预条件子时，它需要的次数比 Lanczos 多。它还必须存储最多 20 个基向量及其与 $H$ 的乘积，而 Lanczos 只存储少数几个向量。因此，如果没有好的预条件子，求矩阵的最低能级请使用 Lanczos。这些次数在您的计算机上可能略有不同。

## 谱内部的能级

当 $U\gg t$ 时，谱由位于 $U,2U,\dots$ 附近的能带组成，分别对应一对、两对以及更多对多余玻色子与空穴。`eigensystem_harmonic` 可以在谱的任何位置找到紧邻目标能量上方的能级。我们将目标放在 $U/2$ 和 $3U/2$ 处的能隙中：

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

第一行是第一个能带的下边缘。其第一个能级等于 $E_0$ 加上前表中的能隙 $35.2848$。第二行是第二个能带的边缘；Lanczos 必须先使其下方的 43 个能级收敛。

谱内部的能级比边缘的能级更难求。请较精确地求解修正方程（这里用 30 步），并将目标放在能隙中。如果目标离某个能级非常近，可能会漏掉下一个能级；当无法精确计算某个能级时，`jd` 会抛出异常。

## 练习

1. 在使用预条件子的计算中，用 `gen` 代替 `start`，并把 `jd_iter(500)` 改为 `jd_iter(500, 3, 20)`，即最小搜索空间为 3 个向量。对哪些 $U$，`jd` 会漏掉基态？请尝试几个不同的种子，如 `Random(2)` 等。它与 GMRES 步数有什么关系？
2. 对 $L=5,6,7$，让 $U$ 从 2 变到 20。在无限系统中能隙会闭合吗？到超流相的转变位于 $U/t\approx3.3$。
3. 将目标放在第一个能带上方的能隙中，求出该能带的上边缘。提示：使用 $-H$ 的能级。
