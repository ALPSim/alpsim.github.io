---
title: IETL-07 Jacobi-Davidson
math: true
toc: true
---

## Mott 絶縁体

ホッピング $t=1$、斥力 $U$ の鎖上のボソン、

$$
H=-t\sum_i\left(b_i^\dagger b_{i+1}+b_{i+1}^\dagger b_i\right)+\frac U2\sum_i n_i(n_i-1),
$$

は、サイトあたり1個のボソンで $U$ が大きいとき Mott 絶縁体になります。各ボソンは自分のサイトにとどまり、励起には約 $U$ のエネルギーが必要です。行列は対角要素に支配されています。計算を始める前から解について多くのことがわかっており、Jacobi-Davidson 法はこの知識を利用できます。

Lanczos 法と同様に、1ステップごとに大きくなる小さな空間で $H$ を対角化しますが、新しいベクトル $z$ の選び方が異なります。$z$ は、エネルギー $\theta$ を持つ現在の近似 $u$ への補正で、次の方程式から求めます。

$$
(1-uu^\dagger)(H-\theta)(1-uu^\dagger)\,z=-(H-\theta)u .
$$

これは線形ソルバーを数ステップ使って大まかに解けば十分です。**前処理**、つまり簡単に計算できる $H-\theta$ の近似的な逆行列を使うと、このステップがより効果的になります。

## プログラム

プログラムは <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/bose_hubbard.cpp" data-filename="bose_hubbard.cpp" target="_blank" rel="noopener">`bose_hubbard.cpp`</a> で、両端が開いた7サイトに7個のボソンがある系（1716状態）を扱います。前処理には対角部分の逆行列を使います。IETL は行列と同じく `ietl::mult` を通してこれを作用させます。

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

次の呼び出しは2つの準位を要求し、補正ごとに GMRES を5ステップ使います。

```cpp
ietl::jd<BoseHubbard, Space> jd(h, space);
ietl::jd_iteration<double> jd_iter(500);
DiagonalPreconditioner preconditioner(h, -1.);
jd.eigensystem(jd_iter, start, 2, preconditioner, ietl::ietl_gmres(5));
```

`ietl::jd_iteration<double>(500)` は500ステップまで許します。さらに引数を加えると、空間の大きさと許容誤差を設定できます。Lanczos ソルバーと異なり、`jd` は収束しない場合に例外を投げます。

## 初期ベクトルと探索空間

`start` はランダムなベクトルではありません。各サイトに1個ずつボソンがある Mott 状態に、励起状態も含まれるように $1\%$ のノイズを加えたものです。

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

基底状態だけを求める場合は、良い初期ベクトルを使うと計算量を減らせます。前処理を使った $U=40$ の計算では、行列とベクトルの積が24回で済みますが、ランダムなベクトルから始めると約38回かかります。2準位を求める場合は差がありません。

ランダムな初期ベクトルには別の注意点があります。そのエネルギーはスペクトルの中央にあり、正確に計算した補正は現在の $\theta$ に最も近い準位、つまりこの場合は励起準位へと導きます。そこで IETL は、最初は Lanczos 法と同じように進めます。空間が最小の大きさ（既定では10本）になるまでは残差 $(H-\theta)u$ をそのまま加え、その後で初めて補正方程式を解きます。この既定値では、下の表の各 $U$ について、40個のランダムな初期ベクトルのすべてから2つの準位が見つかりました。

{{< callout type="warning" >}}
探索空間の最小の大きさ、すなわち `jd_iteration` の第2引数は、既定値の10程度にしてください。3本にすると、前処理を使った $U=80$ の計算で、`jd` はランダムな初期ベクトルによる40回の実行のうち23回で基底状態を見逃し、エラーを出さずに励起準位を返しました。このプログラムのように、小さな系で Lanczos 法と比較してください。
{{< /callout >}}

## 結果

```
# ground state and gap: matrix-vector products
#  U/t  E0             gap         Lanczos  JD  JD+preconditioner
    10  -2.362682844  6.002505      208   258   109
    20  -1.195458225  15.509914      266   343   123
    40  -0.599436191  35.284782      314   435   137
    80  -0.299929647  75.178147      353   513   173
```

3つの方法のエネルギーは一致し、$U$ が大きいときは2次摂動論の $E_0\approx-4(L-1)t^2/U$ とも一致します。ギャップは $U$ に近づきますが、余分なボソンとホールの運動エネルギーの分だけ小さくなります。

最後の3列は行列とベクトルの積の回数で、大きな問題ではこれが計算コストを決めます。前処理を使うと、Jacobi-Davidson 法の回数は Lanczos 法の約半分で、固有ベクトルも同時に得られます。前処理がなければ Lanczos 法より多くの回数が必要です。また、Lanczos 法が格納するベクトルは数本ですが、Jacobi-Davidson 法は最大20本の基底ベクトルと、それらに $H$ を掛けたものを格納する必要があります。したがって、良い前処理がない行列の最低準位には Lanczos 法を使ってください。これらの回数は、お使いの計算機では少し異なることがあります。

## スペクトル内部の準位

$U\gg t$ では、スペクトルは $U,2U,\dots$ 付近のバンドからなり、それぞれ余分なボソンとホールの対が1つ、2つ、それ以上ある状態に対応します。`eigensystem_harmonic` は、スペクトルのどこであっても、目標エネルギーのすぐ上の準位を見つけます。ここでは $U/2$ と $3U/2$ のギャップ内に目標を置きます。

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

1行目は第1バンドの下端です。その最初の準位は、$E_0$ に上の表のギャップ $35.2848$ を加えたものです。2行目は第2バンドの端で、Lanczos 法ならその下にある43個の準位を先に収束させなければなりません。

内部の準位は端の準位より難しい問題です。補正方程式を十分正確に解き（ここでは30ステップ）、目標はギャップの中に置いてください。目標が準位のすぐ近くにあると次の準位を見逃すことがあり、準位を正確に計算できない場合 `jd` は例外を投げます。

## 練習問題

1. 前処理を使う計算で、`start` を `gen` に、`jd_iter(500)` を `jd_iter(500, 3, 20)` に置き換えてください。探索空間の最小の大きさが3本になります。どの $U$ で `jd` は基底状態を見逃しますか。`Random(2)` など、いくつかのシードを試してください。GMRES のステップ数にどう依存しますか。
2. $L=5,6,7$ について $U$ を2から20まで変えてください。無限系でギャップは閉じますか。超流動への転移は $U/t\approx3.3$ にあります。
3. 第1バンドの上のギャップに目標を置いて、第1バンドの上端を求めてください。ヒント：$-H$ の準位を使います。
