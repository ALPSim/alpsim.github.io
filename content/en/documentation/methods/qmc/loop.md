---
title: Loop Algorithm
linkTitle: Loop
description: "The loop program: multi-cluster quantum Monte Carlo for quantum spin models, in the path-integral or SSE representation."
math: true
weight: 3
---

`loop` simulates quantum spin systems at finite temperature with the loop (multi-cluster) algorithm. A configuration is a world-line configuration in imaginary time, either in continuous time (the path-integral representation) or as an operator string (the stochastic series expansion, SSE).

At each Monte Carlo step, `loop` places graph elements on the world lines according to the interactions, dividing the configuration into loops. It decides independently whether to flip each loop. The flip probability is $1/2$ without a longitudinal field and $(1 + \tanh(\beta w))/2$ with a longitudinal field. Here $\beta$ is the inverse temperature and $w$ is the signed cluster weight used in the code.

Large loops change the configuration globally, so autocorrelation times are short even near critical points, and improved estimators measure correlation functions and susceptibilities from the loop sizes with reduced variance.

`loop` handles spin models with arbitrary spin $S$ on any lattice of the [lattice library](../../../intro/latticehowtos/), with

- XXZ exchange between two spins: Heisenberg, XY and Ising couplings, ferro- or antiferromagnetic;
- single-ion anisotropy $D (S^z_i)^2$ for $S > 1/2$;
- a transverse field $\Gamma S^x_i$;
- a longitudinal field $h S^z_i$ (path-integral representation only).

