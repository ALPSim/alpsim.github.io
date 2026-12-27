---
title: IETL-06 逆反復法
math: true
toc: true
---

## アンダーソン模型の局在状態

Lanczos 法はスペクトルの端を求めますが、スペクトルの中央が問題になることもあります。乱れた鎖の中の電子、

$$
H=\sum_i\varepsilon_i|i\rangle\langle i|-\sum_i\left(|i\rangle\langle i+1|+|i+1\rangle\langle i|\right),\qquad
\varepsilon_i\in[-W/2,W/2],
$$

には局在状態しかありません（[Anderson 1958](https://doi.org/10.1103/PhysRev.109.1492)）。あるエネルギー $E$ で、その広がりはどれくらいでしょうか。

**逆反復法**がこれに答えます。$\sigma$ に最も近い $H$ の固有値 $E_n$ は、$(H-\sigma)^{-1}$ の絶対値最大の固有値 $1/(E_n-\sigma)$ を与え、これはべき乗法で求められます。各ステップで連立一次方程式 $(H-\sigma)y=v$ を解きます。**Rayleigh 商反復法**はさらに進んで、ステップごとに $\sigma$ をその時点での最良の推定値 $\langle v|H|v\rangle$ に置き換えます。解の近くでは、正しい桁数が1ステップごとに3倍になります。

## プログラム

<a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/anderson.cpp" data-filename="anderson.cpp" target="_blank" rel="noopener">`anderson.cpp`</a> では、`ietl::inverse` と `ietl::rayleigh` に、関数オブジェクト `solver(matrix, sigma, v, y)` の形で線形ソルバーを渡します。自分の行列に最適なソルバーを使えることが、これらの方法の強みです。この鎖は三重対角なので、ガウスの消去法は $O(L)$ の演算で済みます（プログラム中の `TridiagonalSolver`）。

このような構造のない行列のために、IETL には反復線形ソルバーがあります。正定値行列には `ietl_cg`、それ以外には `ietl_gmres` と `ietl_bicgstabl` を使います。$\sigma$ がスペクトルより下にあれば $H-\sigma$ は正定値なので、共役勾配法で基底状態が得られます。

```cpp
// The same with conjugate gradients, for sigma below the spectrum
struct CgSolver {
    void operator()(AndersonChain const& h, double sigma, Vector const& v, Vector& y) const
    {
        const Shifted m{h, sigma};
        y = ietl::ietl_cg(10000)(m, v, v, 1e-12);
        Vector r;
        ietl::mult(m, y, r);
        if ((r - v).norm() > 1e-10)
            throw std::runtime_error("the conjugate gradient solver did not converge");
    }
};
```

`ietl_cg` は失敗を報告しないので、解を確認しています。ソルバーが投げた例外は反復を終わらせ、プログラムに届きます。

## 結果

```
# L = 1000, W = 2
# method               target    energy          residual  steps
inverse, elimination   1.0000  +0.9978077035  1e-13     50
inverse, CG           -3.1000  -2.6496727799  4e-11    258
Rayleigh quotient        none  -1.4762387124  2e-16      4
```

- 1行目は $E=1$ に最も近い状態で、スペクトルの中央にあります。
- 2行目はこの鎖の基底状態です。258ステップかかったことは逆反復法の弱点を示しています。1ステップごとに誤差は $|E_0-\sigma|/|E_1-\sigma|$ 倍になりますが、$\sigma=-3.1$ はどちらの準位からも遠いため、この比は1に近くなります。
- Rayleigh 商反復法は4ステップで収束しますが、収束先は*どれか*の状態です。目標を指定することはできません。

2つの方法は互いに補い合います。逆反復法を数ステップ行ってベクトルを $E$ の近くに移し、その後 Rayleigh 商反復法で速く収束させます。ベクトルを受け渡すには、その要素を順に返す生成器を使います。

```cpp
// A generator that returns the elements of a vector: starts a solver from it
struct StartFrom {
    Vector const& v;
    int i;
    double operator()() { return v[i++]; }
};

// An eigenstate close to the energy E: a few steps of inverse iteration to get into
// its neighborhood, then Rayleigh quotient iteration to converge fast.
Vector state_near(AndersonChain const& h, double E, ietl::vectorspace<Vector> const& space)
{
    Random gen(0); // the chains use the seeds 1, 2, ...
    ietl::basic_iteration<double> few(5);
    const Vector v = ietl::inverse(h, gen, TridiagonalSolver(), few, E, space).second;

    StartFrom start{v, 0};
    TridiagonalSolver solver;
    ietl::basic_iteration<double> iter(100, 0., 1e-20);
    const Vector psi = ietl::rayleigh(h, start, solver, iter, space).second;
    if (iter.error_code() != 0)
        throw std::runtime_error("Rayleigh iteration did not converge");
    return psi;
}
```

$E$ に*最も近い*状態であることにはこだわりません。そのほうが方法は頑健になります。鎖によっては $E$ の両側のほぼ同じ距離に2つの準位があり、逆反復法だけではほとんど収束しないからです。

この方法で、各 $W$ について500本の鎖をとり、$E=1$ 付近の状態が占めるサイト数、すなわち参加数 $P=1/\sum_i\psi_i^4$ を測ります。

```
# E = 1, L = 4000, average over 500 chains
#  W      P    error     xi   P/xi
 0.5   303.1    5.6   288.0  1.05
 0.7   166.9    3.0   146.9  1.14
 1.0    80.3    1.5    72.0  1.12
 1.4    41.8    0.8    36.7  1.14
 2.0    21.9    0.4    18.0  1.22
```

乱れが弱い場合、摂動論は局在長 $\xi=24(4-E^2)/W^2$ を与え、状態は $e^{-|i-i_0|/\xi}$ で減衰します。$P$ はこれに従います。$P$ が14分の1になる間、$P/\xi$ は $1.05$ から $1.22$ の間にとどまります。弱い乱れでもすべての状態が局在し、その広がりは $W^{-2}$ で発散します。

## 練習問題

1. $W=1$ の状態を1つ選び、$|\psi_i|$ を対数目盛で表示してください。減衰は指数関数的ですか。揺らぎはどれくらいですか。
2. $E=0$ で $P$ を測ってください。公式は $\xi=96/W^2$ を与えますが、この摂動論はバンド中央で破綻するため、正しい値は約 $105/W^2$ です（[Kappus and Wegner 1981](https://doi.org/10.1007/BF01294272)）。違いは見えますか。
3. 基底状態に対して $-2.67$ のようなより良い $\sigma$ を使ってください。逆反復法は何ステップ必要ですか。各ステップの CG のステップ数はどうなりますか。
4. $\sigma=1$ で `TridiagonalSolver` を `ietl_gmres` に置き換えてください。この大きさの不定値行列に対して、GMRES は何ステップ必要ですか。
