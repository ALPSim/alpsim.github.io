---
title: pipでインストール
description: "ALPSバイナリインストール"
weight: 1
toc: true
cascade:
    type: docs
---

ビルド済みパッケージには、Pythonパッケージ`pyalps`とALPSのプログラム（`spinmc`、`dmrg`など）が
含まれます。Linux（x86_64）とAppleシリコン搭載のMac（macOS 15以降）で、Python ≥ 3.10で動作します。

```ShellSession
pip install pyalps
```

pipがシステムのPythonへのインストールを拒否する場合は、[venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)または
[condaの環境](https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html)を使ってください。例：

```ShellSession
python3 -m venv alps-env
source alps-env/bin/activate
pip install pyalps
```

このパッケージでは足りない場合：

- **並列（MPI）実行：** パッケージのプログラムは逐次実行されます。[ソースからビルド](../source)するか、
  [Spackでインストール](../spack)してください。
- **その他のシステム**（IntelのMacなど）：[ソースからビルド](../source)してください。
- **Windows：** [WSL](https://learn.microsoft.com/windows/wsl/install)をインストールし、そのLinuxターミナルで
  上のコマンドを実行してください。

解決しない場合は、[issueを作成](https://github.com/ALPSim/ALPS/issues)するか、
[Discord](https://discord.com/invite/JRNWnnva9g)で質問してください。
