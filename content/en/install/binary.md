
---
title: Install with pip
description: "ALPS Binary Installation"
weight: 1
toc: true
cascade:
    type: docs
---

The prebuilt package contains the Python package `pyalps` and the ALPS programs (`spinmc`,
`dmrg`, ...). It runs on Linux (x86_64) and on Macs with Apple silicon running macOS 15 or newer,
with Python ≥ 3.10.

```ShellSession
pip install pyalps
```

If pip refuses to install into the system Python, use a [venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/) or
[conda environment](https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html). For example:

```ShellSession
python3 -m venv alps-env
source alps-env/bin/activate
pip install pyalps
```

When this package is not enough:

- **Parallel (MPI) runs:** the packaged programs run serially. [Build from source](../source) or
  [install with Spack](../spack).
- **Other systems,** such as Intel Macs: [build from source](../source).
- **Windows:** install [WSL](https://learn.microsoft.com/windows/wsl/install) and run the command
  above in its Linux terminal.

Stuck? [Open an issue](https://github.com/ALPSim/ALPS/issues) or ask on
[Discord](https://discord.com/invite/JRNWnnva9g).
