---
title: Energy Spectrums of Qbits
description: "Jupyter md file for qbit energy"
toc: true
math: true
weight: 61
cascade:
    type: docs
---

In this turotial we will explore how to set up arbitrary lattice configurations to house qbits and assign various interactions between qbits to simulate qbit operations. Our results on energy spectrums could be benchmarks of initial qbit setups for quantum computing theories/experiments. 

## Mixed 4-site Qbits

### Introduction

We first use the 4-site mixed graph in the lattice configuration file: `lattices.xml`
```
<GRAPH name="4-site mixed" vertices="4"> 
  <VERTEX id="1" type="0"/>
  <VERTEX id="2" type="1"/>
  <VERTEX id="3" type="0"/>
  <VERTEX id="4" type="1"/>
  <EDGE type="0" source="1" target="2"/>
  <EDGE type="0" source="2" target="3"/>
  <EDGE type="0" source="3" target="4"/>
  <EDGE type="0" source="4" target="1"/>
  <EDGE type="1" source="1" target="3"/>
  <EDGE type="1" source="2" target="4"/>
</GRAPH> 
```

The lattice configuration is illustrated in the following diagram:
![mixed-4-site configuration](/figs/qbits/mixed4sitesconfig.png)

The same graph, with the Hamiltonian couplings labeled on each bond and the transverse field $\Gamma$ on each site:

```
Γ   1 ---J1--- 2   Γ
    |  \     / |
    J1  J2 J2  J1
    |  /     \ |
Γ   4 ---J1--- 3   Γ
```

In this lattice configuration there are two types of vertices, labeled as "0" for sites 1 and 3 and "1" for sites 2 and 4. For each qbit site there is a transverse magnetic field with strength Gamma. There are also two types of bonds, labeled as "0" for bonds between sites (1,2), (2,3), (3,4), and (4,1), and "1" for bonds between sites (1,3) and (2,4). For bond type "0", we will assign an interaction J1 for bond type "0" and J2 for bond type "1". All this is done in a model library file, `qbit_models.xml`, which is passed to ALPS with the `MODEL_LIBRARY` parameter. `qbit operation` is not one of the models in ALPS's built-in `models.xml`, and a `MODEL_LIBRARY` file replaces the built-in library, so the file also defines the `spin` basis and the `Sx` operator. Save the following as `qbit_models.xml` in the directory where you run the simulation:
```xml
<MODELS>
<SITEBASIS name="spin">
  <PARAMETER name="local_S" default="1/2"/>
  <QUANTUMNUMBER name="S" min="local_S" max="local_S"/>
  <QUANTUMNUMBER name="Sz" min="-S" max="S"/>
  <OPERATOR name="Splus" matrixelement="sqrt(S*(S+1)-Sz*(Sz+1))">
    <CHANGE quantumnumber="Sz" change="1"/>
  </OPERATOR>
  <OPERATOR name="Sminus" matrixelement="sqrt(S*(S+1)-Sz*(Sz-1))">
    <CHANGE quantumnumber="Sz" change="-1"/>
  </OPERATOR>
  <OPERATOR name="Sz" matrixelement="Sz"/>
</SITEBASIS>

<BASIS name="spin">
  <SITEBASIS ref="spin"/>
</BASIS>

<SITEOPERATOR name="Sx" site="x">
  1/2*(Splus(x)+Sminus(x))
</SITEOPERATOR>

<HAMILTONIAN name="qbit operation">
  <PARAMETER name="J1" default="1"/>
  <PARAMETER name="J2" default="0.5"/>
  <PARAMETER name="Gamma" default="0"/>
  <BASIS ref="spin"/>
  <SITETERM site="i">
    -Gamma*Sx(i)
  </SITETERM>
  <BONDTERM type="0" source="i" target="j">
    J1*Sz(i)*Sz(j)
  </BONDTERM>
  <BONDTERM type="1" source="i" target="j">
    J2*Sz(i)*Sz(j)
  </BONDTERM>
</HAMILTONIAN>
</MODELS>
```
With the above setups, the Hamiltonian for the 4-site qbits is given by
$$
H=J_{1} \sum_{type 0} S^i_z S^j_z + J_{2} \sum_{type 1} S^i_z S^j_z - \Gamma \sum_i S^i_x.
$$

This is a small, pedagogical model (not tied to a specific published qbit device) used here to demonstrate how to define a custom lattice graph and Hamiltonian in ALPS from scratch, rather than using one of the built-in lattices/models.

