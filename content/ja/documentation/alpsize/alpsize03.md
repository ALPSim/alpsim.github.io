---
title: Integration-03 Fortran アプリケーション開発
math: true
toc: true
weight: 4
---

少数の決まったサブルーチンを実装するだけで、Fortran プログラムを ALPS スケジューラの下で実行し、その並列化・パラメータ管理・結果集約機能を利用できます。本章ではそのサブルーチンインターフェースを説明し、続いて既存のプログラム——1993 年に書かれた二次元 Ising モデルのモンテカルロシミュレーション——を ALPS Fortran に移植します。[Integration-02](../alpsize02) の "hello" サンプルを前提としています。

## ALPS Fortran の概要

次の図は、ALPS システム、ALPS Fortran、ユーザーの Fortran プログラムの関係を示しています。

![ALPS Fortran モジュール](../figs/fortranmodule.png)

ALPS Fortran は、ALPS スケジューラとあなたの Fortran コードの間に位置する薄い C++ の層です。スケジューラが ALPS Fortran を呼び出し、ALPS Fortran があなたのプログラムの Fortran サブルーチンを呼び出します。これにより ALPS は、C++ の `Worker` クラス（[Integration-00 のステップ 9](../alpsize00#ステップ-9--alpsparapack-スケジューラとの完全な統合)）と同じように Fortran プログラムを制御（ジョブスケジューリング、チェックポイント、プロセス制御）できます。逆方向には、ALPS Fortran はあなたの Fortran コードが ALPS を利用するために呼び出すサブルーチン（`alps_get_parameter`、`alps_accumulate_observable` など）を提供します。決まった数行を除き、C++ を書く必要はありません。

## 呼び出しフロー

1 回の実行は**初期化**・**計算ループ**・**終了処理**の 3 つのフェーズからなります。

![呼び出しフロー](../figs/callflow.png)

1. **初期化。** ALPS が `alps_init` を一度呼び出します。通常、あなたのコードはここで `alps_get_parameter` と `alps_parameter_defined` を使ってパラメータを読み込みます。続いて ALPS は `alps_init_observables` を呼び出し、あなたのコードは `alps_init_observable` で各測定量を登録します。
2. **計算ループ。** ALPS は進捗が 1.0 に達するまで、`alps_is_thermalized` と `alps_progress` を挟みながら `alps_run` を繰り返し呼び出します。各 `alps_run` は通常 `alps_accumulate_observable` で測定結果を記録します。
3. **終了処理。** ALPS は `alps_save`（`alps_dump` でチェックポイントデータを書き込みます）と `alps_finalize` を呼び出します。

これは Integration-00 の `wolff_worker` C++ クラスのライフサイクルを、Fortran サブルーチンに分けたものです。

| ALPS Fortran サブルーチン | 対応する C++ `Worker` メソッド（Integration-00 ステップ 9） |
| :----------------------- | :------------------------------------------------------- |
| `alps_init`               | コンストラクタ |
| `alps_init_observables`   | `init_observables` |
| `alps_run`                | `run` |
| `alps_progress`           | `progress` |
| `alps_is_thermalized`     | `is_thermalized` |
| `alps_save`               | `save` |
| `alps_load`               | `load` |
| `alps_finalize`           | デストラクタ |

## Fortran ソースコードの準備

ALPS Fortran を使うプログラムは 2 つのソースファイルからなります。

- `main` を定義する **C++ ソースファイル**。
- ALPS Fortran が要求するサブルーチンを実装する **Fortran ソースファイル**。

### エントリーポイント

C++ ファイルは、4 つの文字列——バージョン、著作権表示、Worker と Evaluator の登録名——を除き、どのプログラムでも同じです。Worker 名は `ALGORITHM` パラメータで選択される名前です。以下は後述の例の `ising.C` です。

```cpp
#include <alps/parapack/parapack.h>
#include "alps/fortran/fortran_wrapper.h"

PARAPACK_SET_VERSION("my version");
PARAPACK_SET_COPYRIGHT("my copyright");
PARAPACK_REGISTER_WORKER(alps::fortran_wrapper, "ising");
PARAPACK_REGISTER_EVALUATOR(alps::parapack::simple_evaluator, "ising");

int main(int argc, char** argv) { return alps::parapack::start(argc, argv); }
```

`alps::fortran_wrapper` は ALPS Fortran が提供する Worker クラスです。スケジューラからの各呼び出し（`run`、`is_thermalized` など）を、あなたが実装する Fortran サブルーチンに転送します。

### Fortran ソースコード

Fortran ファイルには、以下の必須サブルーチンに分けた計算処理を書きます。パラメータの読み込み、結果の記録、チェックポイントの書き込みには、ALPS Fortran が提供するサブルーチンを呼び出します。

#### 必須サブルーチン

以下のサブルーチンはすべて必須です。いずれかが欠けているとリンクエラーになります。`tutorials/alpsize-11-fortran-ising` の `template.f90` には、出発点としてすべての空のバージョンが含まれています。

各サブルーチンは `alps/fortran/alps_fortran.h` を include し、ALPS Fortran が内部で使う整数配列 `caller` を受け取ります。**`caller` を変更しないでください。**

```fortran
subroutine alps_init(caller)
implicit none
include "alps/fortran/alps_fortran.h"
integer :: caller(2)

! --- ここにコードを書く --- !
```

| サブルーチン | 呼び出し | 役割 |
| :--------- | :----- | :----------- |
| `alps_init(caller)` | 計算の前に一度 | 配列の確保とパラメータの読み込み。 |
| `alps_init_observables(caller)` | `alps_init` の後に一度 | `alps_init_observable` で可観測量を登録。 |
| `alps_run(caller)` | 進捗が 1.0 に達するまで繰り返し | 1 単位の計算を実行。反復ループは ALPS が回すので、**ここに外側のループを書かないでください**。 |
| `alps_progress(prgrs, caller)` | 各 `alps_run` の後 | `prgrs`（`real*8`、出力）を設定。`prgrs` ≥ 1.0 になると ALPS は `alps_run` の呼び出しを止める。 |
| `alps_is_thermalized(thrmlz, caller)` | 各 `alps_run` の後 | `thrmlz`（`integer`、出力）を熱化中は 0、その後は 1 に設定。ALPS は 1 になってからの測定だけを保存する。 |
| `alps_save(caller)` | ALPS がチェックポイントを書くとき | リスタートに必要なデータを `alps_dump` で書き込む。 |
| `alps_load(caller)` | リスタート時、`alps_init` の後に一度 | `alps_restore` でチェックポイントデータを読み戻す。 |
| `alps_finalize(caller)` | 計算の後に一度 | 配列の解放やその他のリソースの解放。 |

スレッドレベル並列では、`alps_run`、`alps_progress`、`alps_is_thermalized`、`alps_save` が複数のスレッドで同時に実行されるため、スレッドセーフでなければなりません。

#### ALPS Fortran が提供するサブルーチン

あなたのコードは ALPS を利用するためにこれらのサブルーチンを呼び出します。最後の引数は `caller` です。受け取った `caller` をそのまま渡してください。

引数 `type` は `alps_fortran.h` で定義された定数のいずれかです：`ALPS_CHAR`（文字列）、`ALPS_INT`、`ALPS_LONG`、`ALPS_REAL`、`ALPS_DOUBLE_PRECISION`。

---

**`alps_get_parameter(data, name, type, caller)`**

| **型**  | **名前**   | **入出力** | **意味** |
| :-------- | :--------- | :------ | :---------- |
| —         | data       | out | パラメータの値を受け取る変数 |
| character | name(\*)   | in  | パラメータ名 |
| integer   | type       | in  | データ型定数 |

指定した名前のパラメータを ALPS パラメータファイルから読み込み、`data` に格納します。通常は `alps_init` の中で呼び出します。

---

**`alps_parameter_defined(res, name, caller)`**

| **型**  | **名前**   | **入出力** | **意味** |
| :-------- | :--------- | :------ | :---------- |
| integer   | res        | out | パラメータが定義されていれば 1、なければ 0 |
| character | name(\*)   | in  | パラメータ名 |

指定した名前のパラメータがパラメータファイル内に存在するかどうかを返します。通常は `alps_init` でオプションパラメータを扱う際に使用します。

---

**`alps_init_observable(count, type, name, caller)`**

| **型**  | **名前**   | **入出力** | **意味** |
| :-------- | :--------- | :------ | :---------- |
| integer   | count      | in | その可観測量の要素数 |
| integer   | type       | in | データ型定数 |
| character | name(\*)   | in | 登録する可観測量の名前 |

名前付きの可観測量を登録します。`alps_init_observables` の中で呼び出します。可観測量の型は `type` と `count` によって決まります。

| **type** | **count** | **Observable の型** |
| :------- | :-------- | :------------------ |
| ALPS_INT                | 1   | IntObservable |
| ALPS_INT                | > 1 | IntVectorObservable |
| ALPS_REAL               | 1   | RealObservable |
| ALPS_REAL               | > 1 | RealVectorObservable |
| ALPS_DOUBLE_PRECISION   | 1   | RealObservable |
| ALPS_DOUBLE_PRECISION   | > 1 | RealVectorObservable |

---

**`alps_accumulate_observable(data, count, type, name, caller)`**

| **型**  | **名前**   | **入出力** | **意味** |
| :-------- | :--------- | :------ | :---------- |
| —         | data       | in  | 記録する値 |
| integer   | count      | in  | 要素数 |
| integer   | type       | in  | データ型定数 |
| character | name(\*)   | in  | 格納先の可観測量の名前 |

測定結果を名前付きの可観測量に記録します。`alps_run` の中で呼び出します。`name` と `count` は `alps_init_observable` で指定したものと一致させる必要があります。`type` は `data` の型を表します（例：`real*8` の変数なら `ALPS_DOUBLE_PRECISION`）。

---

**`alps_dump(data, count, type, caller)`**

| **型**  | **名前**  | **入出力** | **意味** |
| :-------- | :-------- | :------ | :---------- |
| —         | data      | in  | 保存するデータ |
| integer   | count     | in  | 要素数 |
| integer   | type      | in  | データ型定数 |

データをチェックポイントに書き込みます。`alps_save` の中で呼び出します。

---

**`alps_restore(data, count, type, caller)`**

| **型**  | **名前**  | **入出力** | **意味** |
| :-------- | :-------- | :------ | :---------- |
| —         | data      | out | 読み込んだデータの格納先 |
| integer   | count     | in  | 要素数 |
| integer   | type      | in  | データ型定数 |

チェックポイントからデータを読み込みます。`alps_load` の中で呼び出します。データは `alps_dump` で保存した順序で復元してください。

---

### CMakeLists.txt の編集

`CMakeLists.txt` は [Integration-01](../alpsize01) で説明したパターンを Fortran 向けに拡張したものです。以下は Ising の例のファイルです。`alpsize`、`ising`、`ising.C`、`ising_impl.f90` をあなたのプロジェクトの名前に置き換えてください。

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX Fortran)

