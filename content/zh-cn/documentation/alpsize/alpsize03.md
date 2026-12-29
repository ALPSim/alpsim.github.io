---
title: Integration-03 Fortran 应用程序开发
math: true
toc: true
weight: 4
---

只需实现一小组固定的子程序，就可以让 Fortran 程序在 ALPS 调度器下运行，并利用其并行化、参数处理和结果汇总功能。本页介绍这套子程序接口，然后将一个已有的程序——一个写于 1993 年的二维 Ising 模型蒙特卡洛仿真程序——移植到 ALPS Fortran。本页以 [Integration-02](../alpsize02) 中的 "hello" 示例为基础。

## ALPS Fortran 简介

下图展示了 ALPS 系统、ALPS Fortran 与用户 Fortran 程序之间的关系。

![ALPS Fortran 模块](../figs/fortranmodule.png)

ALPS Fortran 是位于 ALPS 调度器与您的 Fortran 代码之间的一层薄薄的 C++ 代码。调度器调用 ALPS Fortran，ALPS Fortran 再调用您程序中的 Fortran 子程序，因此 ALPS 控制 Fortran 程序（作业调度、检查点、进程控制）的方式与控制 C++ `Worker` 类完全相同（[Integration-00 第 9 步](../alpsize00#第-9-步--与-alpsparapack-调度器完全集成)）。在反方向上，ALPS Fortran 提供一组子程序（`alps_get_parameter`、`alps_accumulate_observable` 等），供您的 Fortran 代码调用以使用 ALPS。除了几行固定代码之外，您无需编写任何 C++。

## 调用流程

一次运行分为三个阶段：**初始化**、**计算循环**和**结束处理**。

![调用流程](../figs/callflow.png)

1. **初始化。** ALPS 调用一次 `alps_init`，您的代码通常在其中用 `alps_get_parameter` 和 `alps_parameter_defined` 读取参数。随后 ALPS 调用 `alps_init_observables`，您的代码在其中用 `alps_init_observable` 注册每个测量量。
2. **计算循环。** ALPS 反复调用 `alps_run`，并穿插调用 `alps_is_thermalized` 和 `alps_progress`，直到进度达到 1.0。每次 `alps_run` 通常用 `alps_accumulate_observable` 记录测量结果。
3. **结束处理。** ALPS 调用 `alps_save`（其中用 `alps_dump` 写出检查点数据）和 `alps_finalize`。

这就是 Integration-00 中 `wolff_worker` C++ 类的生命周期，只是分散到了各个 Fortran 子程序中：

| ALPS Fortran 子程序 | 对应的 C++ `Worker` 方法（Integration-00 第 9 步） |
| :----------------------- | :------------------------------------------------------- |
| `alps_init`               | 构造函数 |
| `alps_init_observables`   | `init_observables` |
| `alps_run`                | `run` |
| `alps_progress`           | `progress` |
| `alps_is_thermalized`     | `is_thermalized` |
| `alps_save`               | `save` |
| `alps_load`               | `load` |
| `alps_finalize`           | 析构函数 |

## Fortran 源代码的准备

使用 ALPS Fortran 的程序由两个源文件组成：

- 一个 **C++ 源文件**，定义 `main`。
- 一个 **Fortran 源文件**，实现 ALPS Fortran 所要求的子程序。

### 入口点

除了四个字符串之外，每个程序的 C++ 文件都相同：版本号、版权声明，以及 Worker 和 Evaluator 注册时使用的名称。`ALGORITHM` 参数选择的就是 Worker 名称。以下是下文示例中的 `ising.C`：

```cpp
#include <alps/parapack/parapack.h>
#include "alps/fortran/fortran_wrapper.h"

PARAPACK_SET_VERSION("my version");
PARAPACK_SET_COPYRIGHT("my copyright");
PARAPACK_REGISTER_WORKER(alps::fortran_wrapper, "ising");
PARAPACK_REGISTER_EVALUATOR(alps::parapack::simple_evaluator, "ising");

int main(int argc, char** argv) { return alps::parapack::start(argc, argv); }
```

`alps::fortran_wrapper` 是 ALPS Fortran 提供的 Worker 类。它将调度器的每次调用（`run`、`is_thermalized` 等）转发给您实现的 Fortran 子程序。

### Fortran 源代码

Fortran 文件包含您的计算逻辑，按下面的必需子程序组织。读取参数、记录结果或写出检查点时，它调用 ALPS Fortran 提供的子程序。

#### 必需的子程序

以下子程序必须全部存在；缺少任何一个都会导致链接错误。`tutorials/alpsize-11-fortran-ising` 中的 `template.f90` 包含所有这些子程序的空版本，可作为起点。

每个子程序都引入 `alps/fortran/alps_fortran.h`，并接收 `caller`——ALPS Fortran 内部使用的一个整型数组。**不要修改 `caller`。**

```fortran
subroutine alps_init(caller)
implicit none
include "alps/fortran/alps_fortran.h"
integer :: caller(2)

! --- 在此编写代码 --- !
```

| 子程序 | 调用时机 | 作用 |
| :--------- | :----- | :----------- |
| `alps_init(caller)` | 计算开始前调用一次 | 分配数组、读取参数。 |
| `alps_init_observables(caller)` | 在 `alps_init` 之后调用一次 | 用 `alps_init_observable` 注册可观测量。 |
| `alps_run(caller)` | 反复调用，直到进度达到 1.0 | 执行一个单位的计算。迭代循环由 ALPS 负责，因此**请勿在这里编写外层循环**。 |
| `alps_progress(prgrs, caller)` | 每次 `alps_run` 之后 | 设置 `prgrs`（`real*8`，out）。当 `prgrs` ≥ 1.0 时，ALPS 停止调用 `alps_run`。 |
| `alps_is_thermalized(thrmlz, caller)` | 每次 `alps_run` 之后 | 热化期间将 `thrmlz`（`integer`，out）设为 0，之后设为 1。只有当它为 1 时，ALPS 才保留测量结果。 |
| `alps_save(caller)` | ALPS 写出检查点时 | 用 `alps_dump` 写出重启所需的数据。 |
| `alps_load(caller)` | 重启时在 `alps_init` 之后调用一次 | 用 `alps_restore` 读回检查点数据。 |
| `alps_finalize(caller)` | 计算结束后调用一次 | 释放数组和其他资源。 |

以线程级并行运行时，`alps_run`、`alps_progress`、`alps_is_thermalized` 和 `alps_save` 会在多个线程上同时执行，因此必须是线程安全的。

#### ALPS Fortran 提供的子程序

您的代码调用这些子程序来使用 ALPS。每个子程序的最后一个参数都是 `caller`；将您接收到的 `caller` 原样传入即可。

`type` 参数是 `alps_fortran.h` 中定义的常量之一：`ALPS_CHAR`（字符串）、`ALPS_INT`、`ALPS_LONG`、`ALPS_REAL` 和 `ALPS_DOUBLE_PRECISION`。

---

**`alps_get_parameter(data, name, type, caller)`**

| **类型**  | **名称**   | **输入/输出** | **含义** |
| :-------- | :--------- | :------ | :---------- |
| —         | data       | out | 用于接收参数值的变量 |
| character | name(\*)   | in  | 参数名 |
| integer   | type       | in  | 数据类型常量 |

从 ALPS 参数文件中读取一个指定名称的参数到 `data`。通常在 `alps_init` 中调用。

---

**`alps_parameter_defined(res, name, caller)`**

| **类型**  | **名称**   | **输入/输出** | **含义** |
| :-------- | :--------- | :------ | :---------- |
| integer   | res        | out | 参数已定义则为 1，否则为 0 |
| character | name(\*)   | in  | 参数名 |

返回指定名称的参数是否出现在参数文件中。通常在 `alps_init` 中用于处理可选参数。

---

**`alps_init_observable(count, type, name, caller)`**

| **类型**  | **名称**   | **输入/输出** | **含义** |
| :-------- | :--------- | :------ | :---------- |
| integer   | count      | in | 该可观测量的元素数 |
| integer   | type       | in | 数据类型常量 |
| character | name(\*)   | in | 注册该可观测量所用的名称 |

注册一个具名可观测量。在 `alps_init_observables` 内调用。可观测量的类型由 `type` 和 `count` 共同决定：

| **type** | **count** | **可观测量类型** |
| :------- | :-------- | :------------------ |
| ALPS_INT                | 1   | IntObservable |
| ALPS_INT                | > 1 | IntVectorObservable |
| ALPS_REAL               | 1   | RealObservable |
| ALPS_REAL               | > 1 | RealVectorObservable |
| ALPS_DOUBLE_PRECISION   | 1   | RealObservable |
| ALPS_DOUBLE_PRECISION   | > 1 | RealVectorObservable |

---

**`alps_accumulate_observable(data, count, type, name, caller)`**

| **类型**  | **名称**   | **输入/输出** | **含义** |
| :-------- | :--------- | :------ | :---------- |
| —         | data       | in  | 要记录的值 |
| integer   | count      | in  | 元素数 |
| integer   | type       | in  | 数据类型常量 |
| character | name(\*)   | in  | 要存入的可观测量名称 |

将一次测量结果记录到指定的可观测量中。在 `alps_run` 内调用。`name` 和 `count` 必须与 `alps_init_observable` 中使用的一致；`type` 给出 `data` 的类型（例如 `real*8` 变量用 `ALPS_DOUBLE_PRECISION`）。

---

**`alps_dump(data, count, type, caller)`**

| **类型**  | **名称**  | **输入/输出** | **含义** |
| :-------- | :-------- | :------ | :---------- |
| —         | data      | in  | 要保存的数据 |
| integer   | count     | in  | 元素数 |
| integer   | type      | in  | 数据类型常量 |

将数据写入检查点。在 `alps_save` 内调用。

---

**`alps_restore(data, count, type, caller)`**

| **类型**  | **名称**  | **输入/输出** | **含义** |
| :-------- | :-------- | :------ | :---------- |
| —         | data      | out | 存放加载数据的位置 |
| integer   | count     | in  | 元素数 |
| integer   | type      | in  | 数据类型常量 |

从检查点读取数据。在 `alps_load` 内调用。请按照 `alps_dump` 保存时的顺序恢复数据。

---

### 编辑 CMakeLists.txt

`CMakeLists.txt` 遵循 [Integration-01](../alpsize01) 中讲解的模式，并扩展了 Fortran 支持。以下是 Ising 示例的文件；请将 `alpsize`、`ising`、`ising.C` 和 `ising_impl.f90` 替换为您项目中的名称：

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX Fortran)