### Parameters

| Parameter | Meaning | Value |
|---|---|---|
| `GRAPH` | custom lattice graph (defined above) | `4-site mixed` |
| `MODEL_LIBRARY` | file that defines the custom Hamiltonian | `qbit_models.xml` |
| `MODEL` | custom Hamiltonian (defined above) | `qbit operation` |
| `local_S` | spin quantum number per site | `0.5` |
| `Gamma` | transverse-field strength $\Gamma$ | `0.5` |
| `J1` | type-"0" bond coupling (square edges) | `1` (model default) |
| `J2` | type-"1" bond coupling (diagonal edges) | `0.0` to `1.6`, step `0.2` |
| `NUMBER_EIGENVALUES` | number of low-lying eigenstates kept | `5` |

### Method Choice

With only 4 sites the Hilbert space is $2^4=16$-dimensional, so any diagonalization method would work instantly; `sparsediag`'s Lanczos algorithm is used here purely for consistency with the other exact-diagonalization tutorials, and to illustrate the custom-lattice/custom-model workflow that scales to larger systems.

### Simulation

We first import some modules:


```python
import pyalps
import numpy as np
import matplotlib.pyplot as plt
```

We then set up parameters for the system and loop over the second coupling constants J2. 


```python
parms = []
# Loop over second coupling constant
for J2 in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6]:
    parms.append({
        'GRAPH'      : "4-site mixed",
        'MODEL_LIBRARY' : "qbit_models.xml",
        'MODEL'      : "qbit operation",
        'local_S'    : 0.5,
        'Gamma'      : 0.5,
        'J2'         : J2,
        'NUMBER_EIGENVALUES' : 5
    })
```

Now we set up the input files and run the simulations.


```python
prefix = 'qbitenergy'
input_file = pyalps.writeInputFiles(prefix,parms)
res = pyalps.runApplication('sparsediag', input_file)
data = pyalps.loadEigenstateMeasurements(pyalps.getResultFiles(prefix=prefix))
```

We then iterate through parameter J2 and plot the lowest energy level for each J2.


```python
x = []
E0 = []
for Lsets in data:
    J2 = pyalps.flatten(Lsets)[0].props['J2']
    x.append(J2)
    lowestE = pyalps.flatten(Lsets)[0].y[0]
    E0.append(lowestE)
    
# Set the scatter plot label
lbl="J1=1.0, Gamma=0.5"
plt.scatter(x,E0, label=lbl)
plt.legend()
plt.xlabel("J2")
plt.ylabel("E")
plt.title("4-site Mixed Graph")
plt.show()

```

The resulting energy spectrums for the lowest energies for various coupling constants J2 are shown in the following diagram:
![Lowest energies vs. J2](/figs/qbits/sites4mixed.png)

### Results

Ground-state energy $E_0$ as a function of $J_2$, from running the code above with $J_1=1$, $\Gamma=0.5$:

| $J_2$ | $E_0$ |
|---|---|
| 0.0 | -1.30656 |
| 0.2 | -1.25158 |
| 0.4 | -1.20952 |
| 0.6 | -1.18356 |
| 0.8 | -1.17577 |
| 1.0 | -1.18614 |
| 1.2 | -1.21265 |
| 1.4 | -1.25237 |
| 1.6 | -1.30246 |

At $J_2=0$ only the square-edge bonds are active, and the transverse field lowers $E_0$ below the classical Néel value $-J_1$. In the Néel arrangement the diagonal pairs (1,3) and (2,4) are parallel, so turning on $J_2$ frustrates it and $E_0$ rises. For $J_2 > J_1$ an arrangement with antiparallel diagonal pairs is favoured and $E_0$ falls again. The maximum of $E_0$ near $J_2 \approx 0.8$ is the transverse-field-smoothed remnant of the classical level crossing at $J_2 = J_1$.

### Summary and Outlook

Diagonalizing this custom 4-site mixed-graph Hamiltonian shows the ground-state energy first rising and then falling as the diagonal coupling $J_2$ is turned on, with a maximum near $J_2 \approx 0.8$ that reflects the competition between the square-edge and diagonal bonds.

1. What happens to the gap between the ground state and first excited state as $J_2$ is increased — does it close anywhere?
2. How would you extend the `lattices.xml`/`models.xml` pair here to simulate an 8-site version of the same mixed graph?
3. What is the ground state energy in the two limits $J_2 \to 0$ and $J_2 = J_1$, and can you explain them from the bond structure alone?