find_package(ALPS CONFIG REQUIRED COMPONENTS fortran)
find_package(OpenMP REQUIRED COMPONENTS Fortran)

# ising プログラムを生成するルール
add_executable(ising ising.C ising_impl.f90)
target_link_libraries(ising PRIVATE ALPS::fortran OpenMP::OpenMP_Fortran)
```

{{< callout type="warning" >}}
`LANGUAGES` の `Fortran` を忘れないでください。これがないと CMake は Fortran コンパイラを有効化せず、`find_package(OpenMP ... Fortran)` が失敗します。`COMPONENTS fortran` は省略できます。SDK は常に `ALPS::fortran` ターゲットを提供します。
{{< /callout >}}

## 既存の Fortran プログラムを移植する

このセクションでは、Ising モデルのプログラム `ising_original.f` を ALPS Fortran に移植します。ファイルはすべて [ALPS リポジトリ](https://github.com/ALPSim/ALPS)の `tutorials/alpsize-11-fortran-ising` にあります。

- `ising_original.f`：元のプログラム
- `ising_impl.f90`：移植の完成版（以下で引用）
- `template.f90`：必須サブルーチンすべての空のバージョン。新しい移植の出発点
- `ising.C` と `CMakeLists.txt`：上記の[エントリーポイント](#エントリーポイント)と[ビルド設定](#cmakeliststxt-の編集)

元のコードの構造は次のとおりです。

| 行番号   | 処理 |
| :------ | :--------- |
| 5–16     | 変数の宣言と初期化 |
| 17–32   | 配列要素の初期化 |
| 33–55   | メインループ |
| 34–42   | 計算 |
| 44      | 熱化チェック |
| 45–54   | 結果の保存 |
| 56–66   | 結果の出力 |

### Fortran コードの移植

`ising_original.f` の各ブロックは、いずれかの ALPS Fortran サブルーチンに移されます。

#### 変数の宣言

`ising_original.f` の変数は、すべてのサブルーチンからアクセスできるようにモジュールに移します。

- 移植前：

  ```fortran
   6         IMPLICIT REAL*8(A-H,O-Z)
   7         DIMENSION IS(20,20),IP(20),IM(20),P(-4:4),A(4)
   8         INTEGER*2 XSEED(3)
   9         INTERFACE
  10         REAL*8 FUNCTION ERAND48(X) BIND(C, NAME='erand48')
  11         INTEGER*2 X(3)
  12         END FUNCTION
  13         END INTERFACE
  14   C PARAMETERS
  15         DATA TEMP/2.5/, L/10/, MCS/1000/, INT/1000/
  16         DATA XSEED/13070, 1234, 0/
  ```

- 移植後：

  ```fortran
  module ising_mod
    use, intrinsic :: iso_c_binding, only: c_short, c_double
    implicit none

    ! Random numbers in [0,1) from the C library. The 48 bits of XSEED are the
    ! state of the generator: each thread has its own, and checkpoints keep it.
    interface
       function erand48(xsubi) bind(C, name="erand48")
         import :: c_short, c_double
         integer(c_short), intent(inout) :: xsubi(3)
         real(c_double) :: erand48
       end function erand48
    end interface

    integer(c_short) :: XSEED(3)
    integer, allocatable, dimension(:) :: IP, IM
    integer, allocatable, dimension(:,:) :: IS
    real*8, allocatable, dimension(:) :: P
    integer :: K, MCS, INT, L
    real :: TEMP
    !$omp threadprivate (K, MCS, INT, TEMP, IP, IM, P, IS, XSEED, L)
  end module ising_mod
  ```

`IP`、`IM`、`IS`、`P` は `alps_init` で確保されるため、ここではサイズを固定していません。パラメータの値は実行時にパラメータファイルから読み込まれます。結果を累積していた配列 `A` は ALPS の可観測量に置き換えられます。`K` は `alps_run` の呼び出し回数を数えます。`threadprivate` の行については[マルチスレッド対応](#マルチスレッド対応)で説明します。

#### 初期化

元のコードの配列の設定は `alps_init` に移り、そこで `alps_get_parameter` によるパラメータの読み込みも行います。可観測量は `alps_init_observables` で登録します。

- 移植前：

  ```fortran
  17   C TABLES
  18         DO 10 I=-4,4
  19         W=EXP(FLOAT(I)/TEMP)
  20    10   P(I)=W/(W+1/W)
  21         DO 11 I=1,L
  22         IP(I)=I+1
  23    11   IM(I)=I-1
  24         IP(L)=1
  25         IM(1)=L
  26   C INITIAL CONFIGURATION
  27         DO 20 I=1,L
  28         DO 20 J=1,L
  29    20   IS(I,J)=1
  30   C ACCUMULATION DATA RESET
  31         DO 21 I=1,4
  32    21   A(I)=0.0
  ```

- 移植後（`alps_init`）：

  ```fortran
  subroutine alps_init(caller)
    use ising_mod
    implicit none
    include "alps/fortran/alps_fortran.h"
    integer :: caller(2)
    integer :: id, i, j
    integer :: omp_get_thread_num
    integer :: BITS(3)
    real*8 :: W, SEED

    call alps_get_parameter(TEMP, "TEMPERATURE", ALPS_REAL, caller)
    call alps_get_parameter(L, "L", ALPS_INT, caller)
    call alps_get_parameter(MCS, "MCS", ALPS_INT, caller)
    call alps_get_parameter(INT, "INT", ALPS_INT, caller)
    ! ALPS gives each run its own seed below 2**32, too large for an integer
    call alps_get_parameter(SEED, "WORKER_SEED", ALPS_DOUBLE_PRECISION, caller)

    id = omp_get_thread_num()
    write(*, *) "----- alps_init(", id, ") -----"
    write(*, *) "   TEMP = ", TEMP
    write(*, *) "   MCS = ", MCS
    write(*, *) "   INT = ", INT
    write(*, *) "   L = ", L
    write(*, *) "   SEED = ", SEED

    allocate( IP(L) )
    allocate( IM(L) )
    allocate( P(-4:4) )
    allocate( IS(L, L) )

    K = 0

    ! the state that srand48(SEED) sets: three numbers of 16 bits, stored as signed
    BITS(1) = 13070
    BITS(2) = mod(SEED, 65536.D0)
    BITS(3) = SEED / 65536.D0
    where (BITS > 32767) BITS = BITS - 65536
    XSEED = BITS

    do i = -4, 4
       W = exp(float(i)/TEMP)
       P(i) = W / (W + 1/W)
    end do

    do i = 1, L
       IP(i) = i + 1
       IM(i) = i - 1
    end do

    do i = 1, L
       do j = 1, L
          IS(i, j) = 1
       end do
    end do

    IP(L) = 1
    IM(1) = L

    return
  end subroutine alps_init
  ```

`alps_get_parameter` の呼び出しがハードコードされた `DATA` 文を置き換え、配列の設定は元のままです。`write` 文は診断用に OpenMP のスレッド番号とパラメータを出力します。`WORKER_SEED` は ALPS が各実行に与えるシードです。パラメータファイルの `SEED` によって決まり、`SEED` がなければプログラムを起動するたびに変わります。

- 移植後（`alps_init_observables`）：

  ```fortran
  subroutine alps_init_observables(caller)
    implicit none
    include "alps/fortran/alps_fortran.h"
    integer :: caller(2)

    call alps_init_observable(1, ALPS_REAL, "Energy", caller)
    call alps_init_observable(1, ALPS_REAL, "Magnetization", caller)

    return
  end subroutine alps_init_observables
  ```

可観測量 `"Energy"` と `"Magnetization"` が、元のコードで合計と二乗和を手動で累積していた配列 `A` を置き換えます。

#### 計算と結果の保存

元のコードは `DO` ループで反復します。移植後は `alps_run` が 1 回の呼び出しで 1 回の反復を実行し、ALPS は `alps_progress` が 1.0 以上を返すまでそれを呼び出します。

- 移植前：

  ```fortran
  33   C SIMULATION
  34         DO 30 K=1,MCS+INT
  35         KIJ=0
  36         DO 31 I=1,L
  37         DO 31 J=1,L
  38         M=IS(IP(I),J)+IS(I,IP(J))+IS(IM(I),J)+IS(I,IM(J))
  39         KIJ=KIJ+1
  40         IS(I,J)=-1
  41         IF(P(M).GT.ERAND48(XSEED)) IS(I,J)=1
  42    31   CONTINUE
  43   C DATA
  44         IF(K.LE.INT) GOTO 30
  45         EN=0
  46         MG=0
  47         DO 40 I=1,L
  48         DO 40 J=1,L
  49         EN=EN+IS(I,J)*(IS(IP(I),J)+IS(I,IP(J)))
  50    40   MG=MG+IS(I,J)
  51         A(1)=A(1)+EN
  52         A(2)=A(2)+EN**2
  53         A(3)=A(3)+MG
  54         A(4)=A(4)+MG**2
  55    30   CONTINUE
  ```

- 移植後（`alps_run`）：

  ```fortran
  subroutine alps_run(caller)
    use ising_mod
    implicit none
    include "alps/fortran/alps_fortran.h"
    integer :: caller(2)
    integer :: id, i, j, M
    integer :: omp_get_thread_num
    real*8 :: EN, MG

    do i = 1, L
       do j = 1, L
          M = IS(IP(i), j) + IS(i, IP(j)) + IS(IM(i), j) + IS(i, IM(j))
          IS(i, j) = -1

          if(P(M).gt.erand48(XSEED)) IS(i, j) = 1
       end do
    end do

    ! EN is the sum of s_i * s_j over the bonds: minus the energy for J = 1
    EN = 0.0D0
    MG = 0.0D0
    do i = 1, L
       do j = 1, L
          EN = EN + IS(i, j) * (IS(IP(i), j) + IS(i, IP(j)))
          MG = MG + IS(i, j)
       end do
    end do

   call alps_accumulate_observable(EN, 1, ALPS_DOUBLE_PRECISION, "Energy", caller)
   call alps_accumulate_observable(MG, 1, ALPS_DOUBLE_PRECISION, "Magnetization", caller)
    K = K + 1

    return
  end subroutine alps_run
  ```

内側のループは元のコードと同じです。外側の `DO 30 K=1,MCS+INT` ループはなくなり、代わりに `K = K + 1` が呼び出し回数を数えます。`alps_accumulate_observable` が結果を記録し、`A(1)`–`A(4)` への合計を置き換えます。

乱数は C ライブラリの `erand48` で生成します。`drand48` と違い、内部状態をプログラム側の変数 `XSEED` に保持するため、スレッドごとに独立した乱数列を使うことができ、`alps_save` で状態を保存できます。`Energy` はボンドについての $s_i s_j$ の和、つまり $J = 1$ のときのエネルギーの符号を反転したものです。

- 移植後（`alps_progress`）：

  ```fortran
  subroutine alps_progress(prgrs, caller)
    use ising_mod
    implicit none
    include "alps/fortran/alps_fortran.h"
    integer :: caller(2)
    real*8 :: prgrs

    prgrs = K / (INT + MCS)

  end subroutine alps_progress
  ```

`prgrs` ≥ 1.0（すなわち `K` ≥ `INT + MCS`）になると、ALPS は `alps_run` の呼び出しを停止します。

#### 熱化チェック

メインループの中にあった熱化チェックは、独立したサブルーチンになります。

- 移植前：

  ```fortran
  44         IF(K.LE.INT) GOTO 30
  ```

- 移植後（`alps_is_thermalized`）：

  ```fortran
  subroutine alps_is_thermalized(thrmlz, caller)
    use ising_mod
    implicit none
    include "alps/fortran/alps_fortran.h"
    integer :: caller(2)
    integer :: thrmlz

    if(K >= INT) then
       thrmlz = 1
    else
       thrmlz = 0
    end if

    return
  end subroutine alps_is_thermalized
  ```

#### 出力と後処理

出力と後処理は ALPS が行うので、元のプログラムの出力コードは削除します。

- 移植前：

  ```fortran
  56   C STATISTICS
  57         DO 50 I=1,4
  58    50   A(I)=A(I)/MCS
  59         C=(A(2)-A(1)**2)/L**2/TEMP**2
  60         X=(A(4)-A(3)**2)/L**2/TEMP
  61         ENG=A(1)/L**2
  62         AMG=A(3)/L**2
  63         WRITE(6,100) TEMP,L,ENG,C,AMG,X
  64    100  FORMAT(' TEMP=',F10.5,' SIZE=',I5,
  65        * /' ENG =',F10.5,' C   =',F10.5,
  66        * /' MAG =',F10.5,' X   =',F10.5)
  ```

- 移植後：コードは不要です。スケジューラが `Energy` と `Magnetization` の可観測量を ALPS の結果ファイルに書き出します（[移植したプログラムを実行する](#移植したプログラムを実行する)を参照）。

#### 終了処理

元のコードは静的配列を使っているため、クリーンアップは不要です。移植後は `alps_finalize` で配列を解放します（`alps_init` と同じ診断出力も行います）。

```fortran
subroutine alps_finalize(caller)
  use ising_mod
  implicit none
  include "alps/fortran/alps_fortran.h"
  integer :: caller(2)
  integer :: id
  integer :: omp_get_thread_num

  id = omp_get_thread_num()
  write(*, *) "----- alps_finalize(", id, ") -----"
  write(*, *) "   TEMP = ", TEMP
  write(*, *) "   MCS = ", MCS
  write(*, *) "   INT = ", INT
  write(*, *) "   L = ", L

  deallocate(IP)
  deallocate(IM)
  deallocate(P)
  deallocate(IS)

  return
