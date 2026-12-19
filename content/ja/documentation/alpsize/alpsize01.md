
---
title: "統合 01：CMake"
math: true
toc: true
weight: 2
aliases:
  - /documentation/codedev/usealps/
---

## CMake とは何か、ALPS はなぜそれを使うのか

CMake はクロスプラットフォームのビルド構成ツールです。**CMakeLists.txt** という短く可搬性のあるファイルに「何をビルドするか」を記述すると、CMake がお使いのプラットフォーム向けのビルドファイル（例えば Linux/macOS なら Makefile）を生成します。

ALPS 自体も CMake でビルドされており、ALPS にリンクする方法を記述した CMake 設定ファイルをインストールします。CMake プロジェクトはこれをそのまま利用できるので、コンパイラ・リンカオプションを自分で調べる必要はありません。

## CMakeLists.txt の構造

ALPS プロジェクトの `CMakeLists.txt` は 3 つの部分で構成されています：ヘッダー、ALPS のインポート、ビルドするターゲットです。以下は [Integration-00](../alpsize00) のステップ 1 の完全なファイルです（[ALPS リポジトリ](https://github.com/ALPSim/ALPS)の `tutorials/alpsize-01-cmake`）。

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX)

find_package(ALPS CONFIG REQUIRED)

# rule for generating 'hello world' program
add_executable(hello hello.C)
target_link_libraries(hello PRIVATE ALPS::alps)
```

- **`cmake_minimum_required` / `project(alpsize LANGUAGES C CXX)`**：このファイルが対象とする CMake のバージョンを宣言し、プロジェクトに名前を付け、C と C++ のコンパイラを有効にします。

- **`find_package(ALPS CONFIG REQUIRED)`**：ALPS が `share/alps` にインストールする `ALPSConfig.cmake` ファイルを通じて、ALPS のインストールを見つけます（[CMake の実行](#cmake-の実行)を参照）。`REQUIRED` により、ALPS が見つからない場合は設定の段階で明確なエラーとして停止します。

- **`add_executable(hello hello.C)` / `target_link_libraries(hello PRIVATE ALPS::alps)`**：`hello.C` から実行ファイル `hello` をビルドし、`ALPS::alps` ターゲットにリンクします。このターゲットは ALPS に必要なインクルードパス、コンパイラ設定、依存ライブラリを持っています。

## CMake の実行

`ALPS_DIR` に ALPS インストール先の `share/alps` ディレクトリを設定して、CMake に ALPS の場所を伝えます。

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

代わりに、コマンドラインで `-DCMAKE_PREFIX_PATH=/path/to/alps` としてインストール先を渡すこともできます。

{{< callout type="info" >}}
[Integration-00](../alpsize00) では簡単のため、ソースディレクトリ内で `cmake .` を実行しています（*イン・ソース*ビルド）。自分のプロジェクトでは*アウト・オブ・ソース*ビルドをお勧めします。別のビルド用ディレクトリを作成してその中で `cmake /path/to/source` を実行すれば、生成されたファイルがソースと混ざりません。
{{< /callout >}}

## ビルド

CMake は Makefile を生成します。`make` を実行してプログラムをビルドしてください。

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

## 次のステップ

[Integration-00](../alpsize00) に戻ってください。すべてのステップでこの `cmake` / `make` の流れを使います。
