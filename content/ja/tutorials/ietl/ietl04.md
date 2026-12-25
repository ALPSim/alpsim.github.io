---
title: IETL-04 固有ベクトル
math: true
toc: true
---

## ハイゼンベルク鎖のスピン相関

[IETL-02](../ietl02) のハイゼンベルク鎖でスピンがどのように並んでいるかを知るには、基底状態ベクトル $\psi$ が必要です。そこから相関関数と構造因子を計算します。

$$
C(r)=\frac1L\sum_i\langle S^z_iS^z_{i+r}\rangle,\qquad
S(q)=\sum_r e^{iqr}\,C(r).
$$

## プログラム

Lanczos 法は漸化式のベクトルを保存しないので、固有ベクトルをすぐに返すことはできません。漸化式をもう一度実行し、その途中でベクトルを足し合わせます。<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/correlations.cpp" data-filename="correlations.cpp" target="_blank" rel="noopener">`correlations.cpp`</a> での呼び出しは次のとおりです。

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

- 最初の2つの引数は、固有ベクトルを求める固有値の範囲です。この呼び出しはソルバーを変更するので、先に固有値をコピーしてください。
- 3番目の引数はベクトルを受け取ります。
- `info` は各ベクトルの残差 $|H\psi-E\psi|$ と、計算が成功したかどうかを報告します。
- `gen` は `calculate_eigenvalues` のときと**同じ初期ベクトル**を作らなければなりません。ここでは両方の呼び出しに同じ生成器のコピーを渡しています。

$S^z$ について対角な測定量は、重み $\psi_k^2$ による平均です。基底についてのループ1回で、すべての距離の相関が得られます。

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

## 結果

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

最初の2行は検算です。残差は小さく、状態からエネルギーが再現されます。基底状態は一重項なので $\langle\mathbf S_i\cdot\mathbf S_{i+1}\rangle=3C(1)$ であり、これは $E_0/L$ に等しいはずです。実際に9桁すべてが一致します。このような検算には手間がかかりません。観測量を計算するときには必ず加えてください。

![20サイトのハイゼンベルク鎖のスピン相関と構造因子](/figs/ietl/ietl04_correlations.png)

相関の符号は交互に変わり、隣り合うスピンは逆向きになる傾向があります。相関はゆっくり減衰し、無限に長い鎖では

$$
C(r)\propto(-1)^r\,\frac{\sqrt{\ln r}}{r},
$$

となって、長距離秩序はありません。構造因子は $q=\pi$ にピークを持ちます。ピークは鎖の長さとともに高くなりますが、$(\ln L)^{3/2}$ でしか増えません。長距離秩序があれば $L$ に比例して増えます。全 $S^z$ がゼロなので $S(0)=0$ です。

## 練習問題

1. $L=8,\dots,20$ について $S(\pi)$ を計算し、$(\ln L)^{3/2}$ と $L$ のそれぞれに対してプロットしてください。
2. $\langle S^+_iS^-_{i+r}\rangle$ を計算してください。この演算子は対角ではないので、反転後の状態の位置を求める必要があります。回転対称性によって結果は $C(r)$ と関係づけられます。どのような関係ですか。
3. シードの異なる生成器を `eigenvectors` に渡してください。`info` は何を示しますか。
