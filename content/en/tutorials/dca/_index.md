---
title: Dynamical Cluster Approximation (DCA)
description: "Tutorials for ALPS"
toc: true
weight: 5
math: true
---

The dynamical cluster approximation (DCA) extends dynamical mean field theory from a single impurity to a cluster of $N_c$ sites embedded in a self-consistent bath. The self-energy becomes momentum dependent, constant on each of $N_c$ patches of the Brillouin zone, so the method captures short-range spatial correlations that single-site DMFT misses: momentum-selective pseudogaps, $d$-wave superconductivity and short-range antiferromagnetism. These tutorials use the ALPS programs `dca`, which runs the DCA self-consistency loop on clusters from a cluster library, and `ctaux`, the continuous-time auxiliary-field cluster impurity solver. They assume familiarity with the single-site [DMFT tutorials](../dmft).

## Solvers and Benchmarks

- [DCA-01 CT-AUX](dca01) — introduces the continuous-time auxiliary-field solver (CT-AUX) and the DCA self-consistency on the $2\times2$ plaquette, and reproduces the cluster Green's functions, expansion orders and sign problem of the original CT-AUX paper.
