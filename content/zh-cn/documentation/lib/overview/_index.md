---
title: "概览"
description: "ALPS 代码地图：源码树的组织方式，从 Python 包和模拟程序，到框架、核心库以及外部软件包。"
weight: 1
toc: true
---

ALPS 源码树（[ALPSim/ALPS](https://github.com/ALPSim/ALPS)）分为五层构建，每一层都使用其下方的一层：

1. **如何调用 ALPS**：Python 包 `pyalps`、命令行工具以及教程。
2. **模拟程序**：每种方法对应一个可执行程序，例如 `loop`、`dirloop_sse`、`fulldiag`、`dmrg` 或 `dmft`。
3. **框架**：程序赖以构建的底层机制。它负责读取参数、运行任务、保存检查点并汇总测量结果。
4. **核心库**：晶格、模型、统计、参数、HDF5 与 XML 输入输出以及数值计算，为所有程序所共享。
5. **外部软件包**：Boost、HDF5、BLAS 和 LAPACK、Eigen，以及 MPI 等可选软件包。

本地图展示的是当前开发版本（`master` 分支）。3.1.0 版本的结构与之相同；在差异重要之处会加以说明。

{{< code-map >}}

## 如何阅读本地图

- 程序的颜色表示驱动它的框架。大多数较早的程序使用 **scheduler**；`loop` 和 `simplemc` 使用 **parapack**；连续时间杂质求解器使用 ALPSCore 的 **mcbase**。`dmft`、`dca`、`maxent` 和 `checksign` 有各自的主循环。
- 带虚线边框的程序仍保留在源码树中，但不会被构建：`src/apps/qmc/sse` 和 `sse2`（旧的 SSE 代码；`dirloop_sse` 由 `sse4` 构建）以及 `diag/fulldiagfqhe`。
- `dmft` 运行自洽循环，并在每次迭代中将杂质求解器（`hirschfye`、`hybridization`、`interaction` 或 `ct-hyb-segment`）作为独立程序启动。内置于 `dmft` 中的 CT-INT 求解器是较早的 scheduler 版本（`qmc/interaction_expansion`）；独立的 `interaction` 程序则使用基于 mcbase 的 `interaction_expansion2`。`dca` 对团簇做同样的事情，通常配合 `ctaux` 使用。
- `ctaux` 是在 3.1.0 版本之后加入的。
- 晶格和模型是数据而非代码：晶格库和模型库读取 `lattices.xml` 和 `models.xml`（位于 `src/alps/resources`），或通过 `LATTICE_LIBRARY` 和 `MODEL_LIBRARY` 指定的您自己的文件。正因如此，同一组参数可用于所有支持该模型的程序。

## 库 {#libraries}

核心库位于 `src/alps/`。每个目录要么构建自己的 CMake 目标，要么并入汇总目标 `ALPS::alps`；仓库中的 `src/alps/README.md` 给出了完整列表。

| 目录 | 内容 | CMake 目标 | 本站页面 |
| :--- | :--- | :--- | :--- |
| `utilities/`, `containers/` | 通用辅助工具、类型特征（type traits）、信号处理、固定大小容器 | `ALPS::utilities`, `ALPS::containers` | [通用](../general) |
| `random/` | 随机数生成器及其工厂 | `ALPS::alps` | [随机数](../random) |
| `xml/` | XML 解析与输出 | `ALPS::xml` | [解析器](../parser) |
| `alea/` | 蒙特卡洛测量、分箱（binning）与误差分析，供 scheduler 和 parapack 上的程序使用 | `ALPS::alps` | [Alea](../alea) |
| `accumulators/`, `aleav2/` | 来自 ALPSCore 的同类功能，供 mcbase 及其上的程序使用；ALEA v2 目前尚未在 ALPS 中使用 | `ALPS::accumulators`, `ALPS::aleav2` | [累加器与 ALEA v2](../accumulators) |
| `graph/`, `lattice/` | 图与晶格 | `ALPS::headers`, `ALPS::alps` | [`alps/graph` 头文件](https://github.com/ALPSim/ALPS/tree/master/src/alps/graph/include/alps/graph) |
| `model/`, `expression/` | 量子晶格模型及描述它们所用的表达式 | `ALPS::headers`, `ALPS::alps` | [模型](../model) |
| `hdf5/` | 面向 C++ 类型的 HDF5 归档 | `ALPS::hdf5` | [HDF5](../hdf5) |
| `params/`, `legacy_parameters/` | 来自文本、XML、HDF5 和 Python 的参数 | `ALPS::params`, `ALPS::alps` | [参数](../params)、[通用](../general/intro) |
| `osiris/` | 检查点的序列化 | `ALPS::osiris` | |
| `numerics/`, `numeric_io/`, `ietl/` | 矩阵与向量、它们的 HDF5 输入输出、迭代本征值求解器 | `ALPS::numerics`, `ALPS::numeric_io`, `ALPS::headers` | |
| `gf/` | 定义在频率、时间和指标网格上的格林函数 | `ALPS::gf` | [格林函数](../gf) |
| `scheduler/`, `parapack/`, `mc/` | 各个框架 | `ALPS::alps`, `ALPS::mc` | |
| `input/`, `solvers/` | 各程序的参数解析器、共享的求解器声明 | `ALPS::alps`, `ALPS::solver_headers` | |
| `cli/`, `fortran/`, `plotting/` | 命令行解析、与 Fortran 代码的桥接、绘图输出 | `ALPS::cli`, `ALPS::fortran`, `ALPS::headers` | |
| `resources/` | `lattices.xml`、`models.xml` 以及 XML 样式表 | 安装的数据文件 | [晶格](../../intro/latticehowtos)、[模型](../../intro/modeldef) |

`ALPS::alps` 链接了各个独立的运行时库（utilities、HDF5、params、XML、命令行、accumulators、mcbase、Osiris），因此链接 `ALPS::alps` 的程序会获得所有这些库。`maxent` 是个例外：它只链接自己所需的基础库。

## 程序

程序位于 `src/apps/`。每个程序都在 [方法](../../methods) 下的相应页面中有介绍。

| 目录 | 程序 | 框架 |
| :--- | :--- | :--- |
| `mc/spins`, `mc/simple` | [`spinmc`](../../methods/spinmc), `simplemc` | scheduler, parapack |
| `qmc/looper` | `loop` | parapack |
| `qmc/sse4` | [`dirloop_sse`](../../methods/qmc/sse) | scheduler |
| `qmc/worms` | [`worm`](../../methods/qmc/worm) | scheduler |
| `qmc/qwl` | [`qwl`](../../methods/qmc/qwl) | scheduler |
| `diag/fulldiag`, `diag/sparsediag` | [`fulldiag`](../../methods/ed/fulldiag), [`sparsediag`](../../methods/ed/sparsediag) | scheduler |
| `dmrg` | [`dmrg`](../../methods/dmrg/dmrg) | scheduler |
| `dmft/qmc` | [`dmft`](../../methods/dmft/dmft), `hirschfye`, `hybridization`, `interaction`, `ct-hyb-segment` | 自有驱动；scheduler；mcbase |
| `dmft/ctaux`, `dmft/dca` | `ctaux`, [`dca`](../../methods/dmft/dca) | mcbase；自有驱动 |
| `dmft/opendf` | [`opendf_run`, `opendf`](../../methods/dmft/opendf), `opendf_atomic` | 无 |
| `maxent` | `maxent` | 自有驱动 |

有几个程序带有对应的 `*_evaluate` 程序，用于从输出文件重新计算结果：`spinmc_evaluate`、`worm_evaluate`、`qwl_evaluate` 和 `fulldiag_evaluate`。

## 工具

命令行工具位于 `src/tools/`：

| 目录 | 工具 |
| :--- | :--- |
| `parameters/` | `parameter2xml`, `parameter2hdf5`, `p2h5`：将参数文件转换为 XML 作业或 HDF5 |
| `xml/` | `alps-xml`：XML 输出的绘图、转换与提取 |
| `archive/` | `archive`, `txt2archive`, `xml2archive`：将结果收集到归档中 |
| `lattice/` | `lattice2xml`, `printgraph`：输出某个晶格，或某组参数所生成的图 |
| `scheduler/`, `parapack/` | `convert2xml`, `compactrun`, `snap2vtk`, `pevaluate`, `poutput`：处理这两个框架的输出 |
| `fcidump/` | `alps2fcidump`：以 FCIDUMP 格式导出模型 |
| `diagnostics/` | `pconfig`：打印 ALPS 与 Boost 的版本，以及 ALPS 的构建地点和时间 |

## `pip install pyalps` 包含哪些内容

该 Python 包是第 1 层到第 4 层的完整构建：

| 包中的文件夹 | 层 | 内容 |
| :--- | :--- | :--- |
| `bin/` | 第 2 层，以及部分第 1 层 | 模拟程序和 `*_evaluate` 程序，以及部分工具（`parameter2xml`、`printgraph`、`convert2xml`、`snap2vtk`、`alps2fcidump`） |
| `lib/` | 第 3 层和第 4 层 | C++ 库（`libalps`、`libalps_hdf5`、`libalps_params` 等） |
| `xml/` | 第 4 层 | `lattices.xml`、`models.xml` 以及样式表 |
| `_ext/` | 第 1 层 | 编译好的 Python 扩展模块（HDF5、ALEA、mcbase、CT-QMC 求解器、MaxEnt） |

`import pyalps` 会将环境变量 `ALPS_XML_PATH` 设为 `xml/` 文件夹，使其启动的程序能够找到晶格文件和模型文件。若要改为在终端中运行这些程序，请自行设置 `ALPS_XML_PATH`，并将 `bin/` 添加到 `PATH`；`dmft` 还需要将 `ALPS_BIN_PATH` 设为 `bin/`，才能找到其杂质求解器。
