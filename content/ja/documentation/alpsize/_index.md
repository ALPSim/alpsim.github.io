
---
title: 自作コードと ALPS の統合
description: "ALPS のドキュメント"
toc: true
weight: 9
---
多くの研究グループは C、C++、Fortran で書かれた動作するシミュレーションコードを持っており、それを書き直すよりも ALPS と統合することを望んでいます。CMake でビルドして ALPS ライブラリにリンクすれば、プログラムは ALPS の **Parameters** ファイル形式、**Alea** 測定・誤差解析ライブラリ、そして **Parapack** スケジューラを利用できます。スケジューラにより、パラメータに基づく並列化、チェックポイント/リスタート、結果の自動集約が加わります。

## [Integration-00: 導入と概要](alpsize00)

Wolff クラスターモンテカルロアルゴリズムの素の C 実装を、10 の小さなステップで ALPS に完全に統合されたプログラムへ移行します。

## [Integration-01: CMake によるパッケージ化](alpsize01)

ALPS プロジェクトの `CMakeLists.txt` と、CMake に ALPS のインストール先を指定する方法を説明します。

## [Integration-02: Fortran 入門](alpsize02)

Fortran プログラムを ALPS スケジューラの下で実行できるようにするラッパー、ALPS Fortran の `hello` サンプルをビルドして実行します。

## [Integration-03: Fortran アプリケーション開発](alpsize03)

ALPS Fortran のサブルーチンインターフェースを解説し、従来の Fortran Ising モデルプログラムをそれに移植します。
