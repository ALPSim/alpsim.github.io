
---
title: "随机数库"
description: "ALPS 随机数库"
weight: 1
---

- [多元正态分布](#multivariate-normal-distribution)
- [运行时多态的缓冲生成器类](#runtime-polymorphic-buffered-generator-classes)
- [并行随机数生成器](#parallel-random-number-generators)
- [SPRNG 并行随机数库的封装](#wrappers-to-the-sprng-parallel-random-number-library)

Random 库为 Boost Random 库提供了扩展，特别是多元正态分布和并行随机数生成器。

## 多元正态分布 {#multivariate-normal-distribution}

multivariate_normal_distribution 类模板实现了一个多元正态分布，用于生成相互关联的正态分布随机数。

多元正态分布随机数是由 n 个随机数组成的序列，其分布具有给定的均值 M(i) 和协方差矩阵 Cov(i,j)。

设计上的决定是不使用序列类型作为 `result_type`，而是保留底层的实数类型作为 `result_type`。因此，需要连续调用 n 次才能得到全部 n 个多元正态随机数。这样就无需选择某个特定的容器类型作为 `result_type`，同时仍然可以用例如 `std::generate` 来填充任意容器。

该分布的构造函数接受协方差矩阵 Cov = C C<sup>T</sup> 的 Cholesky 分解 C，以及均值向量 M。所用的算法首先生成一个由 n 个均值为 0、方差为 1 的正态分布随机数组成的向量 v，然后通过公式 M + C * v 计算多元随机数。

## 运行时多态的缓冲生成器类 {#runtime-polymorphic-buffered-generator-classes}

- [简介](#introduction)
- [示例 1：缓冲生成器](#example-1-a-buffered-generator)
- [示例 2：缓冲引擎](#example-2-a-buffered-engine)

### 简介 {#introduction}

`Boost.Random` 和 TR1 随机数库提供了许多高效的伪随机数生成器。这些伪随机数生成器遵循某种算法规则来生成看起来“足够”随机、可以代替真随机数使用的数。然而，由于这些“随机数”并非真正随机，在高精度蒙特卡罗模拟中使用时必须小心。经验表明，对于给定的应用，检验随机数生成器质量的唯一可靠方法是用不止一种随机数生成器重新进行计算。

为了便于在运行时切换随机数引擎，我们在此提供多态的生成器类。由于虚 `operator()` 的开销（即每生成一个数都需要一次虚函数调用）在高性能应用中是无法接受的，buffered_generator 使用虚函数 `fill_buffer` 一次生成不是一个而是一串数，然后通过内联的 `operator()` 从该缓冲区返回值，直到缓冲区耗尽。

我们提供一个抽象类模板 buffered_generator<ResultType>，以及一个使用给定生成器填充缓冲区的具体派生类模板 basic_buffered_generator<GeneratorType,ResultType>。

由于不同生成器的值域可能不同，为方便起见，我们另外提供一个随机数生成器类模板 buffered_uniform_01<RealType>（及其具体派生模板 basic_buffered_uniform_01<Engine,RealType>）。该模板通过提供 `min()` 和 `max()` 函数来建模均匀随机数生成器，因此可以与 `Boost.Random` 的任意分布一起使用。

### 示例 1：缓冲生成器 {#example-1-a-buffered-generator}

第一个示例展示了如何创建缓冲生成器并在模拟中使用它。

```cpp
#include <alps/random/buffered_generator.hpp>
#include <boost/random.hpp>
#include <iostream>

// 一个简单的模拟示例——实际中通常会复杂得多
double simulate(alps::buffered_generator<double>& gen)
{
    double sum=0;
    for (int i=0;i<100000;i++)
        sum += gen();
    return sum;
}

// 创建一个 buffered_generator
template <class RNG>
void simulate_it()
{
    typedef boost::variate_generator<RNG&,boost::normal_distribution<> > gen_type;
    RNG engine;
    alps::basic_buffered_generator<gen_type,double> 
        gen(gen_type(engine,boost::normal_distribution<>()));

    std::cout << simulate(gen) << std::endl;
}

// 用两种不同的生成器调用模拟
int main()
{
    simulate_it<boost::mt11213b>();
    simulate_it<boost::mt19937>();
}
```

### 示例 2：缓冲引擎 {#example-2-a-buffered-engine}
下一个示例将多态的 `buffered_uniform_01` 生成器用作均匀随机数生成引擎，以生成服从不同分布（均匀分布和正态分布）的变量。注意 buffered_generator 是 Generator 的模型，但不是 UniformRandomNumberGenerator 的模型，因此不能用作 `variate_generator` 中的引擎。

```cpp
#include <alps/random/buffered_uniform_01.hpp>
#include <boost/random.hpp>
#include <iostream>

// 一个简单的模拟示例——实际中通常会复杂得多
double simulate(alps::buffered_uniform_01<double>& gen)
{
    double sum=0;
    for (int i=0;i<100000;i++)
        sum += gen();

    typedef boost::variate_generator<alps::buffered_uniform_01<double>&,boost::normal_distribution<> > gen_type;
    gen_type gauss(gen,boost::normal_distribution<>());
    for (int i=0;i<100000;i++)
        sum += gauss();
    return sum;
}

// 创建一个 buffered_generator
template <class RNG>
void simulate_it()
{
    alps::basic_buffered_uniform_01<RNG> gen;
    std::cout << simulate(gen) << std::endl;
}

// 用两种不同的生成器调用模拟
int main()
{
    simulate_it<boost::mt11213b>();
    simulate_it<boost::mt19937>();
}
```

## 并行随机数生成器 {#parallel-random-number-generators}

- [并行随机数生成器简介](#introduction-to-parallel-random-number-generator)
- [并行均匀随机数生成器概念](#parallel-uniform-random-number-generator-concept)
- [命名参数接口](#named-parameters-interface)
- [并行播种函数](#parallel-seeding-functions)
- [可用的并行生成器](#parallel-random-number-generators-1)

### 并行随机数生成器简介 {#introduction-to-parallel-random-number-generator}

与单 CPU 上的模拟相比，并行机器上的随机模拟还面临一个额外的问题：我们需要的不只是一条随机数流，而是每个 CPU 各自一条互不相关的随机数流。由于存在拥有 65536 个 CPU 的大规模并行机器，这可能是一个艰巨的挑战。

[Scalable Parallel Pseudo Random Number Generators Library (SPRNG)](https://web.archive.org/web/20260213000904/http://sprng.org/) 是一个为解决这一挑战而设计的 C 库。正如 [SPRNG 论文](https://web.archive.org/web/20260213000904/http://sprng.org/Version1.0/paper/node7.html)中详细解释的那样，创建独立并行随机数流的方法有多种，例如对生成器进行参数化，或采用周期划分技术。

由于创建独立流的方法取决于所选的生成器，因此无法实现通用的播种方式，播种机制是特定于生成器的。不过，通用的接口是可行的。我们遵循 SPRNG 库的设计，除全局种子外还要求以下两个参数：

- `stream_number`：当前流的编号
- `total_streams`：所需流的总数

任何并行随机数生成器都必须保证：以相同的 `total_streams`、`global_seed` 值但不同的 `stream_number` 值创建的生成器，会产生相互独立且互不重叠的随机数序列。在并行应用中，通常选择节点编号作为 `stream_number`，节点总数作为 `total_streams`。

### 并行均匀随机数生成器概念 {#parallel-uniform-random-number-generator-concept}

并行均匀随机数生成器是 UniformRandomNumberGenerator 的细化，它提供的不是一条而是许多条相互独立的均匀随机数流（序列）。

在下表中，

- `X` 表示概念 ParallelUniformRandomNumberGenerator 的一个模型。
- `v` 是类型 `X` 的一个对象。
- `s` 是一个整数值。
- `num` 和 `total` 是满足 `num < total` 的无符号整数值。
- `first` 和 `last` 是值类型可转换为 `unsigned int` 的输入迭代器。`first` 必须是非 const 的。

以相同的 `total` 值但不同的 `num` 值播种的并行均匀随机数生成器，如果除 `v` 之外的所有其他参数都等价（在适用时包括范围 `[first, last)` 中的值），则必须产生相互独立且互不重叠的随机数序列。

**表 3.1. ParallelUniformRandomNumberGenerator 的要求**

| **表达式** | **返回类型** | **备注** |
| :------------- | :-------------- | :------- |
| `seed(v,num,total)` | `void` | 对 `v` 进行默认的并行播种 |
| `seed(v,num,total,s)` | `void` | 用种子 `s` 对 `v` 进行并行播种 |
| `seed(v,num,total,first,last)` | `void` | 用两个迭代器对 `v` 进行并行播种。其语义与用一对迭代器对 UniformRandomNumberGenerator 播种相同，唯一的区别是：当范围 `[first, last)` 中的元素相同、total 的值相同但 `num` 的值不同时，生成器将产生相互独立且互不重叠的随机数序列。 |

### 命名参数接口 {#named-parameters-interface}

为简化并行随机数生成器的播种，本库提供的生成器实现了命名参数接口：

**表 3.2. ParallelUniformRandomNumberGenerator 的命名参数接口**

| **表达式** | **返回类型** | **备注** |
| :------------- | :-------------- | :------- |
| `X::max_streams` | `int` | `X` 所能提供的独立流的最大数目 |
| `X(...)` | `X` | 使用下表给出的命名参数实参创建类型为 `X` 的对象 |
| `v.seed(...)` | `void` | 使用下表给出的命名参数实参为 `v` 播种 |
| `v.seed(first,last,...)` | `void` | 使用 `[first, last)` 给出的值范围以及下表给出的命名参数实参为 `v` 播种 |


所使用的参数如下：

**表 3.3. ParallelUniformRandomNumberGenerator 播种所用的命名参数**

| **参数名** | **默认值** | **合法值** |
| :----------------- | :---------- | :--------------- |
| `total_streams` | 1 | `0 <= total_streams < X::max_streams` |
| `stream_number` | 0 | `0 <= stream_number < total_streams` |
| `global_seed` | 0 |  |

以相同的 `total_streams`、`global_seed` 值但不同的 `stream_number` 值创建的并行均匀随机数生成器，将产生相互独立且互不重叠的随机数序列。

### 并行播种函数 {#parallel-seeding-functions}

头文件 [`alps/random/parallel/seed.hpp`](https://github.com/ALPSim/ALPS/blob/master/src/alps/random/include/alps/random/parallel/seed.hpp) 和 [`alps/random/parallel/mpi.hpp`](https://github.com/ALPSim/ALPS/blob/master/src/alps/random/include/alps/random/parallel/mpi.hpp) 提供了 ParallelUniformRandomNumberGenerator 概念所要求的并行播种函数的默认实现，以及一些额外的便利函数。

### 可用的并行生成器 {#parallel-random-number-generators-1}

ALPS Random 库在头文件 [`alps/random/parallel/lcg64.hpp`](https://github.com/ALPSim/ALPS/blob/master/src/alps/random/include/alps/random/parallel/lcg64.hpp) 和 [`alps/random/parallel/well.hpp`](https://github.com/ALPSim/ALPS/blob/master/src/alps/random/include/alps/random/parallel/well.hpp) 中包含一个 64 位线性同余生成器和 WELL 生成器。

64 位线性同余生成器模板 `alps::random::parallel::lcg64` 带有三个预定义的实例化 `lcg64a`、`lcg64b` 和 `lcg64c`，分别使用三种经过充分检验的乘数。与其他线性同余生成器一样，它使用递推关系 x(n+1) := (a * x(n) + c) mod m。在本实现中，m=2^64，而作为模板参数给出的乘数 a 在这三个生成器中各不相同。素数加法常数 c 根据流编号来选取，从而为每条流给出独立的序列。

由类模板 `alps::random::parallel::well` 的两个实例化 `well512a` 和 `well1024a` 提供的 WELL 生成器建模了一个并行均匀伪随机数生成器，其算法见 [Improved Long-Period Generators Based on Linear Recurrences Modulo 2, F. Panneton, P. L'Ecuyer and M. Matsumoto, submitted to ACM TOMS](https://doi.org/10.1145/1132973.1132974)。并行播种基于随机周期划分：

- 单种子方法调用一个伪随机数生成器（默认：`alps::lcg64a`），由它为 `total_streams` 个 WELL 生成器提供随机种子。
- 在迭代器方法中，所有 `total_streams` 个 WELL 生成器的状态向量都从一个缓冲区中填充。

## SPRNG 并行随机数库的封装 {#wrappers-to-the-sprng-parallel-random-number-library}

- [封装简介](#introduction-to-wrappers)
- [SPRNG 封装](#sprng-wrappers)
- [构建 SPRNG](#building-sprng)

### 封装简介 {#introduction-to-wrappers}

[Scalable Parallel Pseudo Random Number Generators Library (SPRNG)](https://web.archive.org/web/20260213000904/http://sprng.org/) 是使用最广泛、可移植性最好的并行随机数生成器 C 库。此头文件为 SPRNG 库中的生成器提供了符合 Boost.Random 和 TR1 规范的封装。

### SPRNG 封装 {#sprng-wrappers}

除了并行随机数生成器所要求的成员之外，SPRNG 封装还提供以下内容，其中 X 是某个 SPRNG 生成器的类型，v 是该类型的一个对象：


| **表达式** | **备注** |
| :------------- | :-------- |
| `X::sprng_type` | 表示 SPRNG 随机数生成器类型的整数 |
| `X::max_param` | 该生成器所允许的不同参数值的个数 |

命名参数遵循并行随机数生成器的约定，另外增加了一个命名参数。

| **参数名** | **默认值** | **合法值** |
| :----------------- | :---------- | :--------------- |
| parameter | 0 | `0 <= parameter < X::max_param` |

该参数用于对生成器进行参数化，例如在线性同余生成器中选择不同的乘数。种子相同但参数不同的生成器保证提供相互独立的随机数序列。由于 `max_param` 的值通常很小，这个额外参数的用途有限，一般来说，通过为 `stream_number` 参数使用不同的值来获得独立序列会更好。

下表列出了各种 SPRNG 生成器的常量的具体值：


| **SPRNG 生成器** | **sprng_type** | **max_streams** | **max_param** |
| :------------------ | :------------- | :-------------- | :------------ |
| `alps::random::sprng::lfg` | 0 | 2^31-1 | 11 |
| `alps::random::sprng::lcg` | 1 | 2^19 | 7 |
| `alps::random::sprng::lcg64` | 2 | 146138719 | 3 |
| `alps::random::sprng::cmrg` | 3 | 146138719 | 3 |
| `alps::random::sprng::mlfg` | 4 | 2^31-1 | 11 |
| `alps::random::sprng::pmlcg` | 5 | 2^30 | 1 |

类成员及其语义与并行随机数生成器概念中所定义的相同。

### 构建 SPRNG {#building-sprng}

SPRNG 封装是一个仅含头文件的库，但可执行文件需要与 SPRNG 库链接。SPRNG 库的源代码可以从 [SPRNG 网页](https://web.archive.org/web/20260213000904/http://sprng.org/)下载。

ALPS 使用 CMake 构建，既不构建 SPRNG，也不查找它；只会安装 `alps/random/sprng/` 中的封装头文件。要使用这些头文件，请自行构建 SPRNG，并将其头文件目录和库添加到你自己项目的构建中（例如在 CMake 中使用 `target_include_directories` 和 `target_link_libraries`）。

PMLCG 生成器还需要 [GMP](https://gmplib.org/) 库，此时也必须链接该库。
