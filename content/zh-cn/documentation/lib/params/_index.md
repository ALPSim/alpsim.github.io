---
title: "ALPS/Params 库"
description: "来自 ALPS Core Libraries 的参数类 ALPS::params：带类型和说明的程序参数，可从参数文件、INI 文件、命令行、XML、HDF5 和 Python 读取。"
weight: 9
---

`ALPS::params` 包含 [ALPS Core Libraries](https://github.com/ALPSCore/ALPSCore) 的参数类 `alps::params`（`<alps/params.hpp>`）。它从 ALPSCore 复制到 ALPS 中，包含在 3.1.0 版本里。构建在 mcbase 上的程序都通过它读取参数：杂质求解器 `hybridization`、`interaction`、`ct-hyb-segment` 和 `ctaux`，以及 `dca`、`maxent` 和用 `pyalps` 以 Python 编写的模拟。

较早的程序，如 `spinmc`、`loop`、`dirloop_sse`、`fulldiag` 和 `dmrg`，使用的是 `src/alps/legacy_parameters` 中的 `alps::Parameters`（见[通用](../general/intro)）。晶格库和模型库读取的也是 `alps::Parameters`。`dmft` 读取 `alps::Parameters`，只在报告未使用的参数时才把它转换为 `alps::params`。

## 定义和读取参数

程序要定义它读取的每个参数，给出类型、说明，必要时还有默认值。然后检查所有没有默认值的参数是否都已给出：

```cpp
#include <alps/params.hpp>
#include <alps/ngs/make_parameters_from_file.hpp>
#include <cstdlib>
#include <iostream>

int main() {
    // 读取 ALPS 参数文件
    alps::params parameters = alps::make_parameters_from_file("param.txt");
    // 定义程序读取的每个参数：类型、默认值（可选）、说明
    parameters.define<int>("L", "number of sites")
              .define<double>("J", 1.0, "coupling")
              .define<double>("T", "temperature");
    if (parameters.has_missing(std::cerr))
        return EXIT_FAILURE;
    parameters.has_unused(std::cerr);   // 对没有被定义的参数发出警告
    std::cout << "L = " << parameters["L"].as<int>()
              << ", J = " << parameters["J"].as<double>()
              << ", T = " << parameters["T"].as<double>() << "\n";
}
```

使用下面的参数文件 `param.txt`：

```text
LATTICE="chain lattice"
L=16
J=2
T=J/4
```

程序输出：

```text
The following arguments are supplied, but never referenced:
LATTICE = chain lattice
L = 16, J = 2, T = 0.5
```

参数文件的读取方式与较早的程序相同，因此 `T=J/4` 被计算为 0.5。`LATTICE` 给出了但没有被定义，所以 `has_unused` 把它列出来；求解器也会打印同样的警告。读取一个没有定义的参数会抛出异常。

mcbase 上的蒙特卡洛模拟把参数定义放在静态函数 `define_parameters()` 中，并在其中调用基类的同名函数。`alps::mcbase::define_parameters()` 定义 `SEED`（默认 42），MPI 适配器再加上 `Tmin` 和 `Tmax`，即两次检查完成比例之间间隔的下限和上限（以秒计）。

## 参数值的来源

| 来源 | 读取方式 |
| :--- | :--- |
| INI 文件、命令行 | `alps::params(filename)`、`alps::params(argc, argv)` |
| ALPS 参数文件（`L=10; T=2.25;`） | `alps::make_parameters_from_file(path)`，位于 `<alps/ngs/make_parameters_from_file.hpp>`；最多一个 `{ }` 块 |
| XML 作业文件（`<PARAMETERS>`） | `alps::make_parameters_from_xml(path)`，位于 `<alps/ngs/make_parameters_from_xml.hpp>` |
| `alps::Parameters` | `alps::make_parameters_from_deprecated(parameters)`，位于 `<alps/ngs/make_parameters_from_deprecated.hpp>` |
| HDF5 组 | `archive["/parameters"] >> parameters` |
| Python 字典 | `pyalps.ngs.params(dict)` 以及求解器的绑定 |

`alps::make_deprecated_parameters(parameters)` 做反向转换，得到晶格库和模型库读取的 `alps::Parameters`。这四个转换函数是 ALPS 自己添加的，位于 `src/alps/params/adapters`，编译进 `ALPS::alps`。

## 构建与链接

```cmake
find_package(ALPS CONFIG REQUIRED COMPONENTS params)
target_link_libraries(app PRIVATE ALPS::params)
```

使用上述转换函数的程序改为链接 `ALPS::alps`，它包含 `ALPS::params`。本页的示例就是这样针对 ALPS 开发版构建的。

## 源代码

ALPS 仓库中的 [`src/alps/params`](https://github.com/ALPSim/ALPS/tree/master/src/alps/params)。其 README 说明了各来源之间参数值如何转换、Python 接口，以及对 ALPSCore 代码所做的修改。