find_package(ALPS CONFIG REQUIRED COMPONENTS fortran)
find_package(OpenMP REQUIRED COMPONENTS Fortran)

# 生成 ising 程序的规则
add_executable(ising ising.C ising_impl.f90)
target_link_libraries(ising PRIVATE ALPS::fortran OpenMP::OpenMP_Fortran)
```

{{< callout type="warning" >}}
不要忘记 `LANGUAGES` 中的 `Fortran`。缺少它，CMake 不会启用 Fortran 编译器，`find_package(OpenMP ... Fortran)` 会失败。`COMPONENTS fortran` 可以省略：SDK 总是提供 `ALPS::fortran` 目标。
{{< /callout >}}

## 移植一个已有的 Fortran 程序

本节将 Ising 模型程序 `ising_original.f` 移植到 ALPS Fortran。所有文件都位于 [ALPS 仓库](https://github.com/ALPSim/ALPS)的 `tutorials/alpsize-11-fortran-ising` 中：

- `ising_original.f`：原始程序
- `ising_impl.f90`：移植完成的版本，下文引用的就是它
- `template.f90`：所有必需子程序的空版本，是新移植工作的起点
- `ising.C` 和 `CMakeLists.txt`：上文展示的[入口点](#入口点)和[构建配置](#编辑-cmakeliststxt)

原始代码的结构如下：

| 行号   | 处理内容 |
| :------ | :--------- |
| 5–16     | 变量声明与初始化 |
| 17–32   | 数组元素初始化 |
| 33–55   | 主循环 |
| 34–42   | 计算 |
| 44      | 热化检查 |
| 45–54   | 保存结果 |
| 56–66   | 结果输出 |

### 移植 Fortran 代码

`ising_original.f` 的每个代码块都移入一个 ALPS Fortran 子程序。

#### 变量声明

`ising_original.f` 的变量移入一个模块，使所有子程序都能访问它们。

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

- 移植后：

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

`IP`、`IM`、`IS`、`P` 在 `alps_init` 中分配，因此这里不固定它们的大小。参数值在运行时从参数文件读取。原来累加结果的数组 `A` 被 ALPS 可观测量取代。`K` 现在用来计数 `alps_run` 的调用次数。`threadprivate` 这一行的作用见[多线程支持](#多线程支持)。

#### 初始化

原始代码中的数组设置变为 `alps_init`，它还用 `alps_get_parameter` 读取参数。可观测量在 `alps_init_observables` 中注册。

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

- 移植后（`alps_init`）：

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

`alps_get_parameter` 调用取代了硬编码的 `DATA` 语句，数组设置部分保持不变。`write` 语句打印 OpenMP 线程编号和参数，作为诊断信息。`WORKER_SEED` 是 ALPS 分配给每次运行的种子。它由参数文件中的 `SEED` 决定；如果没有设置 `SEED`，每次启动程序时它都会不同。

- 移植后（`alps_init_observables`）：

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

可观测量 `"Energy"` 和 `"Magnetization"` 取代了数组 `A`——原始代码在其中手动累加总和与平方和。

#### 计算与保存结果

原始代码在一个 `DO` 循环中迭代。移植后，`alps_run` 每次调用执行一次迭代，ALPS 会一直调用它，直到 `alps_progress` 返回值 ≥ 1.0。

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

- 移植后（`alps_run`）：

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

内层循环与原始代码相同。外层的 `DO 30 K=1,MCS+INT` 循环消失了，改由 `K = K + 1` 计数调用次数。`alps_accumulate_observable` 记录结果，取代了 `A(1)`–`A(4)` 中的求和。

随机数由 C 库函数 `erand48` 生成。与 `drand48` 不同，它的状态保存在程序自己的变量 `XSEED` 中，因此每个线程都有自己的随机数序列，`alps_save` 也可以保存该状态。`Energy` 是所有键上 $s_i s_j$ 之和，即 $J = 1$ 时能量的相反数。

- 移植后（`alps_progress`）：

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

一旦 `prgrs` ≥ 1.0（即 `K` ≥ `INT + MCS`），ALPS 就停止调用 `alps_run`。

#### 热化检查

主循环内的热化检查变成一个独立的子程序。

- 移植前：

  ```fortran
  44         IF(K.LE.INT) GOTO 30
  ```

- 移植后（`alps_is_thermalized`）：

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

#### 输出与后处理

输出和后处理由 ALPS 负责，因此原始程序中的输出代码被删除。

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

- 移植后：无需代码。调度器会将 `Energy` 和 `Magnetization` 可观测量写入 ALPS 结果文件（参见[运行移植后的程序](#运行移植后的程序)）。

#### 结束处理

原始代码使用静态数组，无需清理。移植后，`alps_finalize` 释放这些数组（并打印与 `alps_init` 相同的诊断信息）：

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

#### 重启支持

原始代码没有重启支持。`alps_save` 和 `alps_load` 为其添加了这一功能：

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

只保存恢复计算所需的变量（`K`、`XSEED`、`IS`），并按相同顺序恢复。重启时，ALPS 会在 `alps_load` 之前调用 `alps_init`，因此数组已经分配好了。

#### 多线程支持

以线程级并行运行时，多个克隆会在不同线程中同时运行，因此所有模块变量都必须声明为 `threadprivate`。这就是 `ising_mod` 中 `!$omp threadprivate` 这一行的作用。

## 运行移植后的程序

按照与 [Integration-02](../alpsize02#编译) 中 `hello` 示例相同的方式构建并运行：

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

参数文件 `ising_params` 定义了四个任务，它们的温度、晶格大小和扫描次数各不相同：

```
ALGORITHM = "ising"
{ TEMPERATURE = 2.5; MCS = 1000; INT = 1000; L=10; }
{ TEMPERATURE = 2.3; MCS = 900; INT = 1100; L=20; }
{ TEMPERATURE = 2.1; MCS = 800; INT = 1200; L=30; }
{ TEMPERATURE = 1.9; MCS = 700; INT = 1300; L=40; }
```

每个任务在开始时打印 `alps_init` 的诊断信息，结束时打印 `alps_finalize` 的诊断信息，例如：

```
 ----- alps_init(           0 ) -----
    TEMP =    2.50000000
    MCS =         1000
    INT =         1000
    L =           10
    SEED =    462229897.00000000
```

所有任务完成后，带有误差棒的 `Energy` 和 `Magnetization` 可观测量位于结果文件 `ising_params.task*.out.h5` 中。

## 接下来做什么？

至此，集成教程系列就完成了。完整列表请参见[本部分总览](../)。
