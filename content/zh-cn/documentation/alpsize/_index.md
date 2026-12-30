---
title: 将你的代码与 ALPS 集成
description: "ALPS 文档"
toc: true
weight: 9
---
许多研究组已有用 C、C++ 或 Fortran 编写的可用模拟代码，希望将其与 ALPS 集成而不是重写。这些教程将一步一步地演示如何做到这一点。

## [Integration-00：简介与概览](alpsize00)

分十个小步骤，将 Wolff 团簇蒙特卡洛算法的一个普通 C 实现迁移为完全集成 ALPS 的程序。

## [Integration-01：使用 CMake 打包](alpsize01)

讲解 ALPS 项目的 `CMakeLists.txt`，以及如何让 CMake 找到您的 ALPS 安装。

## [Integration-02：Fortran 简介](alpsize02)

构建并运行 ALPS Fortran 的 `hello` 示例。ALPS Fortran 是一个封装库，使 Fortran 程序能够在 ALPS 调度程序下运行。

## [Integration-03：Fortran 应用程序开发](alpsize03)

介绍 ALPS Fortran 子程序接口，并将一个遗留的 Fortran 伊辛模型程序移植到该接口上。
