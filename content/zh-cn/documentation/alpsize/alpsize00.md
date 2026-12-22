---
title: Integration-00 用户代码集成
math: true
toc: true
weight: 1
---

## 为什么要将现有程序与 ALPS 集成？

如果您已经有一个可运行的仿真代码，哪怕只是一个 C 或 C++ 文件，也无需重写它就能享受到 ALPS 带来的好处。用 CMake 构建它、将其链接到 ALPS 库，然后按需逐个引入所需的部分：**Parameters** 参数文件格式、**Alea** 测量与误差分析库、**Lattice** 晶格库，以及 **Parapack** 调度器。

调度器带来以下好处：

- 无需额外代码即可实现参数并行化：一个参数文件可以列出多组参数（例如多个温度），调度器会运行并管理所有这些任务。
- 同一个可执行文件可在笔记本电脑、集群或超级计算机上运行。
- 检查点与重启。
- 结果汇总，并自动估计统计误差。
- 对已并行化的代码进行多级并行化。
- 提供副本交换法等高级方法的现成适配器。

本教程从一个普通的 C 程序出发，每一步添加一项 ALPS 功能，这样您可以清楚地看到每一步改变了什么，以及原因何在。

## 示例：用 Wolff 算法模拟二维 Ising 模型

贯穿始终的示例是具有周期性边界条件的 $L \times L$ 二维方格 Ising 模型，使用 Wolff 单团簇蒙特卡洛算法进行模拟。

Wolff 算法不是像 Metropolis 算法那样每次翻转一个自旋，而是从一个随机的种子格点开始生长一个由同向自旋组成的*团簇*，每个同向近邻以概率

$$
p = 1 - e^{-2/T}
$$

（取 $J = k_B = 1$ 的单位）被加入团簇，然后将整个团簇一次性翻转。这能大幅减少相变附近的*临界慢化*；参见[经典蒙特卡洛教程](../../../start/mc)。程序测量磁化强度及其二阶矩和四阶矩，并由此计算 Binder 比 $\langle m^2\rangle^2/\langle m^4\rangle$，这是定位相变的标准工具。

整个教程中物理模型从未改变，因此各步骤之间的每一处差异都来自与 ALPS 的集成。

## 准备工作

{{< callout type="info" >}}
本教程需要 ALPS C++ SDK，可通过[从源码构建 ALPS](../../../start/source/)获得；pip 包不包含它。您应能熟练地在命令行中编译 C/C++ 代码。
{{< /callout >}}

