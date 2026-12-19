
---
title: "集成 01：CMake"
math: true
toc: true
weight: 2
aliases:
  - /documentation/codedev/usealps/
---

## CMake 是什么？ALPS 为什么使用它？

CMake 是一个跨平台的构建配置工具。与其手写 Makefile——那很快就会变成一堆平台相关的编译器和链接器选项——不如用一个简短、可移植的文件 **CMakeLists.txt** 来描述*要构建什么*，由 CMake 为您所在的平台生成实际的构建文件（在 Linux/macOS 上生成 Makefile，在 Windows 上生成 Visual Studio 工程等）。然后您只需依次运行 `cmake` 和 `make` 进行编译。

ALPS 本身就是用 CMake 构建的，并且随附了一套 CMake 配置文件，描述了如何查找并链接到它。为您自己的程序使用 CMake，可以直接复用这套基础设施，而无需自己去摸索正确的编译器和链接器选项。

本页将逐行讲解 [Integration-00](../alpsize00) 中使用的 `CMakeLists.txt`。如果您只想复制一份可用的示例然后继续往下走，请直接看下面的代码块；如果想理解每一行的作用，请继续阅读。

## CMakeLists.txt 的结构剖析

`CMakeLists.txt` 由三个部分组成：头部声明、导入 ALPS，以及要构建的目标（target）描述。以下是 [Integration-00](../alpsize00) 第 1 步中使用的完整文件；完整的源文件可在 [ALPS 仓库](https://github.com/ALPSim/ALPS)中获取：

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX)

find_package(ALPS CONFIG REQUIRED)

# rule for generating 'hello world' program
add_executable(hello hello.C)
target_link_libraries(hello PRIVATE ALPS::alps)
```

- **`cmake_minimum_required` / `project(alpsize LANGUAGES C CXX)`** — 声明该文件所适用的 CMake 版本并命名项目。`LANGUAGES C CXX` 启用 C 和 C++ 编译器：`hello.C` 本身只需要 C++，但本教程系列后面的步骤会加入一个 C 文件（`wolff.c`），因此同一模板同时启用两者。

- **`find_package(ALPS CONFIG REQUIRED)`** — 通过 ALPS 安装在 `share/alps` 中的 `ALPSConfig.cmake` 文件定位您的 ALPS 安装（参见下文的[运行 CMake](#运行-cmake)）。`REQUIRED` 使得在找不到 ALPS 时配置立即以清晰的错误失败，而不是等到编译或链接时才出错。

- **`add_executable(hello hello.C)` / `target_link_libraries(hello PRIVATE ALPS::alps)`** — 从 `hello.C` 构建名为 `hello` 的可执行文件，并将其链接到 `ALPS::alps` 目标。该目标携带 ALPS 所需的头文件路径、编译器设置和依赖库，因此您无需自己摸索正确的 `-I` 和 `-L` 选项。

## 运行 CMake

将 `ALPS_DIR` 设为 ALPS 安装目录下的 `share/alps` 目录，告诉 CMake ALPS 安装在哪里：

```bash
$ export ALPS_DIR=/path/to/alps/share/alps
$ cmake /path/to/your/source
[snip]
-- Configuring done
-- Generating done
-- Build files have been written to: /home/alps/tutorial
```

也可以在命令行中用 `-DCMAKE_PREFIX_PATH=/path/to/alps` 传入安装前缀。

{{< callout type="info" >}}
本页的示例直接在源码目录中运行 `cmake`（即*源码内*构建，例如 `cmake .`），这样可以让教程保持简单。但对于任何您打算持续开发的项目，建议改用*源码外*构建——新建一个独立的构建目录，并在其中运行 `cmake /path/to/source`——这样生成的文件就不会与源文件混在一起。
{{< /callout >}}

## 构建

CMake 会生成一个 Makefile；运行 `make` 来构建程序：

```bash
$ make
[100%] Building CXX object CMakeFiles/hello.dir/hello.C.o
Linking CXX executable hello
[100%] Built target hello
$ ./hello
hello, world
```

该教程目录附带一个 `hello.op` 文件，内容为预期输出 `hello, world`。后续步骤也附带 `.op` 文件，您可以将自己的输出与之比较。

## 接下来做什么？

理解了 `CMakeLists.txt` 的工作原理之后，请返回 [Integration-00：简介与概览](../alpsize00)，看看同样的 `cmake` / `make` 流程如何应用于从纯 C 一直到完全集成 ALPS 的 Wolff 团簇蒙特卡罗教程的每一步。
