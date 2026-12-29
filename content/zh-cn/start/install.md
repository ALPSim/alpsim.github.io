---
title: 安装
description: "安装 ALPS 并运行第一个模拟"
weight: 1
toc: true
aliases:
  - /start/
  - /install/
  - /install/binary/
  - /documentation/start/intro/
  - /documentation/start/obtain/
  - /documentation/start/path/
---

{{% steps %}}

### 安装 ALPS

```ShellSession
pip install pyalps
```

{{< badge content="Linux x86_64" icon="os-linux" >}}
{{< badge content="macOS 15+，Apple 芯片" icon="os-apple" >}}
{{< badge content="Windows（通过 WSL）" icon="os-windows" >}}
{{< badge content="Python ≥ 3.10" icon="os-python" >}}

这会安装 Python 包和 ALPS 的程序（`spinmc`、`dmrg` 等）。如果 pip 拒绝安装到系统 Python 中，请使用 [venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/) 或 [conda 环境](https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html)。

**需要其他系统（Intel Mac、Linux ARM 等）、并行（MPI）运行，或使用自己的编译器和数值库？**

<div class="btn-grid" style="grid-template-columns: repeat(2, 1fr);"><a href="../source/" class="btn btn-outlined-primary"><span class="material-icons">code</span> 从源码构建</a><a href="../spack/" class="btn btn-outlined-primary"><span class="material-icons">inventory_2</span> 通过 Spack 安装</a></div>

### 运行第一个示例

{{< cards >}}
  {{< card link="../mc" title="经典蒙特卡洛" subtitle="二维 Ising 模型相变" icon="chart-bar" >}}
  {{< card link="../qmc" title="量子蒙特卡洛" subtitle="使用杂化展开求解器模拟 Kondo 屏蔽" icon="sparkles" >}}
  {{< card link="../dmrg" title="密度矩阵重整化群" subtitle="Heisenberg 链的基态能量" icon="link" >}}
  {{< card link="../ed" title="精确对角化" subtitle="自旋链的三重态能隙" icon="calculator" >}}
{{< /cards >}}

### 深入学习

{{< cards >}}
  {{< card link="../../tutorials" title="教程" subtitle="按方法分类的分步教程系列" icon="academic-cap" >}}
  {{< card link="../../documentation" title="文档" subtitle="输入文件、格点、模型和 Python 接口" icon="book-open" >}}
  {{< card link="../../documentation/codedev" title="编写自己的模拟程序" subtitle="基于 ALPS 库构建您自己的代码" icon="code" >}}
  {{< card link="https://discord.com/invite/JRNWnnva9g" title="在 Discord 上提问" subtitle="问题、故障和反馈" icon="discord" >}}
{{< /cards >}}

{{% /steps %}}