每一步的源文件都位于 [ALPS 代码仓库](https://github.com/ALPSim/ALPS)中的 `tutorials/alpsize-00-make` 到 `tutorials/alpsize-09-scheduler` 目录。每个目录都可以独立编译；运行该步骤的命令之前，请先 `cd` 进入相应目录。大多数目录附带含预期输出的 `.op` 文件，便于比较。

## 教程：从纯 C 代码到完全集成 ALPS 的十个步骤

请按顺序完成以下步骤。每一步都基于前一步的代码，只改动下一个概念所需的部分。

### 第 0 步 — 使用普通 Makefile 编译

目录：`tutorials/alpsize-00-make`

这一步用一个手写的 Makefile 构建 `hello.C`。它尚未使用 ALPS，只是确认您的编译器可以正常工作。Makefile 规则如下：

```make
hello: hello.C
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $(LDFLAGS) -o $@ $< $(LDLIBS)
```

```bash
make
./hello
```

```text
hello, world
```

### 第 1 步 — 使用 CMake 打包

目录：`tutorials/alpsize-01-cmake`

这一步构建同一个 `hello.C`，但改为通过一个定位 ALPS 并链接到它的 `CMakeLists.txt` 完成。[Integration-01：使用 CMake 打包](../alpsize01)逐行讲解了这个文件。

将 `ALPS_DIR` 设为 ALPS 安装目录下的 `share/alps` 目录，以便 CMake 找到它，然后构建：

```bash
export ALPS_DIR=/path/to/alps/share/alps
cmake .
make
./hello
```

```text
hello, world
```

后续所有步骤都以同样方式构建（先 `cmake .`，再 `make`），因此下文只列出运行命令。

### 第 2 步 — 用纯 C 实现 Wolff 算法

目录：`tutorials/alpsize-02-original-c`

物理代码的起点是 `wolff.c`，一个完全不使用 ALPS 或 C++ 特性的自包含 C 语言 Wolff 算法实现。晶格大小（`L = 32`）、温度（`T = 2.2`）以及蒙特卡洛扫描次数都是硬编码的 `#define` 常量；近邻列表、团簇栈和自旋组态都是普通的 C 数组。许多研究代码最初就是这样的。

```bash
./wolff
```

```text
Magnetization = -0.002925
Magnetization^2 = 0.625430
Magnetization^4 = 0.408379
Binder Ratio of Magnetization = 0.957841
```

这些数值来自 C 库的 `rand()`，因此因平台而异。第 3 步和第 4 步输出相同的值。第 5 步换用了另一个随机数生成器，因此结果略有不同。

### 第 3 步 — 移植为惯用 C++

目录：`tutorials/alpsize-03-basic-cpp`

第 2 步中的 C 代码在行为不变的前提下转换为 C++：

- 将 `<math.h>` 替换为 `<cmath>`（其他 C 头文件同理替换为对应的 C++ 版本）
- 使用 `std` 命名空间
- 将 `printf`/`fprintf` 替换为 `std::cout`/`std::cerr`
- 改用 C++ 风格注释

```bash
./wolff
```

### 第 4 步 — 使用 C++ 标准模板库

目录：`tutorials/alpsize-04-stl`

原始 C 数组和手动管理被替换为自行管理内存的标准容器：

- `std::vector<>` 替代固定大小的近邻列表和自旋数组
- `std::stack<>` 替代手写的团簇栈

```bash
./wolff
```

### 第 5 步 — 使用 Boost C++ 库

目录：`tutorials/alpsize-05-boost`

两个 Boost 组件取代了手写代码：

- `<boost/array.hpp>`：固定长度数组，替代 4 元素的近邻结构体
- `<boost/random.hpp>`：Mersenne Twister 随机数生成器，替代 C 标准库中的 `rand()`

```bash
./wolff
```

```text
Magnetization = -0.000368834
Magnetization^2 = 0.626016
Magnetization^4 = 0.408456
Binder Ratio of Magnetization = 0.959457
```

请记住这些数值。物理模型和随机数种子都没有改变，因此同样的中心值会在第 6 步和第 7 步中再次出现。

### 第 6 步 — 使用 ALPS/parameters 读取参数

目录：`tutorials/alpsize-06-parameters`

硬编码常量（`L`、`T`、扫描次数、热化步数、随机数种子）现在通过 `alps::Parameters` 从 ALPS 参数文件中读取：

```cpp
alps::Parameters params(std::cin);
const int L = params.value_or_default("L", 32);
const double T = params.value_or_default("T", 2.2);
```

缺少某个参数时，`value_or_default` 会回退到原先硬编码的值。参数文件 `wolff.ip` 是纯文本：

```
L = 32
T = 2.2
```

```bash
./wolff <wolff.ip
```

```text
Magnetization = -0.000368834
Magnetization^2 = 0.626016
Magnetization^4 = 0.408456
Binder Ratio of Magnetization = 0.959457
```

`wolff.ip` 指定的 `L` 和 `T` 与之前相同，因此结果与第 5 步完全一致。

### 第 7 步 — 使用 ALPS/alea 测量可观测量

目录：`tutorials/alpsize-07-alea`

对磁化强度及其各阶矩的手动累加被 `alps::ObservableSet` 取代，它累加测量值并估计其统计误差：

```cpp
alps::ObservableSet measurements;
measurements << alps::RealObservable("Magnetization");
measurements << alps::RealObservable("Magnetization^2");
measurements << alps::RealObservable("Magnetization^4");
...
measurements["Magnetization"] << dsz;
```

Binder 比等派生量可以直接对 `alps::RealObsevaluator` 对象进行普通算术运算得到，Alea 会传播统计误差：

```cpp
alps::RealObsevaluator m2 = measurements["Magnetization^2"];
alps::RealObsevaluator m4 = measurements["Magnetization^4"];
alps::RealObsevaluator binder("Binder Ratio of Magnetization");
binder = m2 * m2 / m4;
```

```bash
./wolff <wolff.ip
```

```text
Binder Ratio of Magnetization: 0.959454 +/- 0.000919
Magnetization: -0.000368834 +/- 0.00213; tau = -0.381
    bin #1   : 32768    entries: error = 0.004371
    bin #2   : 16384    entries: error = 0.0027974
    ...
```

中心值与第 5 步一致，而 Alea 现在还通过自动分箱（binning）分析给出误差棒和自相关时间估计（`tau`）。

### 第 8 步 — 使用 ALPS/lattice 描述晶格

目录：`tutorials/alpsize-08-lattice`

手写的近邻表被 `alps::graph_helper<>` 取代，它根据 `LATTICE` 参数构建晶格：

```cpp
alps::graph_helper<> graph(params);
const int N = graph.num_sites();
...
for (alps::graph_helper<>::site_descriptor const& sn : boost::make_iterator_range(graph.neighbors(sc))) { ... }
```

晶格现在是一个参数而非代码，只需修改参数文件即可换用其他晶格。内置晶格请参见 [ALPS 晶格库](../../intro/latticehowtos)。

这一步还附带一个小型演示程序 `lattice.C`，它打印从 `lattice.ip` 读取到的几何结构：

```
LATTICE = "square lattice"
L = 4
```

```bash
./lattice <lattice.ip
```

```text
lattice name = square lattice
number of sites = 16
number of bonds = 32
...
```

```bash
./wolff <wolff.ip
```

```text
Binder Ratio of Magnetization: 0.958369 +/- 0.0011
...
```

正如预期，$4\times4$ 的周期性方格晶格有 16 个格点和 $16 \times 4 / 2 = 32$ 条键。Binder 比值与第 7 步略有不同，但在误差范围内一致。

### 第 9 步 — 与 ALPS/Parapack 调度器完全集成

目录：`tutorials/alpsize-09-scheduler`

在最后一步中，Parapack 调度器接管控制。`main` 只负责启动调度器：

```cpp
#include <alps/parapack/parapack.h>
int main(int argc, char** argv) { return alps::parapack::start(argc, argv); }
```

仿真移到一个 `Worker` 类（`wolff_worker.h`）中，由调度器按需调用其方法：

- 构造函数和 `init_observables` 负责设置仿真并注册可观测量
- `run` 执行一个单位的蒙特卡洛工作（这里是一次团簇更新）
- `is_thermalized` 和 `progress` 告诉调度器热化何时完成，以及运行进展到了哪里
- `save` 和 `load` 写入和读取检查点数据，从而使程序支持重启

```cpp
class wolff_worker : public alps::parapack::lattice_mc_worker<> {
  ...
  void run(alps::ObservableSet& obs) { ... }
  bool is_thermalized() const { return mcs >= MCTHRM; }
  double progress() const { return 1.0 * mcs / (MCTHRM + MCSTEP); }
  void save(alps::ODump& dp) const { dp << mcs << spin << sz; }
  void load(alps::IDump& dp) { dp >> mcs >> spin >> sz; }
};
```

Worker 从 `lattice_mc_worker` 继承晶格访问方法（`neighbors`、`num_sites`）和随机数方法（`random_01`）。一个 evaluator 类在运行结束后计算 Binder 比。两者都以 `ALGORITHM` 参数所选的名称注册到调度器：

```cpp
PARAPACK_REGISTER_WORKER(wolff_worker, "wolff");
PARAPACK_REGISTER_EVALUATOR(wolff_evaluator, "wolff");
```

参数文件 `wolff.ip` 现在列出三组参数，调度器会运行所有这些任务：

```
ALGORITHM = "wolff"
SEED = 93812
LATTICE = "square lattice"
L = 32
{ T = 2.2 }
{ T = 2.4 }
{ T = 2.6 }
```

```bash
./wolff <wolff.ip
```

```text
...
T = 2.2;
...
Binder Ratio of Magnetization: 0.95905 +/- 0.001
...
```

该目录还包含 `wolff_params`，它去掉了 `SEED` 并添加了 `NUM_CLONES = 16`，为每个温度运行 16 个独立副本（"clone"），以及一个最简的 `hello` Worker（`./hello <hello.ip`）。正式运行时，请先将参数文件转换为 XML，这样调度器会写出结果文件和检查点文件，并能恢复中断的运行：

```bash
parameter2xml wolff_params
./wolff wolff_params.in.xml
```

## 接下来做什么？

- Fortran 代码：[Integration-02：Fortran 入门](../alpsize02)和 [Integration-03：Fortran 应用程序开发](../alpsize03)。
- CMake 配置详解：[Integration-01：使用 CMake 打包](../alpsize01)。
