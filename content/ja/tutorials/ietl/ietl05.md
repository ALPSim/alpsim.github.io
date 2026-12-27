---
title: IETL-05 複素行列
math: true
toc: true
---

## 量子ドット内の電子

IETL で扱えるのはスピンや実数だけではありません。調和ポテンシャルと、面に垂直な磁場 $B$ の中にある2次元電子のシュレーディンガー方程式を解きます。

$$
H=\frac12\left(\mathbf p+\mathbf A\right)^2+\frac12\left(x^2+y^2\right),
$$

単位系は $\hbar=m=e=\omega_0=1$ とします。これは量子ドットの標準的な模型です。Fock (1928) と Darwin (1931) がその準位を求めました。

$$
E_{n,l}=(2n+|l|+1)\sqrt{1+\frac{B^2}4}-\frac{lB}2,\qquad n=0,1,\dots,\quad l=0,\pm1,\dots
$$

平面を間隔 $a$ の格子に置き換えます。運動エネルギーは隣り合う格子点間のホッピング $t=1/2a^2$ になります。ゲージ $\mathbf A=(-By,0)$ では、磁場によって $x$ 方向のホッピングに位相 $e^{-iBya}$ が掛かります（Peierls 置換）。行列は複素エルミート行列で、各行の非ゼロ要素は最大5個です。

## プログラム

プログラムは <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/fock_darwin.cpp" data-filename="fock_darwin.cpp" target="_blank" rel="noopener">`fock_darwin.cpp`</a> です。複素数を使うために変わるのは3点です。まずベクトルの型、

```cpp
using Scalar = std::complex<double>;
using Vector = Eigen::VectorXcd; // elements of type Scalar
```

次に積で、ホッピングの2つの向きは互いに複素共役な位相を持ちます。

```cpp
void multiply(Vector const& x, Vector& y) const
{
    y.resize(x.size());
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

そして複素数を返す生成器です。固有値と許容誤差は実数のままです。

```cpp
// random numbers for complex vectors
struct ComplexGenerator {
    Random gen;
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

反復オブジェクトも新しいものです。`lanczos_iteration_nlowest` は準位が収束したかを調べるために毎ステップ $T$ を対角化します。数百ステップを超えると、この非常に疎な行列の積よりも時間がかかります。`lanczos_nlowest_better` は `check_each` ステップごとにしか判定しません。ここではこれによりプログラムが10倍以上速くなります。

## 結果

```
# grid 63 x 63: lowest levels, exact levels in the second line
#   B  steps  E
  0.5    240  1.02815  1.80608  2.30128  2.58322
              1.03078  1.81155  2.31155  2.59233
  1.0    220  1.11408  1.73009  2.34583  2.71829
              1.11803  1.73607  2.35410  2.73607
  1.5    240  1.24366  1.74215  2.24055  2.73886
              1.25000  1.75000  2.25000  2.75000
  2.0    220  1.40435  1.81742  2.23046  2.64346
              1.41421  1.82843  2.24264  2.65685
  2.5    220  1.58624  1.93614  2.28602  2.63589
              1.60078  1.95156  2.30234  2.65312
  3.0    320  1.78241  2.08449  2.38657  2.68864
              1.80278  2.10555  2.40833  2.71110
```

![Fock-Darwin 準位：厳密な曲線と格子上で計算した準位](/figs/ietl/ietl05_fock_darwin.png)

計算した準位は厳密値よりわずかに低くなっています。これは $10^{-12}$ まで収束しているソルバーの誤差ではなく、格子による誤差です。

```
# B = 1: grid error of the ground state
#  N  spacing  steps  error
  15  0.7500      80  0.063912
  31  0.3750     100  0.015845
  63  0.1875     160  0.003956
 127  0.0938     280  0.000989
```

間隔を半分にすると、2次精度の差分公式から期待されるとおり誤差は4分の1になります。ステップ数も最大で2倍に増えます。ステップ数は、スペクトルの幅（ここでは $\approx4/a^2$）と準位間隔の比の平方根に従って増えるからです。ソルバーにより多くの桁を求める前に、どの誤差が支配的かを把握してください。ステップ数は、お使いの計算機では少し異なることがあります。

強磁場では、$n=0$ の準位 $l=0,1,2,\dots$ が $E\approx B/2$ に集まり、最低ランダウ準位を形成します。

## 練習問題

1. $B=0$ としてください。2次元調和振動子の準位 $1,2,3,\dots$ の縮退度は $1,2,3,\dots$ です。$n=4$ のとき Lanczos 法は何を返しますか。格子上で3番目の準位が分裂するのはなぜですか。[IETL-03](../ietl03) を参照してください。
2. 2種類の格子の結果を組み合わせて $a^2$ の誤差を消してください（Richardson 外挿）。精度は何桁上がりますか。
3. 調和ポテンシャルを硬い壁に置き換え、円の内側の格子点だけを残してください。$B=0$ の準位をベッセル関数の零点と比べてください。$a$ に対する誤差の減り方が遅くなるのはなぜですか。
4. ポテンシャルを取り除き、格子を $x$ 方向に周期的にしてください。各プラケットを貫く磁束を $\alpha=Ba^2/2\pi$ とすると、Hofstadter 模型になります。$y$ 方向も周期的にする場合、使える $\alpha$ の値はどれですか。
