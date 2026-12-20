---
title: IETL-01 べき乗法
math: true
toc: true
---

## 帯状格子上の2次元イジング模型

ベクトルに行列を繰り返し掛けると、絶対値が最大の固有値に対応する固有ベクトルに近づきます。これがべき乗法で、最も簡単な反復固有値解法です。ここでは、べき乗法が自然に使える問題である古典模型の転送行列を題材に、IETL の仕組みを学びます。

イジング模型 $E=-J\sum_{\langle ij\rangle}s_is_j$（$K=J/k_BT$）を、周囲が $L$ スピン（周期的）で無限に長い帯の上で考えます。スピンの輪を1つ加えるごとに、分配関数には転送行列 $T = D^{1/2}FD^{1/2}$ が掛かります。ここで

$$
D_{ss} = e^{K\sum_i s_is_{i+1}},\qquad F_{ss'}=e^{K\sum_i s_is'_i},
$$

$s$ と $s'$ は隣り合う輪の $2^L$ 個の状態です。最大の2つの固有値 $\Lambda_0>\Lambda_1$ から、サイトあたりの自由エネルギー $f$ と帯に沿った相関長 $\xi$ が得られます。

$$
-\frac{f}{k_BT} = \frac{\ln\Lambda_0}{L},\qquad \frac1\xi=\ln\frac{\Lambda_0}{\Lambda_1}.
$$

行列要素はすべて正なので、$\Lambda_0$ は正で縮退がなく（Perron-Frobenius の定理）、べき乗法の条件を満たします。

## プログラム

プログラムは <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/ising_strip.cpp" data-filename="ising_strip.cpp" target="_blank" rel="noopener">`ising_strip.cpp`</a> です。IETL のプログラムには4つの要素があります。

**1. 行列。** IETL は行列要素を直接見ることはなく、$y=Ax$ を計算する `ietl::mult(matrix, x, y)` を呼ぶだけです。したがって行列はどのようなクラスでもかまいません。ここでは $2^L\times2^L$ 個の数を格納しません。$D$ は対角で、$F$ はスピンごとの $2\times2$ 行列の積なので、1回の積は $O(L\,2^L)$ の演算で済みます。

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

関数 `ietl::mult` がこのクラスをライブラリにつなぎます。この関数は、Eigen ベクトルの演算を IETL に与える `ietl/interface/eigen.h` の後、ソルバーのヘッダーの**前**に置く必要があります。

```cpp
// The product that the IETL solvers call. Declare it before including them.
namespace ietl {
inline void mult(TransferMatrix const& t, Vector const& x, Vector& y) { t.multiply(x, y); }
}

#include <ietl/iteration.h>
#include <ietl/power.h>
#include <ietl/vectorspace.h>
```

**2. ベクトル空間** `ietl::vectorspace<Vector>`。次元を保持し、新しいベクトルを作ります。

**3. 生成器。** 初期ベクトルを作るためのもので、数を返す関数オブジェクトなら何でもかまいません。すべてのチュートリアルで <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/random.hpp" data-filename="random.hpp" target="_blank" rel="noopener">`random.hpp`</a> の生成器を使います。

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


**4. 反復オブジェクト。** ステップ数を数え、いつ止めるかを決めます。`ietl::basic_iteration` は最大ステップ数と、残差 $|Ax-\lambda x|$ の相対許容誤差を受け取ります。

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

必ず `error_code()` を確認してください。ステップ数を使い切ってソルバーがあきらめた場合、ゼロ以外になります。

## 結果

臨界点 $K_c=\frac12\ln(1+\sqrt2)$ での結果は次のとおりです。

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

2列目と3列目は10桁まで一致します。厳密値は [Kaufman (1949)](https://doi.org/10.1103/PhysRev.76.1232) によるものです。最後の列には物理が現れています。共形場理論は、臨界状態にある帯の自由エネルギーが無限平面の値にどう近づくかを予言します。

$$
\frac{\ln\Lambda_0}{L} = -\frac{f_\infty}{k_BT}+\frac{\pi c}{6L^2}+\dots,
$$

ここで $c$ は中心電荷で、イジング普遍性クラスでは $1/2$ です。周囲14スピンの帯で、$0.3\%$ の精度で得られます。

![幅4から14の帯から求めた臨界イジング模型の中心電荷の推定値と1/Lの2乗の関係](/figs/ietl/ietl01_central_charge.png)

次に計算コストです。1ステップごとに誤差は $\Lambda_1/\Lambda_0=e^{-1/\xi}$ 倍になるので、ステップ数は相関長に比例します。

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

$T_c$ より下では、$\Lambda_0$ と $\Lambda_1$ が2つの磁化方向に対応する縮退した状態に近づくため、$\xi$ は $L$ とともに指数関数的に増大し、べき乗法は役に立たなくなります。[IETL-02](../ietl02) の Lanczos 法ははるかに速く収束します。

## 練習問題

1. $T$ は全スピンの反転と可換で、$\Lambda_1$ は奇の固有ベクトルに属します。常に 1 を返す生成器などを使って、偶のベクトルから始めてください。$T=0.9\,T_c$ では何ステップかかりますか。それはなぜですか。
2. `ietl::lanczos` と反復オブジェクト `ietl::lanczos_iteration_nhighest` を使うと、1回の計算で $\Lambda_0$ と $\Lambda_1$ が得られます。これで $\xi$ を確かめてください。
3. 帯に沿った結合を $K'\neq K$ に変えてください。臨界線は $\sinh 2K\,\sinh2K'=1$ です。上の式はそこでも $c=1/2$ を与えますか。何が足りないのでしょうか。
