
---
title: Install with Spack
description: "ALPS Spack Installation"
weight: 4
aliases:
  - /install/spack/
toc: true
cascade:
    type: docs
---

{{< callout type="info" >}}
`spack install alps` currently installs ALPS 3.0.0. A Spack recipe for ALPS 3.1.0 is in preparation. Until it is available, install 3.1.0 [with pip](../install/) or [from source](../source).
{{< /callout >}}

[Spack](https://spack.io) builds ALPS and all its dependencies from source in your own directory.
Use it on HPC clusters, in particular where software is already managed with Spack. If Spack is
not set up yet, follow its [Getting Started](https://spack.readthedocs.io/en/latest/getting_started.html) guide first.

```ShellSession
spack install alps
```

The build takes a long time. On a cluster, run it in a batch job, not on a login node.

```ShellSession
spack load alps
```

Repeat this command in every new shell and batch job script.

Stuck? [Open an issue](https://github.com/ALPSim/ALPS/issues) or ask on
[Discord](https://discord.com/invite/JRNWnnva9g).
