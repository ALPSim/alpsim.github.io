
---
title: Integration-02 Fortran 入門
math: true
toc: true
weight: 3
---

ALPS Fortran を使うと、既存の Fortran シミュレーションコードを ALPS Parapack スケジューラの下で実行できます。Fortran の基本的な知識は必要ですが、C++ の知識は不要です。

ALPS Fortran は C++ の Worker クラス `alps::fortran_wrapper` を提供します。これは [Integration-00 のステップ 9](../alpsize00#ステップ-9--alpsparapack-スケジューラとの完全な統合)で手書きした `wolff_worker` と同じようにスケジューラに組み込まれますが、C++ のメンバ関数の代わりに、あなたが実装する決まった Fortran サブルーチン（`alps_init`、`alps_run`、`alps_progress` など）を呼び出します。あなたのプログラムは C++ の Worker と[同じ利点](../alpsize00#既存プログラムを-alps-と統合する理由)を得られます。

## 動作環境

- ALPS C++ SDK。[ALPS をソースからビルド](https://alps.comp-phys.org/start/source/)すると得られます。pip パッケージには含まれていません。Fortran サポートはこのようなビルドすべてに含まれており、別途ダウンロードやビルドオプションは必要ありません。
- Fortran コンパイラ（GNU、Intel、Fujitsu）。ALPS のビルドに使用したものと同じコンパイラを使ってください。

あなた自身のプロジェクトの `CMakeLists.txt` では、`find_package(ALPS CONFIG REQUIRED COMPONENTS fortran)` で Fortran サポートを要求し、`ALPS::fortran` ターゲットにリンクします（[Integration-03](../alpsize03#cmakeliststxt-の編集) を参照）。

## サンプルソースコード

[ALPS リポジトリ](https://github.com/ALPSim/ALPS)には 2 つの Fortran サンプルが含まれています。

- **`tutorials/alpsize-10-fortran-scheduler`**（"hello"）は計算を行いません。パラメータファイルを読み込んでその内容を表示し、パラメータが Fortran コードに渡ることを確認します。
- **`tutorials/alpsize-11-fortran-ising`**（"ising"）は、従来の Fortran Ising モデルプログラムを ALPS Fortran に移植したものです。[Integration-03](../alpsize03) で扱います。

このページでは `hello` をビルドして実行します。`ising` サンプルも同じ方法でビルド・実行できます。

### "hello" アプリケーション

hello アプリケーションは以下のファイルで構成されています。

- `hello_impl.f90`：ALPS が呼び出す Fortran サブルーチン（`alps_init`、`alps_run` など）
- `hello.C`：`alps::fortran_wrapper` をスケジューラに登録して起動する短い C++ ファイル（[エントリーポイント](../alpsize03#エントリーポイント)を参照）
- `hello_params`：ALPS パラメータファイル
- `CMakeLists.txt`：ビルド設定

### コンパイル

以下では、`${ALPS_ROOT}` は ALPS のインストールプレフィックス、`${SAMPLES}` は ALPS の `tutorials/` ディレクトリです。

```bash
$ mkdir -p ${HOME}/alps_fortran_build/hello
$ cd ${HOME}/alps_fortran_build/hello
$ export ALPS_DIR=${ALPS_ROOT}/share/alps
$ cmake ${SAMPLES}/alpsize-10-fortran-scheduler
$ make
```

ビルドディレクトリに実行ファイル `hello` が生成されます。

### 簡単な動作確認

ビルドが動作することを確認するため、[Integration-00 のステップ 9](../alpsize00#ステップ-9--alpsparapack-スケジューラとの完全な統合)と同様に、パラメータファイルを標準入力から `hello` に渡します。

```bash
$ ./hello <${SAMPLES}/alpsize-10-fortran-scheduler/hello_params
```

`hello_params`（下記）の 5 つのパラメータセットそれぞれについて 1 ブロックの出力が表示されるはずです。

### スレッドレベルの並列化

1. **パラメータファイルの準備**

   `parameter2xml` でパラメータファイルを XML に変換します。XML 入力を使うと、スケジューラは結果ファイルとチェックポイントファイルを書き出し、実行を再開できます。

   ```bash
   $ cp ${SAMPLES}/alpsize-10-fortran-scheduler/hello_params .
   $ parameter2xml hello_params
   ```

   パラメータファイルには `{ ... }` ブロックごとに 1 つ、合計 5 つのパラメータセットが列挙されています。スケジューラはそれぞれを別のタスクとして実行します。

   ```
   ALGORITHM = "hello"
   { WORLD = "world"; X = 3.2; Y = 0; Z=defined }
   { WORLD = "alps"; X = -3.1; Y = 3*2 }
   { WORLD = "looper"; X = 0.001; Y = -100 }
   { WORLD = "japan"; X = 100.0; Y = 2 }
   { WORLD = "wistaria"; X = 3; Y = 0 }
   ```

2. **実行**

   ```bash
   $ ./hello --total-threads 4 hello_params.in.xml
   ```

   `--total-threads`（数値または `auto`）を指定しない限り、スケジューラは 1 スレッドを使います。タスクはその数の「スレッドグループ」に振り分けられます。各タスクで `alps_init` は読み込んだ `X`、`Y`、`WORLD` パラメータと、`Z` が定義されているかどうか（最初のセットのみ）を表示します。最初のタスクの出力は次のようになります（タイムスタンプは省略、スレッド数はマシンによって異なります）。

   ```
   [...]: dispatching a new clone[1,1] on threadgroup[1]
    ----- OMP INFO -----
    MAX THREADS =            4
    NUM THREADS =            1
    THREAD ID =            0
    --------------------
     ##### alps_init() #####
      parameter X     =    3.2000000000000002
      parameter Y     =            0
      parameter WORLD = world
      defined parameter Z =            1
   [...]: clone[1,1] finished on threadgroup[1]
   ```

   2 番目のタスクでは、`Y = 3*2` が `6` と表示されます。ALPS のパラメータパーサが式を評価するためです。

   同じディレクトリで 2 回目を実行すると、タスクは完了済みと判断され、何も行われません。最初からやり直すには、`hello_params.*` ファイルを削除して手順 1 を繰り返してください。

### MPI 並列化

ALPS が MPI 付きでビルドされている場合は、`--mpi` フラグを追加し、`mpirun` でプログラムを起動します（Open MPI の構文）。スケジューラはタスクを MPI プロセスに分散させます。

```bash
$ mpirun -np 4 -x OMP_NUM_THREADS=1 ./hello --mpi hello_params.in.xml
```

## 次のステップ

[Integration-03：Fortran アプリケーション開発](../alpsize03)では、`alps_*` サブルーチンを解説し、既存の Fortran Ising モデルプログラムを ALPS Fortran に一歩ずつ移植します。
