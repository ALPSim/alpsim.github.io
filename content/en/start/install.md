---
title: Installation
description: "Install ALPS and run a first simulation"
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

### Install ALPS

```ShellSession
pip install pyalps
```

{{< badge content="Linux x86_64" icon="os-linux" >}}
{{< badge content="macOS 15+, Apple silicon" icon="os-apple" >}}
{{< badge content="Windows via WSL" icon="os-windows" >}}
{{< badge content="Python ≥ 3.10" icon="os-python" >}}

This installs the Python package and the ALPS programs (`spinmc`, `dmrg`, ...). If pip refuses to install into the system Python, use a
[venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/) or
[conda environment](https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html).

**Need another system (Intel Mac, Linux ARM, ...), parallel (MPI) runs, or your own compilers and
libraries?**

<div class="btn-grid" style="grid-template-columns: repeat(2, 1fr);"><a href="../source/" class="btn btn-outlined-primary"><span class="material-icons">code</span> Build from source</a><a href="../spack/" class="btn btn-outlined-primary"><span class="material-icons">inventory_2</span> Install with Spack</a></div>

### Run a first example

{{< cards >}}
  {{< card link="../mc" title="Classical Monte Carlo" subtitle="Phase transition of the 2D Ising model" icon="chart-bar" >}}
  {{< card link="../qmc" title="Quantum Monte Carlo" subtitle="Kondo screening with the hybridization expansion solver" icon="sparkles" >}}
  {{< card link="../dmrg" title="DMRG" subtitle="Ground state energy of a Heisenberg chain" icon="link" >}}
  {{< card link="../ed" title="Exact Diagonalization" subtitle="Triplet gap of a spin chain" icon="calculator" >}}
{{< /cards >}}

### Go further

{{< cards >}}
  {{< card link="../../tutorials" title="Tutorials" subtitle="Step-by-step series for each method" icon="academic-cap" >}}
  {{< card link="../../documentation" title="Documentation" subtitle="Input files, lattices, models, and the Python interface" icon="book-open" >}}
  {{< card link="../../documentation/codedev" title="Write your own simulation" subtitle="Build your own code on the ALPS libraries" icon="code" >}}
  {{< card link="https://discord.com/invite/JRNWnnva9g" title="Ask on Discord" subtitle="Questions, problems, and feedback" icon="discord" >}}
{{< /cards >}}

{{% /steps %}}
