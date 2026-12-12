---
title: 通过 pip 安装
description: "ALPS 二进制安装指南"
weight: 1
toc: true
cascade:
    type: docs
---

预编译包包含 Python 包 `pyalps` 和 ALPS 的程序（`spinmc`、`dmrg` 等）。它可在 Linux（x86_64）和
搭载 Apple 芯片的 Mac 上运行，需要 Python ≥ 3.10。

```ShellSession
pip install pyalps
```

如果这个包不能满足需要：

- **并行（MPI）运行：** 包中的程序只能串行运行。请[从源码构建](../source)或
  [通过 Spack 安装](../spack)。
- **其他系统**（例如 Intel Mac）：请[从源码构建](../source)。
- **Windows：** 请安装 [WSL](https://learn.microsoft.com/windows/wsl/install)，然后在其 Linux 终端中运行
  上面的命令。

仍未解决？请[提交 issue](https://github.com/ALPSim/ALPS/issues)，或在
[Discord](https://discord.com/invite/JRNWnnva9g) 上提问。
