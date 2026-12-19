---
title: IETL-08 Arnoldi
math: true
toc: true
---

## 互いに追い越せない粒子

物理に現れる行列がすべてエルミートとは限りません。$L$ サイトの環に $N$ 個の粒子を置きます。移動先のサイトが空いていれば、各粒子は速度 $p$ で右へ、速度 $q$ で左へ跳びます。配置の確率 $P$ はマスター方程式に従います。

$$
\frac{dP}{dt}=MP .
$$

$p=q$ の対称排他過程では $M$ は対称で、粒子は拡散します。$q=0$ の完全非対称排他過程（TASEP）では流れがあり、詳細釣り合いが破れ、$M$ は対称ではありません。これは交通流、RNA 上のリボソーム、成長する表面の模型です。

$M$ の固有値 0 は定常状態に属し、他の固有値の実部はすべて負です。実部が次に大きい固有値が最後まで残り、緩和率 $\Delta=-\mathrm{Re}\,\lambda_1$ を決めます。

## プログラム

Arnoldi 法は、Lanczos 法に対応する非エルミート行列のための方法です。$M$ を Krylov 空間に射影しますが、射影した行列は三重対角にならないため、すべてのベクトルを保存し、新しいベクトルを他のすべてに対して直交化する必要があります。<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/tasep.cpp" data-filename="tasep.cpp" target="_blank" rel="noopener">`tasep.cpp`</a> では次のようにします。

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

`ietl::simple_arnoldi` は**実部が最大**の固有値を求め、降順に複素数として返します。ここで必要なのはまさにこれです。実部が最小の固有値が必要な場合は $-M$ を使ってください。`arnoldi_iteration` の引数は、最大ステップ数、固有値の数、相対許容誤差、絶対許容誤差です。このソルバーはリスタートしないので、1ステップごとにベクトルを1本格納します。$L=16$ では約245本です。

固有値 0 は便利な検算になります。確率が保存するので、必ず存在しなければなりません。

## 結果

```
# p = 0.5, q = 0.5, half filling
#  L  steps  steady state  gap       exponent  1-cos(2 pi/L)
   6     12         8e-16  0.500000            0.500000
   8     35         8e-16  0.292893  1.8590    0.292893
  10     55         3e-16  0.190983  1.9164    0.190983
  12     74         2e-16  0.133975  1.9446    0.133975
  14     92         4e-15  0.099031  1.9605    0.099031
  16    113         0e+00  0.076120  1.9705    0.076120

# p = 1.0, q = 0.0, half filling
#  L  steps  steady state  gap       exponent  gap*L^(3/2)
   6     13         1e-16  0.534429            7.854467
   8     40         2e-17  0.337173  1.6011    7.629355
  10     81         2e-15  0.235678  1.6049    7.452781
  12    127         3e-15  0.176086  1.5988    7.319739
  14    179         5e-15  0.137790  1.5909    7.217859
  16    245         4e-15  0.111531  1.5834    7.137961

# exact for p = 1, q = 0, large L: gap*L^(3/2) = 6.509189
```

`exponent` の列は、隣り合うサイズを比べて $\Delta\propto L^{-z}$ から求めたものです。

![対称および完全非対称排他過程の緩和率と環の大きさの関係](/figs/ietl/ietl08_relaxation.png)

- **対称。** $\Delta=1-\cos(2\pi/L)$ は厳密で、1粒子の場合と同じであり、プログラムはこれを再現します。大きな $L$ では $\Delta\propto L^{-2}$、つまり拡散で $z=2$ です。
- **完全非対称。** 緩和率の減り方はより遅く、指数は $z=3/2$ に近づきます。これは成長する表面の Kardar-Parisi-Zhang 普遍性クラスの指数です。[Gwa and Spohn (1992)](https://doi.org/10.1103/PhysRevA.46.844) が Bethe 仮説から導きました。半充填では $\Delta L^{3/2}\to6.509$ です（[Golinelli and Mallick 2005](https://doi.org/10.1088/0305-4470/38/7/001)）。ここで得た値は $L=14$ で $7.22$、$L=16$ で $7.14$ で、$1/L$ について線形に外挿すると $6.58$ になります。

乱数もそれに伴う統計誤差もなしに、小さな行列から動的指数が得られました。

## 練習問題

1. 密度を $\rho=N/L=1/4$ に変えてください。$\lambda_1$ は複素数になります。その虚部は何を意味しますか。大きな $L$ での値 $2\pi(1-2\rho)/L$ と比べてください。
2. $q=0.4$ として2つの場合の中間を調べてください。小さな系ではどの指数が現れますか。大きな系ではどの指数が期待されますか。
3. 環を開いた鎖に置き換え、粒子が左端から速度 $\alpha$ で入り、右端から速度 $\beta$ で出るようにしてください。このとき定常状態に相転移があります。緩和率は $\alpha=\beta=1$ では $L$ にどう依存しますか。$\alpha=1$、$\beta=1/4$ ではどうですか。
