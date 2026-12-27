---
title: IETL-03 鬼能级与简并能级
math: true
toc: true
---

## 数错能级的两种方式

Lanczos 给出的能量是可靠的，但能级的*数目*需要小心，问题来自两个相反的方向：

- **鬼能级。** 在精确运算中，Lanczos 向量彼此正交。由于舍入误差，当某个能级收敛时它们就会失去正交性，求解器会再次找到该能级。它的副本出现在 $T$ 的谱中。
- **简并能级。** 在精确运算中，一个初始向量只包含简并能级各个态的一种组合。无论简并度多大，Lanczos 只找到该能级一次。

两者在物理上都很重要：简并意味着对称性，而鬼能级看起来与简并完全一样。程序 <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/ghosts.cpp" data-filename="ghosts.cpp" target="_blank" rel="noopener">`ghosts.cpp`</a> 以 [IETL-02](../ietl02) 的海森堡链为例，在 $L=12$ 时展示了这两种情形。

## 鬼能级

`ietl::fixed_lanczos_iteration` 运行固定的步数，不管哪些能级已经收敛。`eigenvalues(false)` 和 `multiplicities(false)` 返回 $T$ 的互不相同的本征值（包括所有鬼能级）以及每个本征值出现的次数：

```cpp
// Run a fixed number of steps and count the copies of the lowest levels in T.
std::printf("\n# steps   E0             copies   E1             copies   all levels  without ghosts\n");
for (unsigned steps : {20, 40, 80, 160, 320, 640}) {
    ietl::lanczos<HeisenbergChain, Space> solver(h, space);
    ietl::fixed_lanczos_iteration<double> iter(steps);
    solver.calculate_eigenvalues(iter, gen);
    const auto& levels = solver.eigenvalues(false); // false: keep the ghosts
    const auto& copies = solver.multiplicities(false);
    std::printf("%7u  %.9f  %6d   %.9f  %6d   %10zu  %14zu\n", steps, levels[0], copies[0],
                levels[1], copies[1], levels.size(), solver.eigenvalues(true).size());
}
```

```
# steps   E0             copies   E1             copies   all levels  without ghosts
     20  -5.387335793       1   -4.995071470       1           20              20
     40  -5.387390917       1   -5.031543404       1           40              40
     80  -5.387390917       2   -5.031543404       1           79              78
    160  -5.387390917       4   -5.031543404       3          149             143
    320  -5.387390917       7   -5.387379604       0          264             247
    640  -5.387390917      15   -5.256014383       0          438             390
```

基态在 40 步内收敛。80 步后有两个副本，640 步后有十五个：大约每 40 步出现一个新副本，这正是从头开始收敛所需的步数。这一切都不影响能量的正确性。副本的确切数目取决于舍入误差，在您的计算机上可能有所不同。

有时可以在表中看到一个正在产生的鬼能级，例如这里 320 步的那一行。第二个能级 $-5.387379604$ 不是 $H$ 的本征值：它是基态的第八个副本，正在向下收敛。它的数值同样取决于舍入误差，在您的计算机上它可能出现在另一行，也可能不出现。IETL 用 Cullum 和 Willoughby 的判据识别它：删去 $T$ 的第一行和第一列，再次对角化。如果 $T$ 的某个本征值只出现一次而且保持不变，它就不依赖于初始向量，因而是虚假的。IETL 将其重数标记为 0，并将其从 `eigenvalues()` 中去除，该函数默认剔除鬼能级。

因此请使用 `eigenvalues()`，并且不要把 `multiplicities()` 当作简并度：它统计的是副本数。

## 简并能级

带状 Lanczos 算法同时从 $p$ 个向量出发，对每个能级最多找到 $p$ 个态。它的迭代对象有更多参数：

```cpp
// Copies of the lowest n distinct levels in the T matrix of band Lanczos
std::vector<int> band_lanczos(HeisenbergChain const& h, unsigned n, unsigned& steps)
{
    Space space(h.dimension());
    ietl::bandlanczos<HeisenbergChain, Space> solver(h, space, 3); // three start vectors
    ietl::bandlanczos_iteration_nlowest<double> iter(
        1000,  // largest number of steps
        1e-8,  // deflation: drop a start vector below this norm
        1e-10, // convergence
        1e-10, // two levels closer than this are copies
        true,  // discard ghosts
        n);    // number of distinct levels
    solver.calculate_eigenvalues(iter, Random());
    steps = iter.iterations();
    return solver.multiplicities();
}
```

我们先要求五个能级，再要求十个。各列依次为 Lanczos 能量，以及带状 Lanczos 在两次运行中找到的副本数：

```
# copies in band Lanczos with three start vectors, after 169 and 255 steps
 0  -5.387390917  1  2
 1  -5.031543404  1  2
 2  -4.777389334  1  2
 3  -4.569374411  2  4
 4  -4.297688547  2  2
 5  -4.070529326  -  1
 6  -4.000600430  -  2
 7  -3.944334244  -  2
 8  -3.874179328  -  2
 9  -3.791446752  -  2
```

能级 3 和 4 是二重简并的。它们是动量为 $+k$ 和 $-k$ 的态，由于从两端看这条链完全相同，它们的能量相等。单靠 Lanczos 看不出这一点。

但请看步数更多的第二次运行。基态是唯一的，却被找到了两次，能级 3 则被找到了四次（步数和多余副本的数目在您的计算机上可能有所不同）。这又是鬼能级：带状 Lanczos 会剔除未收敛的鬼能级，但无法区分已收敛能级的副本和真正的另一个态。有两条经验可以帮助判断：

1. 不要要求超出需要的能级数。能级收敛之后继续运行，就会出现多余的副本。
2. 用不同的能级数或初始向量数重复运行，并以最小的副本数为准：鬼能级只会增加副本。初始向量数至少应等于预期的简并度，否则可能漏掉某些态。

最可靠的方法是利用对称性：在动量固定的子空间中，这两个态不会同时出现。`sparsediag` 可以做到这一点，参见 [ED-03](../../ed/ed03)。

## 练习

1. 用 $p=1$、2 和 4 个初始向量运行带状 Lanczos。$p=1$ 能找到哪些简并？
2. 能级 $-5.031543404$ 是三重态中 $S^z=0$ 的态。为什么它在这里只出现一次？另外两个态在哪些子空间中？
3. 在 $J_2=1/2$ 时，具有次近邻耦合的链有两个严格的基态。把它们都找出来。
