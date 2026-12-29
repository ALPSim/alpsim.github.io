---
title: "ALPS/Alea ライブラリ"
description: "ALPS Alea ライブラリ"
weight: 6
---

モンテカルロデータの統計的性質を計算するための関数が多数用意されています。

一般に、シミュレーションの実行中、結果は Observable クラスで記録され、HDF5 ファイルに保存されます。これらのファイルを後で読み込んで統計的性質を計算でき、その結果をファイルに書き戻すこともできます。その方法の例が、ALPS リポジトリの [tutorials/examples/alea](https://github.com/ALPSim/ALPS/tree/master/tutorials/examples/alea) フォルダーにいくつかあります。

このライブラリは scheduler と parapack フレームワーク上のプログラムで使われています。mcbase 上のプログラムは代わりに新しいアキュムレータを使います。[アキュムレータと ALEA v2](../accumulators) を参照してください。

利用できる関数の概要は次のとおりです。

| **関数名** | **引数** | **オプション** | **戻り値の型** |
| :---------------- | :-------------- | :---------- | :-------------- |
| `mean` | Timeseries | なし | `AverageType` |
| `variance` | Timeseries | なし | `AverageType` |
| `error` | Timeseries | uncorrelated, binning | `AverageType` |
| `autocorrelation` | Timeseries | _distance, _limit | `mctimeseries<AverageType>` |
| `exponential_autocorrelation_time` | Scalar MCTimeseries | _from & _to, _max & _min | `std::pair<AverageType, AverageType>` |
| `integrated_autocorrelation_time` | Scalar MCTimeseries, `std::pair<AverageType, AverageType>` | なし | `AverageType` |
| `running_mean` | Timeseries | なし | `mctimeseries<AverageType>` |
| `reverse_running_mean` | Timeseries | なし | `mctimeseries<AverageType>` |

ここで `AverageType` は typename `average_type<ValueType>::type`、`Timeseries` は `mcdata<ValueType>`、`mctimeseries<ValueType>`、`mctimeseries_view<ValueType>` のいずれか、`Scalar MCTimeseries` は `mctimeseries<double>` または `mctimeseries_view<double>` です。

`mctimeseries<ValueType>` と `mctimeseries_view<ValueType>` のオブジェクトは、本質的には `timeseries` を指す `boost::shared_ptr` をラップしたものです。`mctimeseries` クラスのコンストラクタはデータ全体をコピーしますが、`mctimeseries_view` クラスのコンストラクタは参照を作るだけです。時系列のビューは関数 `cut_head` と `cut_tail` で簡単に作れます。

| **関数名** | **引数** | **オプション** | **戻り値の型** |
| :---------------- | :-------------- | :---------- | :-------------- |
| `cut_head` | Timeseries | _distance, _limit | `mctimeseries_view<ValueType>` |
| `cut_tail` | Timeseries | _distance, _limit | `mctimeseries_view<ValueType>` |


## 平均
平均
