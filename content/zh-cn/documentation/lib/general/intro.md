---
title: "简介"
description: "ALPS General 库简介"
weight: 1
---

这是被多个 ALPS 库共同使用的代码集合。这里提供的头文件和库应视为其他正式支持的库的实现细节，可能会在不另行通知的情况下改变。

我们希望把这个库中头文件的功能迁移到 Boost C++ 库这样的标准化库中，或者把其中一些组件拆分成面向特定领域的库。

欢迎提出想法、建议和贡献。如果你有兴趣使用这个库中的某些组件，请与我们联系，我们可以一起努力，把它做成合适的正式版本。

在源代码树中，这些头文件已不再位于同一个目录。下面每一组都注明了它现在所在的 `src/alps/` 目录。

- 配置
    - alps/config.h 包含配置选项。它不在源代码树中：配置 ALPS 时，CMake 由 `cmake/config/config.h.in` 生成它。

- 特征类（`utilities/`）
    - alps/type_traits/ 中的头文件（如 is_complex.hpp、element_type.hpp）包含标准库和 Boost 库中没有的类型特征。

- 字符函数（`utilities/`）
    - alps/cctype.h 包含 <cctype>，并取消定义某些实现忘记取消定义的有害宏。

- 位运算
    - alps/utility/bitops.hpp（仿照 Cray 内建函数的位运算）已弃用。3.1.0 版本仍会安装它，但开发版中已将其删除。

- 数学函数与函数对象（`numerics/`、`random/`）
    - alps/functional.h 包含标准库和 Boost 库中没有的数学函数对象。
    - alps/numeric/ 中的头文件（如 abs2.hpp、binomial.hpp）包含标准库和 Boost 库中没有的数学函数。
    - alps/random.h（位于 `random/`）包含随机打乱向量的函数和一个快速的带缓冲随机数生成器类。

- 参数及其求值的类（`utilities/`、`legacy_parameters/`、`expression/`）
    - alps/stringvalue.h（位于 `utilities/`）：能以字符串形式存储任意数值、布尔值或字符串值的类。
    - alps/parameter/parameters.h：按名称存储参数的类。
    - alps/parameter/parameterlist.h：Parameters 的集合。
    - alps/expression.h（位于 `expression/`）：对表达式做有限符号求值的 Expression 类。
    - 这些是较早的程序以及晶格库和模型库所用的参数。较新的程序使用 [Params 库](../../params)中带类型的参数。

- 固定容量的 STL 容器（`containers/`）
    - alps/fixed_capacity_vector.h：容量固定、符合 STL 规范的 vector 类。
    - alps/fixed_capacity_deque.h：容量固定、符合 STL 规范的 deque 类。
    - alps/fixed_capacity_traits.h：固定容量容器的特征类。
    - alps/fixed_capacity_fwd.h：固定容量容器的前向声明。
