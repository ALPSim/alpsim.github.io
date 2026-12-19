---
title: "集成 01：CMake"
math: true
toc: true
weight: 2
aliases:
  - /documentation/codedev/usealps/
---

## CMake 是什么？ALPS 为什么使用它？

CMake 是一个跨平台的构建配置工具。您用一个简短、可移植的文件 **CMakeLists.txt** 描述*要构建什么*，由 CMake 为您所在的平台生成构建文件（例如在 Linux/macOS 上生成 Makefile）。

ALPS 本身用 CMake 构建，并会安装描述如何链接到它的 CMake 配置文件。CMake 项目可以直接使用这些文件，您无需自己摸索编译器和链接器选项。

## CMakeLists.txt 的结构剖析

ALPS 项目的 `CMakeLists.txt` 由三个部分组成：头部声明、导入 ALPS，以及要构建的目标（target）。以下是 [Integration-00](../alpsize00) 第 1 步的完整文件（[ALPS 仓库](https://github.com/ALPSim/ALPS)中的 `tutorials/alpsize-01-cmake`）：

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX)

find_package(ALPS CONFIG REQUIRED)

# rule for generating 'hello world' program
add_executable(hello hello.C)
target_link_libraries(hello PRIVATE ALPS::alps)
```

- **`cmake_minimum_required` / `project(alpsize LANGUAGES C CXX)`**：声明该文件所适用的 CMake 版本，命名项目，并启用 C 和 C++ 编译器。

- **`find_package(ALPS CONFIG REQUIRED)`**：通过 ALPS 安装在 `share/alps` 中的 `ALPSConfig.cmake` 文件定位您的 ALPS 安装（参见[运行 CMake](#运行-cmake)）。有了 `REQUIRED`，找不到 ALPS 时配置会以清晰的错误停止。

- **`add_executable(hello hello.C)` / `target_link_libraries(hello PRIVATE ALPS::alps)`**：从 `hello.C` 构建可执行文件 `hello`，并将其链接到 `ALPS::alps` 目标；该目标携带 ALPS 所需的头文件路径、编译器设置和依赖库。

## 运行 CMake

将 `ALPS_DIR` 设为 ALPS 安装目录下的 `share/alps` 目录，告诉 CMake ALPS 安装在哪里：

```bash
export ALPS_DIR=/path/to/alps/share/alps
cmake /path/to/your/source
```

```text
...
-- Configuring done (0.9s)
-- Generating done (0.0s)
-- Build files have been written to: /home/alps/tutorial
```

也可以在命令行中用 `-DCMAKE_PREFIX_PATH=/path/to/alps` 传入安装前缀。

{{< callout type="info" >}}
为保持简单，[Integration-00](../alpsize00) 直接在源码目录中运行 `cmake .`（即*源码内*构建）。对于您自己的项目，建议采用*源码外*构建：新建一个独立的构建目录，并在其中运行 `cmake /path/to/source`，这样生成的文件就不会与源文件混在一起。
{{< /callout >}}

## 构建

CMake 会生成一个 Makefile；运行 `make` 来构建程序：

```bash
make
```

```text
[ 50%] Building CXX object CMakeFiles/hello.dir/hello.C.o
[100%] Linking CXX executable hello
[100%] Built target hello
```

```bash
./hello
```

```text
hello, world
```

## 接下来做什么？

返回 [Integration-00](../alpsize00)，其中的每一步都使用这一 `cmake` / `make` 流程。
