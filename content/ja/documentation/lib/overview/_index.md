---
title: "概要"
description: "ALPS のコードマップ：Python パッケージとシミュレーションプログラムから、フレームワーク、コアライブラリ、外部パッケージまで、ソースツリーの構成を示します。"
weight: 1
toc: true
---

ALPS のソースツリー（[ALPSim/ALPS](https://github.com/ALPSim/ALPS)）は 5 つの層で構成されています。各層はその下の層を利用します。

1. **ALPS の呼び出し方**：Python パッケージ `pyalps`、コマンドラインツール、チュートリアル。
2. **シミュレーションプログラム**：`loop`、`dirloop_sse`、`fulldiag`、`dmrg`、`dmft` など、手法ごとに 1 つの実行ファイル。
3. **フレームワーク**：プログラムの土台となる仕組み。パラメータを読み込み、タスクを実行し、チェックポイントを保存し、測定結果を集計します。
4. **コアライブラリ**：格子、模型、統計、パラメータ、HDF5 と XML の入出力、数値計算。すべてのプログラムが共有します。
5. **外部パッケージ**：Boost、HDF5、BLAS と LAPACK、Eigen、および MPI などの任意のパッケージ。

このマップは現在の開発版（`master` ブランチ）を示しています。リリース 3.1.0 も同じ構成で、違いがある箇所はその都度注記しています。

{{< code-map >}}

## マップの読み方

- プログラムの色は、そのプログラムを駆動するフレームワークを表します。古いプログラムの多くは **scheduler** を、`loop` と `simplemc` は **parapack** を、連続時間不純物ソルバーは ALPSCore の **mcbase** を使います。`dmft`、`dca`、`maxent`、`checksign` は独自のメインループをもちます。
- 破線の枠で囲まれたプログラムは、ソースツリーには残っていますがビルドされません：`src/apps/qmc/sse` と `sse2`（旧 SSE コード。`dirloop_sse` は `sse4` からビルドされます）、および `diag/fulldiagfqhe` です。
- `dmft` は自己無撞着ループを実行し、各反復で不純物ソルバー（`hirschfye`、`hybridization`、`interaction`、`ct-hyb-segment` のいずれか）を別プログラムとして起動します。`dmft` に組み込まれている CT-INT ソルバーは scheduler を使う旧版（`qmc/interaction_expansion`）で、単体の `interaction` プログラムは mcbase 上の `interaction_expansion2` を使います。`dca` はクラスターに対して同じことを行い、通常は `ctaux` を使います。
- `ctaux` はリリース 3.1.0 の後に追加されました。
- 格子と模型はコードではなくデータです。格子ライブラリと模型ライブラリは `lattices.xml` と `models.xml`（`src/alps/resources` にあります）、または `LATTICE_LIBRARY` と `MODEL_LIBRARY` で指定した独自のファイルを読み込みます。そのため、1 つのパラメータセットが、その模型に対応するすべてのプログラムでそのまま使えます。

## ライブラリ {#libraries}

コアライブラリは `src/alps/` にあります。各ディレクトリは独自の CMake ターゲットをビルドするか、集約ターゲット `ALPS::alps` の一部になります。リポジトリ内の `src/alps/README.md` に全一覧があります。

| ディレクトリ | 内容 | CMake ターゲット | このサイトのページ |
| :--- | :--- | :--- | :--- |
| `utilities/`, `containers/` | 汎用ヘルパー、型特性、シグナル処理、固定長コンテナ | `ALPS::utilities`, `ALPS::containers` | [General](../general) |
| `random/` | 乱数生成器とそのファクトリ | `ALPS::alps` | [乱数](../random) |
| `xml/` | XML の解析と出力 | `ALPS::xml` | [Parser](../parser) |
| `alea/` | モンテカルロ測定、ビニング、誤差解析（scheduler と parapack のプログラム用） | `ALPS::alps` | [Alea](../alea) |
| `accumulators/`, `aleav2/` | ALPSCore 由来の同等の機能（mcbase とその上のプログラム用）。ALEA v2 は ALPS ではまだ使われていない | `ALPS::accumulators`, `ALPS::aleav2` | [アキュムレータと ALEA v2](../accumulators) |
| `graph/`, `lattice/` | グラフと格子 | `ALPS::headers`, `ALPS::alps` | [`alps/graph` ヘッダー](https://github.com/ALPSim/ALPS/tree/master/src/alps/graph/include/alps/graph) |
| `model/`, `expression/` | 量子格子模型と、それを記述する式 | `ALPS::headers`, `ALPS::alps` | [Model](../model) |
| `hdf5/` | C++ の型のための HDF5 アーカイブ | `ALPS::hdf5` | [HDF5](../hdf5) |
| `params/`, `legacy_parameters/` | テキスト、XML、HDF5、Python からのパラメータ | `ALPS::params`, `ALPS::alps` | [Params](../params), [General](../general/intro) |
| `osiris/` | チェックポイントのシリアライズ | `ALPS::osiris` | |
| `numerics/`, `numeric_io/`, `ietl/` | 行列とベクトル、その HDF5 入出力、反復型固有値ソルバー | `ALPS::numerics`, `ALPS::numeric_io`, `ALPS::headers` | |
| `gf/` | 周波数・時間・インデックスのメッシュ上のグリーン関数 | `ALPS::gf` | [GF](../gf) |
| `scheduler/`, `parapack/`, `mc/` | フレームワーク | `ALPS::alps`, `ALPS::mc` | |
| `input/`, `solvers/` | 個々のプログラムのパラメータ解析、共通のソルバー宣言 | `ALPS::alps`, `ALPS::solver_headers` | |
| `cli/`, `fortran/`, `plotting/` | コマンドライン解析、Fortran コードとの橋渡し、プロット出力 | `ALPS::cli`, `ALPS::fortran`, `ALPS::headers` | |
| `resources/` | `lattices.xml`、`models.xml`、XML スタイルシート | インストールされるデータ | [格子](../../intro/latticehowtos), [模型](../../intro/modeldef) |

`ALPS::alps` は個別のランタイムライブラリ（utilities、HDF5、params、XML、コマンドライン、accumulators、mcbase、Osiris）をリンクしているため、`ALPS::alps` をリンクするプログラムはそれらすべてを利用できます。例外は `maxent` で、必要な基盤ライブラリだけをリンクします。

## プログラム

プログラムは `src/apps/` にあります。それぞれの説明は[手法](../../methods)以下の各ページにあります。

| ディレクトリ | プログラム | フレームワーク |
| :--- | :--- | :--- |
| `mc/spins`, `mc/simple` | [`spinmc`](../../methods/spinmc), `simplemc` | scheduler, parapack |
| `qmc/looper` | `loop` | parapack |
| `qmc/sse4` | [`dirloop_sse`](../../methods/qmc/sse) | scheduler |
| `qmc/worms` | [`worm`](../../methods/qmc/worm) | scheduler |
| `qmc/qwl` | [`qwl`](../../methods/qmc/qwl) | scheduler |
| `diag/fulldiag`, `diag/sparsediag` | [`fulldiag`](../../methods/ed/fulldiag), [`sparsediag`](../../methods/ed/sparsediag) | scheduler |
| `dmrg` | [`dmrg`](../../methods/dmrg/dmrg) | scheduler |
| `dmft/qmc` | [`dmft`](../../methods/dmft/dmft), `hirschfye`, `hybridization`, `interaction`, `ct-hyb-segment` | 独自のドライバー；scheduler；mcbase |
| `dmft/ctaux`, `dmft/dca` | `ctaux`, [`dca`](../../methods/dmft/dca) | mcbase；独自のドライバー |
| `dmft/opendf` | [`opendf_run`, `opendf`](../../methods/dmft/opendf), `opendf_atomic` | なし |
| `maxent` | `maxent` | 独自のドライバー |

いくつかのプログラムには、出力ファイルから結果を再計算する対応の `*_evaluate` プログラムがあります：`spinmc_evaluate`、`worm_evaluate`、`qwl_evaluate`、`fulldiag_evaluate`。

## ツール

コマンドラインツールは `src/tools/` にあります。

| ディレクトリ | ツール |
| :--- | :--- |
| `parameters/` | `parameter2xml`, `parameter2hdf5`, `p2h5`：パラメータファイルを XML ジョブまたは HDF5 に変換 |
| `xml/` | `alps-xml`：XML 出力のプロット、変換、抽出 |
| `archive/` | `archive`, `txt2archive`, `xml2archive`：結果をアーカイブに集める |
| `lattice/` | `lattice2xml`, `printgraph`：格子、またはパラメータセットから生成されるグラフを書き出す |
| `scheduler/`, `parapack/` | `convert2xml`, `compactrun`, `snap2vtk`, `pevaluate`, `poutput`：2 つのフレームワークの出力を扱う |
| `fcidump/` | `alps2fcidump`：模型を FCIDUMP 形式で書き出す |
| `diagnostics/` | `pconfig`：ALPS と Boost のバージョン、ALPS のビルド場所と日時を表示 |

## `pip install pyalps` に含まれるもの

Python パッケージは第 1 層から第 4 層までの完全なビルドです。

| パッケージ内のフォルダ | 層 | 内容 |
| :--- | :--- | :--- |
| `bin/` | 2、および 1 の一部 | シミュレーションプログラムと `*_evaluate` プログラム、一部のツール（`parameter2xml`, `printgraph`, `convert2xml`, `snap2vtk`, `alps2fcidump`） |
| `lib/` | 3 と 4 | C++ ライブラリ（`libalps`, `libalps_hdf5`, `libalps_params`, …） |
| `xml/` | 4 | `lattices.xml`、`models.xml`、スタイルシート |
| `_ext/` | 1 | コンパイル済み Python 拡張（HDF5、ALEA、mcbase、CT-QMC ソルバー、MaxEnt） |

`import pyalps` は環境変数 `ALPS_XML_PATH` を `xml/` フォルダに設定するため、pyalps が起動するプログラムは格子と模型のファイルを見つけられます。代わりにターミナルからプログラムを実行する場合は、`ALPS_XML_PATH` を自分で設定し、`bin/` を `PATH` に追加してください。`dmft` が不純物ソルバーを見つけるには、さらに `ALPS_BIN_PATH` を `bin/` に設定する必要があります。
