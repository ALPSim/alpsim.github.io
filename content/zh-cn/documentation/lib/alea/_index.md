---
title: "ALPS/Alea 库"
description: "ALPS Alea 库"
weight: 6
---

有一系列函数可用于计算蒙特卡洛数据的统计性质。

通常，运行模拟时，结果用 Observable 类记录并保存在 HDF5 文件中。之后可以读取这些文件并计算统计性质，计算结果也可以写回文件。ALPS 仓库的 [tutorials/examples/alea](https://github.com/ALPSim/ALPS/tree/master/tutorials/examples/alea) 文件夹中有几个这样做的示例。

使用这个库的是 scheduler 和 parapack 框架上的程序。mcbase 上的程序改用较新的累加器；见[累加器与 ALEA v2](../accumulators)。

下面是可用函数的概览：

| **函数名** | **参数** | **选项** | **返回类型** |
| :---------------- | :-------------- | :---------- | :-------------- |
| `mean` | Timeseries | 无 | `AverageType` |
| `variance` | Timeseries | 无 | `AverageType` |
| `error` | Timeseries | uncorrelated, binning | `AverageType` |
| `autocorrelation` | Timeseries | _distance, _limit | `mctimeseries<AverageType>` |
| `exponential_autocorrelation_time` | Scalar MCTimeseries | _from & _to, _max & _min | `std::pair<AverageType, AverageType>` |
| `integrated_autocorrelation_time` | Scalar MCTimeseries, `std::pair<AverageType, AverageType>` | 无 | `AverageType` |
| `running_mean` | Timeseries | 无 | `mctimeseries<AverageType>` |
| `reverse_running_mean` | Timeseries | 无 | `mctimeseries<AverageType>` |

其中 `AverageType` 是 typename `average_type<ValueType>::type`，`Timeseries` 是 `mcdata<ValueType>`、`mctimeseries<ValueType>` 或 `mctimeseries_view<ValueType>` 之一，`Scalar MCTimeseries` 是 `mctimeseries<double>` 或 `mctimeseries_view<double>` 之一。

`mctimeseries<ValueType>` 和 `mctimeseries_view<ValueType>` 对象本质上是指向 `timeseries` 的 `boost::shared_ptr` 的封装。`mctimeseries` 类的构造函数会复制全部数据，而 `mctimeseries_view` 类的构造函数只创建一个引用。用函数 `cut_head` 和 `cut_tail` 可以方便地创建时间序列的视图：

| **函数名** | **参数** | **选项** | **返回类型** |
| :---------------- | :-------------- | :---------- | :-------------- |
| `cut_head` | Timeseries | _distance, _limit | `mctimeseries_view<ValueType>` |
| `cut_tail` | Timeseries | _distance, _limit | `mctimeseries_view<ValueType>` |


## 平均值
平均值
