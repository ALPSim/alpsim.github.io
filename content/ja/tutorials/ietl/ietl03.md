---
title: IETL-03 ゴーストと縮退準位
math: true
toc: true
---

## 準位を数え間違える2つの原因

Lanczos 法で得られるエネルギーは信頼できますが、準位の*数*には注意が必要です。問題は正反対の2つの方向から生じます。

- **ゴースト。** 厳密な演算では Lanczos ベクトルは互いに直交します。丸め誤差があると、準位が収束するときに直交性が失われ、ソルバーはその準位を再び見つけます。そのコピーが $T$ のスペクトルに現れます。
- **縮退準位。** 厳密な演算では、1つの初期ベクトルは縮退した準位の状態のうち1つの線形結合しか含みません。縮退度がどれほど大きくても、Lanczos 法はその準位を1回しか見つけません。

どちらも物理的に重要です。縮退は対称性を示しますが、ゴーストは縮退とまったく同じように見えるからです。プログラム <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/ietl/ghosts.cpp" data-filename="ghosts.cpp" target="_blank" rel="noopener">`ghosts.cpp`</a> は、[IETL-02](../ietl02) のハイゼンベルク鎖の $L=12$ の場合について、この両方を示します。

## ゴースト

`ietl::fixed_lanczos_iteration` は、何が収束したかによらず一定のステップ数だけ実行します。`eigenvalues(false)` と `multiplicities(false)` は、ゴーストも含めた $T$ の相異なる固有値と、それぞれの出現回数を返します。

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

基底状態は40ステップで収束します。80ステップ後にはコピーが2つ、640ステップ後には15個あります。新しいコピーは約40ステップごとに現れますが、これは最初から収束するのにかかるステップ数と同じです。いずれもエネルギーの値には影響しません。コピーの正確な数は丸め誤差に依存し、お使いの計算機では異なることがあります。

ここでの320ステップの行のように、生まれつつあるゴーストが表に見えることがあります。2番目の準位 $-5.387379604$ は $H$ の固有値ではなく、基底状態の8番目のコピーが収束していく途中のものです。その値も丸め誤差に依存し、お使いの計算機では別の行に現れたり、まったく現れなかったりします。IETL は Cullum と Willoughby の判定法でこれを見分けます。$T$ の最初の行と列を取り除き、もう一度対角化します。$T$ に1回だけ現れ、かつこの操作で変わらない固有値は、初期ベクトルに依存しないので偽物です。IETL はその多重度を 0 とし、`eigenvalues()` から除きます。この関数は既定でゴーストを取り除きます。

したがって `eigenvalues()` を使い、`multiplicities()` を縮退度と解釈しないでください。これはコピーの数です。

## 縮退準位

バンド Lanczos 法は $p$ 本のベクトルから同時に始め、各準位について最大 $p$ 個の状態を見つけます。反復オブジェクトのパラメータは多くなります。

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

まず5準位、次に10準位を要求します。列は順に、Lanczos 法のエネルギーと、2回の計算でバンド Lanczos 法が見つけたコピーの数です。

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

準位3と4は二重に縮退しています。これらは運動量 $+k$ と $-k$ の状態で、鎖はどちらの端から見ても同じなので、エネルギーが等しくなります。Lanczos 法だけではこのことはまったくわかりません。

しかし、ステップ数の多い2回目の計算を見てください。基底状態は一意なのに2回、準位3は4回見つかっています（ステップ数と余分なコピーの数は、お使いの計算機では異なることがあります）。これもゴーストです。バンド Lanczos 法は収束していないゴーストを取り除きますが、収束した準位のコピーと本当の別の状態とを区別できません。次の2つの指針が役立ちます。

1. 必要以上に多くの準位を要求しないでください。余分なコピーは、準位が収束した後も計算を続けると現れます。
2. 準位の数や初期ベクトルの数を変えて計算を繰り返し、最も小さい数を採用してください。ゴーストはコピーを増やすだけだからです。初期ベクトルの数は、予想される縮退度以上にしてください。少ないと状態を見逃すことがあります。

最も確実なのは対称性を使うことです。運動量を固定したセクターでは、この2つの状態が同時に現れることはありません。`sparsediag` ではこれが可能です。[ED-03](../../ed/ed03) を参照してください。

## 練習問題

1. バンド Lanczos 法を初期ベクトル $p=1$、2、4 本で実行してください。$p=1$ ではどの縮退が見つかりますか。
2. 準位 $-5.031543404$ は三重項の $S^z=0$ の状態です。なぜここでは1回しか現れないのでしょうか。残りの2つの状態はどのセクターにありますか。
3. $J_2=1/2$ では、次近接結合のある鎖は厳密な基底状態を2つ持ちます。両方を見つけてください。
