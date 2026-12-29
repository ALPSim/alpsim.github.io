---
title: Integration-03 Fortran Application Development
math: true
toc: true
weight: 4
---

By implementing a small, fixed set of subroutines, you can run a Fortran program under the ALPS scheduler and use its parallelization, parameter handling and result aggregation. This page documents that subroutine interface and then ports an existing program, a two-dimensional Ising model Monte Carlo simulation written in 1993, to ALPS Fortran. It builds on the "hello" sample from [Integration-02](../alpsize02).

## Introduction to ALPS Fortran

The following figure shows the relationship between the ALPS system, ALPS Fortran, and a user Fortran program.

![ALPS Fortran module](../figs/fortranmodule.png)

ALPS Fortran is a thin C++ layer between the ALPS scheduler and your Fortran code. The scheduler calls ALPS Fortran, which calls the Fortran subroutines of your program, so ALPS controls a Fortran program (job scheduling, checkpointing, process control) just as it controls a C++ `Worker` class ([Integration-00, Step 9](../alpsize00#step-9--full-integration-with-the-alpsparapack-scheduler)). In the other direction, ALPS Fortran provides subroutines (`alps_get_parameter`, `alps_accumulate_observable`, …) that your Fortran code calls to use ALPS. You never write C++ beyond a few fixed lines.

## Call Flow

A run has three phases: **initialization**, the **computation loop**, and **finalization**.

![Call flow](../figs/callflow.png)

1. **Initialization.** ALPS calls `alps_init` once; your code typically reads its parameters there with `alps_get_parameter` and `alps_parameter_defined`. ALPS then calls `alps_init_observables`, where your code registers each measurement with `alps_init_observable`.
2. **Computation loop.** ALPS calls `alps_run` repeatedly, interleaved with `alps_is_thermalized` and `alps_progress`, until the progress reaches 1.0. Each `alps_run` call typically records its measurements with `alps_accumulate_observable`.
3. **Finalization.** ALPS calls `alps_save` (which writes checkpoint data with `alps_dump`) and `alps_finalize`.

This is the lifecycle of the `wolff_worker` C++ class from Integration-00, spread over Fortran subroutines:

| ALPS Fortran subroutine | Equivalent C++ `Worker` method (Integration-00, Step 9) |
| :----------------------- | :------------------------------------------------------- |
| `alps_init`               | constructor |
| `alps_init_observables`   | `init_observables` |
| `alps_run`                | `run` |
| `alps_progress`           | `progress` |
| `alps_is_thermalized`     | `is_thermalized` |
| `alps_save`               | `save` |
| `alps_load`               | `load` |
| `alps_finalize`           | destructor |

## Preparing the Fortran Source Code

A program that uses ALPS Fortran has two source files:

- A **C++ source file** that defines `main`.
- A **Fortran source file** that implements the subroutines required by ALPS Fortran.

### Entry Point

The C++ file is the same for every program except for four strings: the version, the copyright notice, and the names under which the worker and the evaluator are registered. The worker name is what the `ALGORITHM` parameter selects. This is `ising.C` from the example below:

```cpp
#include <alps/parapack/parapack.h>
#include "alps/fortran/fortran_wrapper.h"

PARAPACK_SET_VERSION("my version");
PARAPACK_SET_COPYRIGHT("my copyright");
PARAPACK_REGISTER_WORKER(alps::fortran_wrapper, "ising");
PARAPACK_REGISTER_EVALUATOR(alps::parapack::simple_evaluator, "ising");

int main(int argc, char** argv) { return alps::parapack::start(argc, argv); }
```

`alps::fortran_wrapper` is the Worker class provided by ALPS Fortran. It forwards each call from the scheduler (`run`, `is_thermalized`, and so on) to the Fortran subroutines you implement.

### Fortran Source Code

The Fortran file contains your calculation, organized into the required subroutines below. To read parameters, record results, or write checkpoints, it calls the subroutines provided by ALPS Fortran.

#### Required Subroutines

All of the following subroutines must be present; a missing one causes a link error. `template.f90` in `tutorials/alpsize-11-fortran-ising` contains empty versions of all of them to start from.

Each subroutine includes `alps/fortran/alps_fortran.h` and receives `caller`, an integer array that ALPS Fortran uses internally. **Do not modify `caller`.**

```fortran
subroutine alps_init(caller)
implicit none
include "alps/fortran/alps_fortran.h"
integer :: caller(2)

! --- your code here --- !
```

| Subroutine | Called | What it does |
| :--------- | :----- | :----------- |
| `alps_init(caller)` | once, before the calculation | Allocate arrays and read parameters. |
| `alps_init_observables(caller)` | once, after `alps_init` | Register the observables with `alps_init_observable`. |
| `alps_run(caller)` | repeatedly, until the progress reaches 1.0 | Do one unit of calculation. ALPS runs the iteration loop, so **do not write an outer loop here**. |
| `alps_progress(prgrs, caller)` | after each `alps_run` | Set `prgrs` (`real*8`, out). ALPS stops calling `alps_run` when `prgrs` ≥ 1.0. |
| `alps_is_thermalized(thrmlz, caller)` | after each `alps_run` | Set `thrmlz` (`integer`, out) to 0 while thermalizing and to 1 afterwards. ALPS keeps measurements only once it is 1. |
| `alps_save(caller)` | when ALPS writes a checkpoint | Write the data needed for a restart with `alps_dump`. |
| `alps_load(caller)` | once, on restart, after `alps_init` | Read the checkpoint data back with `alps_restore`. |
| `alps_finalize(caller)` | once, after the calculation | Deallocate arrays and release other resources. |

With thread-level parallelism, `alps_run`, `alps_progress`, `alps_is_thermalized` and `alps_save` run on several threads at once and must be thread-safe.

#### Subroutines Provided by ALPS Fortran

Your code calls these subroutines to use ALPS. The last argument of each is `caller`; pass on the `caller` you received.

The `type` argument is one of the constants defined in `alps_fortran.h`: `ALPS_CHAR` (a string), `ALPS_INT`, `ALPS_LONG`, `ALPS_REAL`, and `ALPS_DOUBLE_PRECISION`.

---

**`alps_get_parameter(data, name, type, caller)`**

| **Type**  | **Name**   | **I/O** | **Meaning** |
| :-------- | :--------- | :------ | :---------- |
| —         | data       | out | variable to receive the parameter value |
| character | name(\*)   | in  | parameter name |
| integer   | type       | in  | data type constant |

Reads a named parameter from the ALPS parameter file into `data`. Typically called inside `alps_init`.

---

**`alps_parameter_defined(res, name, caller)`**

| **Type**  | **Name**   | **I/O** | **Meaning** |
| :-------- | :--------- | :------ | :---------- |
| integer   | res        | out | 1 if the parameter is defined, 0 if not |
| character | name(\*)   | in  | parameter name |

Returns whether the named parameter is present in the parameter file. Typically used in `alps_init` to handle optional parameters.

---

**`alps_init_observable(count, type, name, caller)`**

| **Type**  | **Name**   | **I/O** | **Meaning** |
| :-------- | :--------- | :------ | :---------- |
| integer   | count      | in | number of elements in the observable |
| integer   | type       | in | data type constant |
| character | name(\*)   | in | name to register the observable under |

Registers a named observable. Called inside `alps_init_observables`. `type` and `count` determine the observable type:

| **type** | **count** | **Observable type** |
| :------- | :-------- | :------------------ |
| ALPS_INT                | 1   | IntObservable |
| ALPS_INT                | > 1 | IntVectorObservable |
| ALPS_REAL               | 1   | RealObservable |
| ALPS_REAL               | > 1 | RealVectorObservable |
| ALPS_DOUBLE_PRECISION   | 1   | RealObservable |
| ALPS_DOUBLE_PRECISION   | > 1 | RealVectorObservable |

---

**`alps_accumulate_observable(data, count, type, name, caller)`**

| **Type**  | **Name**   | **I/O** | **Meaning** |
| :-------- | :--------- | :------ | :---------- |
| —         | data       | in  | value(s) to record |
| integer   | count      | in  | number of elements |
| integer   | type       | in  | data type constant |
| character | name(\*)   | in  | name of the observable to store into |

Records a measurement in a named observable. Called inside `alps_run`. `name` and `count` must match those used in `alps_init_observable`; `type` gives the type of `data` (for example `ALPS_DOUBLE_PRECISION` for a `real*8` variable).

---

**`alps_dump(data, count, type, caller)`**

| **Type**  | **Name**  | **I/O** | **Meaning** |
| :-------- | :-------- | :------ | :---------- |
| —         | data      | in  | data to save |
| integer   | count     | in  | number of elements |
| integer   | type      | in  | data type constant |

Writes data to the checkpoint. Called inside `alps_save`.

---

**`alps_restore(data, count, type, caller)`**

| **Type**  | **Name**  | **I/O** | **Meaning** |
| :-------- | :-------- | :------ | :---------- |
| —         | data      | out | storage location for loaded data |
| integer   | count     | in  | number of elements |
| integer   | type      | in  | data type constant |

Reads data from the checkpoint. Called inside `alps_load`. Restore the data in the order in which `alps_dump` saved it.

---

### Editing the CMakeLists.txt

The `CMakeLists.txt` follows the pattern explained in [Integration-01](../alpsize01), extended for Fortran. This is the file of the Ising example; replace `alpsize`, `ising`, `ising.C` and `ising_impl.f90` with the names of your project:

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX Fortran)

find_package(ALPS CONFIG REQUIRED COMPONENTS fortran)
find_package(OpenMP REQUIRED COMPONENTS Fortran)

# rule for generating ising program
add_executable(ising ising.C ising_impl.f90)
target_link_libraries(ising PRIVATE ALPS::fortran OpenMP::OpenMP_Fortran)
```

{{< callout type="warning" >}}
Don't forget `Fortran` in `LANGUAGES`. Without it, CMake enables no Fortran compiler and `find_package(OpenMP ... Fortran)` fails. `COMPONENTS fortran` is optional: the SDK always provides the `ALPS::fortran` target.
{{< /callout >}}

## Porting an Existing Fortran Program

This section ports the Ising model program `ising_original.f` to ALPS Fortran. All files are in `tutorials/alpsize-11-fortran-ising` in the [ALPS repository](https://github.com/ALPSim/ALPS):

- `ising_original.f`: the original program
- `ising_impl.f90`: the finished port, quoted below
- `template.f90`: empty versions of all required subroutines, the starting point for a new port
- `ising.C` and `CMakeLists.txt`: the [entry point](#entry-point) and [build configuration](#editing-the-cmakeliststxt) shown above

The structure of the original code is:

| Lines   | Processing |
| :------ | :--------- |
| 5–16     | Variable declaration and initialization |
| 17–32   | Array element initialization |
| 33–55   | Main loop |
| 34–42   | Calculation |
| 44      | Thermalization check |
| 45–54   | Saving results |
| 56–66   | Results output |

### Porting the Fortran Code

Each block of `ising_original.f` moves into one of the ALPS Fortran subroutines.

#### Variable Declaration

The variables of `ising_original.f` move into a module, so that all subroutines can access them.

- Before porting:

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

- After porting:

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

`IP`, `IM`, `IS`, and `P` are allocated in `alps_init`, so their sizes are not fixed here. The parameter values are read from the parameter file at run time. Array `A`, which accumulated the results, is replaced by ALPS observables. `K` now counts the calls to `alps_run`. The `threadprivate` line is explained in [Multi-thread Support](#multi-thread-support).

#### Initialization

The array setup of the original code becomes `alps_init`, which also reads the parameters with `alps_get_parameter`. The observables are registered in `alps_init_observables`.

- Before porting:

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

- After porting (`alps_init`):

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

The `alps_get_parameter` calls replace the hard-coded `DATA` statements, and the array setup is unchanged. The `write` statements print the OpenMP thread number and the parameters as a diagnostic. `WORKER_SEED` is the seed that ALPS gives to each run. It depends on `SEED` in the parameter file; without `SEED`, it differs from one start of the program to the next.

- After porting (`alps_init_observables`):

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

The observables `"Energy"` and `"Magnetization"` replace array `A`, in which the original code accumulated sums and sums of squares by hand.

#### Calculation and Saving Results

The original code iterates in a `DO` loop. After porting, `alps_run` performs one iteration per call, and ALPS calls it until `alps_progress` returns ≥ 1.0.

- Before porting:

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

- After porting (`alps_run`):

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

The inner loops are those of the original. The outer `DO 30 K=1,MCS+INT` loop is gone, and `K = K + 1` counts the calls instead. `alps_accumulate_observable` records the results, replacing the sums in `A(1)`–`A(4)`.

The random numbers come from `erand48` in the C library. Unlike `drand48`, it keeps its state in a variable of the program, `XSEED`, so that each thread has its own sequence and `alps_save` can store it. `Energy` is the sum of $s_i s_j$ over the bonds, that is, minus the energy for $J = 1$.

- After porting (`alps_progress`):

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

Once `prgrs` ≥ 1.0 (that is, `K` ≥ `INT + MCS`), ALPS stops calling `alps_run`.

#### Thermalization Check

The thermalization check inside the main loop becomes a separate subroutine.

- Before porting:

  ```fortran
  44         IF(K.LE.INT) GOTO 30
  ```

- After porting (`alps_is_thermalized`):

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

#### Output and Post-processing

ALPS handles output and post-processing, so the output code of the original program is dropped.

- Before porting:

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

- After porting: no code required. The scheduler writes the `Energy` and `Magnetization` observables to ALPS result files (see [Running the Ported Program](#running-the-ported-program)).

#### Finalization

The original code uses static arrays and needs no cleanup. After porting, `alps_finalize` deallocates the arrays (and prints the same diagnostic as `alps_init`):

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

#### Restart Support

The original code has no restart support. `alps_save` and `alps_load` add it:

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

Only the variables needed to resume (`K`, `XSEED`, `IS`) are saved, and they are restored in the same order. On a restart, ALPS calls `alps_init` before `alps_load`, so the arrays are already allocated.

#### Multi-thread Support

With thread-level parallelism, several clones run at the same time in different threads, so all module variables must be declared `threadprivate`. That is the purpose of the `!$omp threadprivate` line in `ising_mod`.

## Running the Ported Program

Build and run it like the `hello` sample in [Integration-02](../alpsize02#compiling):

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

The parameter file `ising_params` defines four tasks that differ in temperature, lattice size and sweep counts:

```
ALGORITHM = "ising"
{ TEMPERATURE = 2.5; MCS = 1000; INT = 1000; L=10; }
{ TEMPERATURE = 2.3; MCS = 900; INT = 1100; L=20; }
{ TEMPERATURE = 2.1; MCS = 800; INT = 1200; L=30; }
{ TEMPERATURE = 1.9; MCS = 700; INT = 1300; L=40; }
```

Each task prints the diagnostic from `alps_init` when it starts and from `alps_finalize` when it ends, for example:

```
 ----- alps_init(           0 ) -----
    TEMP =    2.50000000
    MCS =         1000
    INT =         1000
    L =           10
    SEED =    462229897.00000000
```

When all tasks have finished, the `Energy` and `Magnetization` observables, with error bars, are in the result files `ising_params.task*.out.h5`.

## What's Next?

This completes the integration tutorials. See the [section overview](../) for the full list.
