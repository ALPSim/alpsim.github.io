
---
title: 通过 Spack 安装
description: "ALPS Spack 安装"
weight: 4
aliases:
  - /install/spack/
toc: true
cascade:
    type: docs
---

{{< callout type="info" >}}
目前 `spack install alps` 安装的是 ALPS 3.0.0。ALPS 3.1.0 的 Spack 配方正在准备中。在其可用之前，请[通过 pip](../install/) 或[从源码](../source)安装 3.1.0。
{{< /callout >}}

[Spack](https://spack.io) 会在您自己的目录中从源码构建 ALPS 及其所有依赖项。适合在 HPC 集群上使用，
尤其是已经用 Spack 管理软件的集群。如果尚未设置 Spack，请先按照 Spack 的
[Getting Started](https://spack.readthedocs.io/en/latest/getting_started.html) 指南操作。

```ShellSession
spack install alps
```

构建需要很长时间。在集群上，请通过批处理作业运行，而不要在登录节点上运行。

```ShellSession
spack load alps
```

在每个新的 shell 和批处理作业脚本中，请重复这条命令。

仍未解决？请[提交 issue](https://github.com/ALPSim/ALPS/issues)，或在
[Discord](https://discord.com/invite/JRNWnnva9g) 上提问。