end subroutine alps_finalize
```

#### リスタート対応

元のコードにはリスタート対応がありません。`alps_save` と `alps_load` でそれを追加します。

```fortran
subroutine alps_save(caller)
  use ising_mod
  implicit none
  include "alps/fortran/alps_fortran.h"
  integer caller(2)
  integer :: BITS(3)

  call alps_dump(K, 1, ALPS_INT, caller)
  BITS = XSEED
  call alps_dump(BITS, 3, ALPS_INT, caller)

  call alps_dump(IS, L * L, ALPS_INT, caller)

  return
end subroutine alps_save
```

```fortran
subroutine alps_load(caller)
  use ising_mod
  implicit none
  include "alps/fortran/alps_fortran.h"
  integer :: caller(2)
  integer :: BITS(3)

  call alps_restore(K, 1, ALPS_INT, caller)
  call alps_restore(BITS, 3, ALPS_INT, caller)
  XSEED = BITS

  call alps_restore(IS, L * L, ALPS_INT, caller)

  return
end subroutine alps_load
```

再開に必要な変数（`K`、`XSEED`、`IS`）だけを保存し、同じ順序で復元します。リスタート時には ALPS が `alps_load` より前に `alps_init` を呼び出すため、配列はすでに確保されています。

#### マルチスレッド対応

スレッドレベル並列では、複数のクローンが別々のスレッドで同時に実行されるため、すべてのモジュール変数を `threadprivate` として宣言する必要があります。`ising_mod` の `!$omp threadprivate` の行はそのためのものです。

## 移植したプログラムを実行する

[Integration-02](../alpsize02#コンパイル) の `hello` サンプルと同じようにビルドして実行します。

```bash
mkdir -p ${HOME}/alps_fortran_build/ising
cd ${HOME}/alps_fortran_build/ising
export ALPS_DIR=${ALPS_ROOT}/share/alps
cmake ${SAMPLES}/alpsize-11-fortran-ising
make
cp ${SAMPLES}/alpsize-11-fortran-ising/ising_params .
parameter2xml ising_params
./ising ising_params.in.xml
```

パラメータファイル `ising_params` は、温度・格子サイズ・スイープ数の異なる 4 つのタスクを定義しています。

```
ALGORITHM = "ising"
{ TEMPERATURE = 2.5; MCS = 1000; INT = 1000; L=10; }
{ TEMPERATURE = 2.3; MCS = 900; INT = 1100; L=20; }
{ TEMPERATURE = 2.1; MCS = 800; INT = 1200; L=30; }
{ TEMPERATURE = 1.9; MCS = 700; INT = 1300; L=40; }
```

各タスクは開始時に `alps_init` の、終了時に `alps_finalize` の診断出力を表示します。例：

```
 ----- alps_init(           0 ) -----
    TEMP =    2.50000000
    MCS =         1000
    INT =         1000
    L =           10
    SEED =    462229897.00000000
```

すべてのタスクが完了すると、誤差付きの `Energy` と `Magnetization` の可観測量が結果ファイル `ising_params.task*.out.h5` に書き出されます。

## 次のステップ

これで統合チュートリアルは完了です。一覧は[セクションの概要](../)を参照してください。
