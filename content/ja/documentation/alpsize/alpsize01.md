
---
title: "統合 01：CMake"
math: true
toc: true
weight: 2
aliases:
  - /documentation/codedev/usealps/
---

## CMake とは何か、ALPS はなぜそれを使うのか

CMake はクロスプラットフォームのビルド構成ツールです。Makefile を手書きすると、すぐにプラットフォーム固有のコンパイラ・リンカオプションが絡み合った代物になってしまいますが、その代わりに **CMakeLists.txt** という短く可搬性のあるファイルで「何をビルドするか」を記述すれば、CMake がお使いのプラットフォーム向けの実際のビルドファイル（Linux/macOS なら Makefile、Windows なら Visual Studio プロジェクトなど）を生成してくれます。その後は `cmake` に続けて `make` を実行するだけでコンパイルできます。

ALPS 自体も CMake でビルドされており、ALPS を見つけてリンクする方法を記述した CMake 設定ファイル一式が付属しています。自分のプログラムにも CMake を使うことで、正しいコンパイラ・リンカオプションを自分で調べることなく、この基盤をそのまま再利用できます。

このページでは、[Integration-00](../alpsize00) で使われている `CMakeLists.txt` を 1 行ずつ解説します。動作するサンプルをコピーしてすぐ先に進みたい場合は下のコードブロックだけを見れば十分です。各行が何をしているのか理解したい場合は、このまま読み進めてください。

## CMakeLists.txt の構造

`CMakeLists.txt` は 3 つの部分で構成されています：ヘッダー、ALPS のインポート、ビルドするターゲットの記述です。以下は [Integration-00](../alpsize00) のステップ 1 で使われている完全なファイルです。完全なソースファイル一式は [ALPS リポジトリ](https://github.com/ALPSim/ALPS)で入手できます。

```cmake
cmake_minimum_required(VERSION 3.27...4.3)
project(alpsize LANGUAGES C CXX)

find_package(ALPS CONFIG REQUIRED)

# rule for generating 'hello world' program
add_executable(hello hello.C)
target_link_libraries(hello PRIVATE ALPS::alps)
```

- **`cmake_minimum_required` / `project(alpsize LANGUAGES C CXX)`** — このファイルが対象とする CMake のバージョンを宣言し、プロジェクトに名前を付けます。`LANGUAGES C CXX` は C と C++ のコンパイラを有効にします。`hello.C` 自体は C++ しか必要としませんが、このチュートリアルの後のステップで C ファイル（`wolff.c`）が加わるため、同じテンプレートで両方を有効にしています。

- **`find_package(ALPS CONFIG REQUIRED)`** — ALPS が `share/alps` にインストールする `ALPSConfig.cmake` ファイルを通じて、ALPS のインストールを見つけます（下記の [CMake の実行](#cmake-の実行)を参照）。`REQUIRED` により、ALPS が見つからない場合はコンパイル時やリンク時まで待たず、設定の段階で明確なエラーとして即座に失敗します。

- **`add_executable(hello hello.C)` / `target_link_libraries(hello PRIVATE ALPS::alps)`** — `hello.C` から `hello` という実行ファイルをビルドし、`ALPS::alps` ターゲットにリンクします。このターゲットは ALPS に必要なインクルードパス、コンパイラ設定、依存ライブラリを持っているため、正しい `-I` や `-L` オプションを自分で探す必要はありません。

## CMake の実行

`ALPS_DIR` に ALPS インストール先の `share/alps` ディレクトリを設定して、CMake に ALPS の場所を伝えます。

```bash
$ export ALPS_DIR=/path/to/alps/share/alps
$ cmake /path/to/your/source
[snip]
-- Configuring done
-- Generating done
-- Build files have been written to: /home/alps/tutorial
```

代わりに、コマンドラインで `-DCMAKE_PREFIX_PATH=/path/to/alps` としてインストール先を渡すこともできます。

{{< callout type="info" >}}
このページの例では、チュートリアルを簡単にするために、ソースディレクトリ内で直接 `cmake`（例：`cmake .`）を実行する*イン・ソース*ビルドを行っています。継続して開発していくプロジェクトでは、代わりに*アウト・オブ・ソース*ビルドを採用することをお勧めします。別途ビルド用ディレクトリを作成し、その中から `cmake /path/to/source` を実行することで、生成されたファイルがソースファイルと混ざらないようにできます。
{{< /callout >}}

## ビルド

CMake は Makefile を生成します。`make` を実行してプログラムをビルドしてください。

```bash
$ make
[100%] Building CXX object CMakeFiles/hello.dir/hello.C.o
Linking CXX executable hello
[100%] Built target hello
$ ./hello
hello, world
```

チュートリアルのディレクトリには、期待される出力 `hello, world` を収めた `hello.op` ファイルが付属しています。後のステップにも `.op` ファイルが付属しているので、自分の出力と比較できます。

## 次のステップ

`CMakeLists.txt` の仕組みを理解したところで、[Integration-00：はじめに・概要](../alpsize00)に戻り、同じ `cmake` / `make` の流れが、素の C から完全に ALPS へ統合されたプログラムまで Wolff クラスターモンテカルロのチュートリアルを構築する各ステップでどのように使われるかを見てください。