Models with Ising-like (easy-axis) anisotropy are simulated efficiently because the algorithm can freeze pairs of world lines together. Frustrated models run, but they have a sign problem, and `loop` prints `WARNING: model is classically frustrated` or `WARNING: model has negative signs`. For bosons, or for spin models with terms that `loop` does not support, use [`dirloop_sse`](../sse/#dirloop_sse) or [`worm`](../worm/). `loop` is the ALPS/looper code of Todo and Kato; it is installed with `pyalps` from pip.

## An example

This script runs a spin-1/2 Heisenberg chain of 10 sites at $T = 0.5$, once in each representation, and prints the energy per site and the uniform susceptibility:

```python
import pyalps

# Spin-1/2 Heisenberg chain of 10 sites at T = 0.5, in both representations
parms = []
for algorithm in ["loop", "loop; sse"]:
    parms.append({
        "LATTICE": "chain lattice",
        "L": 10,
        "MODEL": "spin",
        "local_S": 0.5,
        "J": 1,
        "T": 0.5,
        "ALGORITHM": algorithm,
        "SWEEPS": 200000,
        "THERMALIZATION": 10000,
    })

input_file = pyalps.writeInputFiles("chain", parms)
pyalps.runApplication("loop", input_file)

data = pyalps.loadMeasurements(pyalps.getResultFiles(prefix="chain"),
                               ["Energy Density", "Susceptibility"])
for task in data:
    for d in task:
        v = d.y[0]
        print(f"{d.props['ALGORITHM']:10s} {d.props['observable']:15s} {v.mean:.5f} +/- {v.error:.5f}")
```

After the progress messages of the scheduler, it prints

```text
loop; sse  Energy Density  -0.34226 +/- 0.00067
loop; sse  Susceptibility  0.14366 +/- 0.00024
loop       Energy Density  -0.34173 +/- 0.00080
loop       Susceptibility  0.14398 +/- 0.00026
```

Exact diagonalization of the same chain gives $-0.34177$ and $0.14387$. The Monte Carlo values change from run to run within their error bars.

### From the command line

The same simulation from a parameter file `parm`:

```ini
LATTICE = "chain lattice"
L = 10
MODEL = "spin"
local_S = 1/2
J = 1
T = 0.5
SWEEPS = 200000
THERMALIZATION = 10000
{ ALGORITHM = "loop" }
{ ALGORITHM = "loop; sse" }
```

```ShellSession
parameter2xml parm
loop parm.in.xml
```

Each `{ }` block is a task. The results are in `parm.task1.out.h5`, `parm.task2.out.h5`, ..., and are read with `pyalps.loadMeasurements` as above. `loop --help` lists the options of the scheduler, such as `--time-limit` and `--mpi`; `loop --citations` lists the papers to cite. The tutorials [MC-02](../../../../tutorials/mcs/mc02/) and [MC-08](../../../../tutorials/mcs/mc08/) use `loop`.

## Algorithms

`ALGORITHM` selects the representation, and optionally replica exchange:

| `ALGORITHM` | Representation |
| :-- | :-- |
| `loop` or `loop; path integral` | Path integral in continuous imaginary time (default). |
| `loop; sse` | Stochastic series expansion. Does not support a longitudinal field. |
| `loop; exchange`, `loop; path integral; exchange`, `loop; sse; exchange` | The same, with replica exchange between temperatures. |

The two representations sample the same distribution and give the same results within the error bars; their efficiency depends on the model. `loop; sse` uses loop-cluster updates in the [SSE representation](../sse/); the [`dirloop_sse`](../sse/#dirloop_sse) program uses directed loops in the same representation, and also handles bosons.

### Replica exchange

With `exchange`, `loop` runs one replica per temperature and swaps configurations between neighboring temperatures. Instead of `T`, give the set of temperatures:

| **Name** | **Description** |
| :------- | :-------------- |
| T_MIN, T_MAX, NUM_REPLICAS | `NUM_REPLICAS` temperatures equally spaced in $T$. |
| BETA_MIN, BETA_MAX, NUM_REPLICAS | Temperatures equally spaced in $\beta$. |
| TEMPERATURE_SET, INVERSE_TEMPERATURE_SET | An explicit list, separated by spaces: `"0.5 1 1.5 2"`. Commas or brackets are not read correctly. |
| EXCHANGE_INTERVAL | Sweeps between exchange attempts (default 1). |
| OPTIMIZE_TEMPERATURE | Optimize the temperature set during thermalization (default false). |

The results of each temperature are written to a separate file, `*.replica1.h5`, `*.replica2.h5`, ..., with the observables `EXMC: Temperature` and `EXMC: Acceptance Rate` (the rate of accepted exchanges with the next temperature) in addition to those below.

## Parameters

Besides the lattice, the model and their parameters (see [common parameters](../../../intro/parameters/)):

| **Name** | **Default** | **Description** |
| :------- | :---------- | :-------------- |
| T | | Temperature. `BETA` may be given instead. |
| ALGORITHM | `loop` | See [Algorithms](#algorithms). |
| SWEEPS | 65536 | Monte Carlo steps after thermalization. |
| THERMALIZATION | SWEEPS/8 | Monte Carlo steps for thermalization. |
| MEASURE[Correlations] | false | Measure the spin correlations $\langle S^z_i S^z_j \rangle$. |
| INITIAL_SITE | | With `MEASURE[Correlations]`, measure only the correlations with this site; otherwise all pairs. |
| MEASURE[Structure Factor] | false | Measure the static structure factor $S(k)$ at all momenta of the lattice. |
| T_START_n, T_DURATION_n | | Temperature annealing during thermalization: in block `n` (from 0), the temperature goes linearly from `T_START_n` to the start of the next block, or to `T` after the last, in `T_DURATION_n` steps. The durations must add up to at most `THERMALIZATION`. |
| DISABLE_IMPROVED_ESTIMATOR | false | Use the plain estimators. This is automatic with a longitudinal field. |
| FORCE_SCATTER | 0 | Minimum probability of the scattering graph, which can help ergodicity for frustrated models. |
| USE_SITE_INDICES_AS_TYPES, USE_BOND_INDICES_AS_TYPES | false | Give every site (bond) its own type, so that couplings can be set per site (bond) in the model. |
| LOOPER_DEBUG[MODEL OUTPUT] | | Print the couplings before the simulation: to standard output, or to standard error with the value `cerr`. |

`loop` has no Green's function measurement: with `MEASURE[Green Function] = true` it stops with an error. Use [`dirloop_sse`](../sse/#dirloop_sse) for the Green's function.

## Measurements

| **Observable** | **Description** |
| :------------- | :-------------- |
| Energy, Energy Density, Energy^2 | Total energy, energy per site, and its square. |
| Specific Heat | Specific heat per site. |
| Magnetization, Magnetization Density, ^2, ^4 | Uniform magnetization $M = \sum_i S^z_i$, per site, and its moments. |
| Susceptibility | Uniform susceptibility per site, $\beta \langle \bar{M}^2 \rangle / N$, where $\bar{M} = \beta^{-1} \int_0^\beta M(\tau) d\tau$ is the imaginary-time average of the magnetization. |
| Binder Ratio of Magnetization | $\langle M^2 \rangle^2 / \langle M^4 \rangle$. |
| Staggered Magnetization, ..., Staggered Susceptibility | The same for the staggered magnetization. Only on bipartite lattices. |
| Generalized ... | The same for the generalized magnetization (see below). Only with the improved estimator. |
| Stiffness | Spin stiffness, from the winding numbers. |
| Spin Correlations, Staggered Spin Correlations | $\langle S^z_i S^z_j \rangle$, labeled by the site pair, with `MEASURE[Correlations]`. |
| Spin Structure Factor | $S(k) = \frac1N \sum_{ij} e^{ik(r_i - r_j)} \langle S^z_i S^z_j \rangle$, labeled by $k$, with `MEASURE[Structure Factor]`. |
| Sign | Average sign, when the model has negative weights. |
| Number of Clusters | Average number of loops per step. |

`Susceptibility` does not subtract $\beta \langle \bar{M} \rangle^2 / N$. In a longitudinal field, the connected susceptibility is `Susceptibility` $- \beta N \langle m \rangle^2$, where $\langle m \rangle = \langle \bar{M} \rangle / N$ is the `Magnetization Density`.

The generalized observables are measured from the loop sizes and have smaller variances. The "generalized" magnetization belongs to the order the model favors, and the "generalized staggered" one to the opposite order, so for antiferromagnets the names swap:

| Model | Generalized Susceptibility | Generalized Staggered Susceptibility |
| :-- | :-- | :-- |
| Ferromagnet, Ising or Heisenberg | uniform $zz$ | staggered $zz$ |
| Ferromagnet, XY | uniform $xx$ | staggered $xx$ |
| Antiferromagnet, Ising or Heisenberg | staggered $zz$ | uniform $zz$ |
| Antiferromagnet, XY | staggered $xx$ | uniform $xx$ |

At the Heisenberg point, $zz$ and $xx$ are equal. The same holds for the generalized magnetizations and correlations.

## References

When you publish results obtained with `loop`, cite the ALPS release paper on the [Papers](../../../pubs/papers/) page and the papers listed for `loop` on the [Implementation and Algorithm Papers](../../../pubs/refs/#looper) page:

- [F. Alet et al., The ALPS project release 3.0: open source software for strongly correlated systems, arXiv:2610.03884 (2026).](../../../pubs/papers/)
- [S. Todo and K. Kato, Cluster algorithms for general-S quantum spin systems, Phys. Rev. Lett. 87, 047203 (2001).](../../../pubs/refs/#ref-todo2001)
- [H. G. Evertz, G. Lana and M. Marcu, Cluster algorithm for vertex models, Phys. Rev. Lett. 70, 875 (1993).](../../../pubs/refs/#ref-evertz1993)
- [B. B. Beard and U.-J. Wiese, Simulations of discrete quantum systems in continuous Euclidean time, Phys. Rev. Lett. 77, 5130 (1996).](../../../pubs/refs/#ref-beard1996)
- [H. G. Evertz, The loop algorithm, Adv. Phys. 52, 1 (2003).](../../../pubs/refs/#ref-evertz2003)

The SSE representation and replica exchange are described in:

- [A. W. Sandvik, Stochastic series expansion method with operator-loop update, Phys. Rev. B 59, R14157 (1999).](../../../pubs/refs/#ref-sandvik1999)
- K. Hukushima and K. Nemoto, Exchange Monte Carlo method and application to spin glass simulations, J. Phys. Soc. Jpn. 65, 1604 (1996).
