---
title: Integration-02 Fortran 入门
math: true
toc: true
weight: 3
---

ALPS Fortran 让现有的 Fortran 仿真代码能够在 ALPS Parapack 调度器下运行。您需要具备 Fortran 基础知识，但不需要了解 C++。

ALPS Fortran 提供一个 C++ Worker 类 `alps::fortran_wrapper`，它接入调度器的方式与 [Integration-00 第 9 步](../alpsize00#第-9-步--与-alpsparapack-调度器完全集成)中手写的 `wolff_worker` 相同。只是它调用的不是 C++ 成员函数，而是您实现的一组固定的 Fortran 子例程（`alps_init`、`alps_run`、`alps_progress` 等）。您的程序因此获得与 C++ Worker [同样的好处](../alpsize00#为什么要将现有程序与-alps-集成)。

## 运行环境

- ALPS C++ SDK，可通过[从源码构建 ALPS](https://alps.comp-phys.org/start/source/)获得；pip 包不包含它。每次这样的构建都包含 Fortran 支持，无需单独下载或设置构建选项。
- Fortran 编译器（GNU、Intel 或 Fujitsu）。请使用与构建 ALPS 时相同的编译器。

您自己项目的 `CMakeLists.txt` 通过 `find_package(ALPS CONFIG REQUIRED COMPONENTS fortran)` 请求 Fortran 支持，并链接到 `ALPS::fortran` 目标（见 [Integration-03](../alpsize03#编辑-cmakeliststxt)）。

## 示例源代码

[ALPS 仓库](https://github.com/ALPSim/ALPS)包含两个 Fortran 示例：

- **`tutorials/alpsize-10-fortran-scheduler`**（"hello"）不执行任何计算。它读取参数文件并打印其内容，以确认参数确实传递到了您的 Fortran 代码。
- **`tutorials/alpsize-11-fortran-ising`**（"ising"）将一个遗留的 Fortran Ising 模型程序移植到 ALPS Fortran，是 [Integration-03](../alpsize03) 的主题。

本页构建并运行 `hello`。`ising` 示例的构建和运行方式与此相同。

### "hello" 应用程序

hello 应用程序由以下文件组成：

- `hello_impl.f90`：ALPS 会调用的 Fortran 子例程（`alps_init`、`alps_run` 等）
- `hello.C`：一个简短的 C++ 文件，将 `alps::fortran_wrapper` 注册到调度器并启动它（见[入口点](../alpsize03#入口点)）
- `hello_params`：一个 ALPS 参数文件
- `CMakeLists.txt`：构建配置

### 编译

下文中，`${ALPS_ROOT}` 是您的 ALPS 安装前缀，`${SAMPLES}` 是 ALPS 的 `tutorials/` 目录。

```bash
$ mkdir -p ${HOME}/alps_fortran_build/hello
$ cd ${HOME}/alps_fortran_build/hello
$ export ALPS_DIR=${ALPS_ROOT}/share/alps
$ cmake ${SAMPLES}/alpsize-10-fortran-scheduler
$ make
```

这会在构建目录中生成可执行文件 `hello`。

### 快速检查

要确认构建正常，可以像 [Integration-00 第 9 步](../alpsize00#第-9-步--与-alpsparapack-调度器完全集成)那样，通过标准输入把参数文件传给 `hello`：

```bash
$ ./hello <${SAMPLES}/alpsize-10-fortran-scheduler/hello_params
```

它应为 `hello_params`（见下文）中的五组参数各打印一段输出。

### 线程级并行化

1. **准备参数文件**

   用 `parameter2xml` 将参数文件转换为 XML。使用 XML 输入时，调度器会写出结果文件和检查点文件，并能恢复运行。

   ```bash
   $ cp ${SAMPLES}/alpsize-10-fortran-scheduler/hello_params .
   $ parameter2xml hello_params
   ```

   参数文件列出了五组参数，每个 `{ ... }` 块一组。调度器将它们各自作为一个独立的任务运行：

   ```
   ALGORITHM = "hello"
   { WORLD = "world"; X = 3.2; Y = 0; Z=defined }
   { WORLD = "alps"; X = -3.1; Y = 3*2 }
   { WORLD = "looper"; X = 0.001; Y = -100 }
   { WORLD = "japan"; X = 100.0; Y = 2 }
   { WORLD = "wistaria"; X = 3; Y = 0 }
   ```

2. **运行**

   ```bash
   $ ./hello --total-threads 4 hello_params.in.xml
   ```

   除非传入 `--total-threads`（一个数字或 `auto`），调度器只使用一个线程。它将各个任务分配到相应数量的「线程组」上。对于每个任务，`alps_init` 打印它读取到的 `X`、`Y` 和 `WORLD` 参数，以及 `Z` 是否已定义（只有第一组定义了）。第一个任务的输出如下（省略了时间戳；线程数取决于您的机器）：

   ```
   [...]: dispatching a new clone[1,1] on threadgroup[1]
    ----- OMP INFO -----
    MAX THREADS =            4
    NUM THREADS =            1
    THREAD ID =            0
    --------------------
     ##### alps_init() #####
      parameter X     =    3.2000000000000002
      parameter Y     =            0
      parameter WORLD = world
      defined parameter Z =            1
   [...]: clone[1,1] finished on threadgroup[1]
   ```

   在第二个任务中，`Y = 3*2` 被打印为 `6`：ALPS 参数解析器会对表达式求值。

   在同一目录中再次运行时，会发现任务已经完成，因而什么也不做。要重新开始，请删除 `hello_params.*` 文件并重复第 1 步。

### MPI 并行化

如果 ALPS 构建时启用了 MPI，请添加 `--mpi` 参数并用 `mpirun` 启动程序（下面是 Open MPI 的语法）。调度器随后会把任务分配到各个 MPI 进程上：

```bash
$ mpirun -np 4 -x OMP_NUM_THREADS=1 ./hello --mpi hello_params.in.xml
```

## 接下来做什么？

[Integration-03：Fortran 应用程序开发](../alpsize03)介绍各个 `alps_*` 子例程，并逐步将一个已有的 Fortran Ising 模型程序移植到 ALPS Fortran。
