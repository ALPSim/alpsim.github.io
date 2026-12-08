
---
title: MC-01a Autocorrelations
math: true
toc: true
weight: 2
---

In Monte Carlo simulations of this type, consecutive samples are not statistically independent: each configuration is generated from the previous one, so the data are correlated in time.
The *autocorrelation time* $\tau$ measures how many MC sweeps must separate two samples before they can be treated as independent.
If $\tau$ is large compared to the total number of sweeps, naive error estimates — which assume independent samples — will be too small and the results untrustworthy.
This problem is most severe near a phase transition, where the correlation length diverges and local updates become very inefficient.

This tutorial demonstrates the issue using the 2D Ising model at its critical temperature and shows how switching from local (Metropolis) updates to cluster updates dramatically reduces autocorrelation times.
The key diagnostic tool is a *binning analysis*: errors are recomputed after grouping samples into successively larger bins; if the estimated error has not plateaued by the largest bin size, the autocorrelation time is longer than the run and the errors cannot be trusted.

The input files for this tutorial are available in your ALPS distribution in the directory `mc-01-autocorrelations`.

## Local updates

We will simulate an Ising model on finite square lattices (L=2, 4, ..., 48) at the critical temperature $T_C=2.269186$ using **local** updates.
This tutorial can be run either on the command line or in Python. We recommend the Python version on your local machine, and the command line version for large simulations on clusters.

### Setting up and running the simulation on the command line

To set up and run the simulation on the command line, we first create a parameter file that specifies the parameters of the simulation(s). The downloadable file will be titled <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/mc-01-autocorrelations/parm1a" data-filename="parm1a" target="_blank" rel="noopener">`parm1a`</a>, with the following contents:

```
LATTICE="square lattice"
T=2.269186
J=1
THERMALIZATION=10000
SWEEPS=50000  
UPDATE="local"
MODEL="Ising"
{L=2;}
{L=4;}
{L=8;}
{L=16;}
{L=32;}
{L=48;}
```

This actually specifies six simulation tasks in one simulation job, all tasks having identical parameters except for the lattice length `L`.

ALPS expects one *job file* to specify the job as a whole and a *task file* for each simulation task within it, all in XML format. So in order to run the simulation, we first need to convert this parameter file. ALPS provides a simple tool to do this:

```
parameter2xml parm1a
```

in the folder of the parameter file. This will generate six task files (one for each length L) named `parm1a.task1.in.xml` through `parm1a.task6.in.xml` and a job description file `parm1a.in.xml`. We can open the job file with an XML browser to check the status of our simulation once we have started it.

The simulation can be started on a single processor by running:

```
spinmc --Tmin 10 --write-xml parm1a.in.xml
```

or on multiple processors (eight in this example) using MPI:

```
mpirun -np 8 spinmc --mpi  --Tmin 10 --write-xml parm1a.in.xml 
```

(In the following examples we will refer to the single-processor commands only.) By setting the argument `--Tmin 10`, we tell the scheduler to check if the simulation is finished every 10 seconds initially. (The time is then dynamically adapted by the scheduler according to the needs of the simulation.)

The progress of a simulation is saved in the XML output file as the simulation is run. If a simulation is halted, for example by pressing Ctrl-C or reaching the CPU time limit, it may be continued by starting the simulation with the XML output file instead of the input job file. Since our input job file was named `parm1a.in.xml`, the output file will be named `parm1a.out.xml` and we may restart the simulation by running:

```
spinmc --Tmin 10 --write-xml parm1a.out.xml
```

The option "--write-xml" tells the simulation to store the results of each simulation also in an XML output file (`parm1a.task\[1-6\].out.xml`) which you can open from the job description file parm1a.out.xml using your XML browser or alternatively by converting the output to a text file using one of the following commands:

```
firefox ./parm1a.out.xml
convert2text parm1a.out.xml
```

The results of a single task stored, for example, in `parm1a.task1.out.xml`, can be displayed by using either of the following commands:

- Linux: `firefox ./parm1a.task1.out.xml`
- MacOS: `open -a safari parm1a.task1.out.xml`
- Text output: `convert2text parm1a.task1.out.xml`

Note that writing XML files can be very slow if you perform many measurements, and it is then better to work with the binary results in the HDF5 files.

To obtain more detailed information on the simulation runs, such as to check the convergence of errors, we can convert the run files of the tasks (`parm1a.task\[1-6\].out.run1`) into XML files by typing:

```
convert2xml parm1a.task*.out.run1
```

which will generate the XML output files `parm1a.task\[1-6\].out.run1.xml`, which can be opened or converted to text just like the output XML files.

Look at all six tasks and, by studying the binning analysis in the files `parm1a.task\[1-6\].out.run1.xml`, observe that for large lattices the errors no longer converge. To create plots, we recommend using the Python tools described below.

### Setting up and running the simulation in Python

The `pyalps` package is a wrapper for ALPS: All it does is call the commands described in the previous section as if they were run in a terminal. It is superior for plotting because the output of the simulation can be read directly into a Python data structure and accessed by `matplotlib`. It also comes with a wrapper `pyalps.plot` for certain matplotlib functions to neatly plot data generated by `pyalps`.

To set up and run the simulation in Python, we create a script named <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/mc-01-autocorrelations/tutorial1a.py" data-filename="tutorial1a.py" target="_blank" rel="noopener">`tutorial1a.py`</a>. The first part of this script must import the required modules and prepare the input job and task files. Instead of writing a parameter file and using `parameter2xml`, we store a list containing each task's parameters as a dictionary, like so:

```Python
import pyalps
import matplotlib.pyplot as plt
import pyalps.plot

parms = []
for l in [2,4,8,16,32,48]:
    parms.append(
        {
            'LATTICE'        : "square lattice",
            'T'              : 2.269186,
            'J'              : 1 ,
            'THERMALIZATION' : 10000,
            'SWEEPS'         : 50000,
            'UPDATE'         : "local",
            'MODEL'          : "Ising",
            'L'              : l
        }
    )
```

and convert this into an XML job file with the function:

```Python
input_file = pyalps.writeInputFiles('parm1a',parms)
```

The `input_file` variable may be used as an input for `pyalps.runApplication` as shown below:

```Python
pyalps.runApplication('spinmc',input_file,Tmin=5,writexml=True)
```

`spinmc` is the name of the terminal command to be called. The option `writexml=True` tells ALPS to write XML files, `input_file` is the path to the XML job input file, and `Tmin=5` again tells ALPS to check every 5 seconds for completion of the simulation.

We next load the binning analysis for the absolute value of the magnetization from the output files using `pyalps.loadBinningAnalysis`, and flatten the list of lists we get with `pyalps.flatten`:

```Python
binning = pyalps.loadBinningAnalysis(pyalps.getResultFiles(prefix='parm1a'),'|Magnetization|')
binning = pyalps.flatten(binning)
```

We give each dataset a label that will appear in the plot legend to identify the lattice size:

```Python
for dataset in binning:
    dataset.props['label'] = 'L='+str(dataset.props['L'])
```

`pyalps.plot` functions will use these labels automatically. Finally, we create a plot showing the binning analysis:

```Python
plt.figure()
plt.xlabel('binning level')
plt.ylabel('Error of |Magnetization|')
pyalps.plot.plot(binning)
plt.legend()
plt.show()
```

To make separate plots for each system size we make a loop over all data sets:

```Python
for dataset in binning:
    plt.figure()
    plt.title('Binning analysis for L='+str(dataset.props['L']))
    plt.xlabel('binning level')
    plt.ylabel('Error of |Magnetization|')
    pyalps.plot.plot(dataset)
    
plt.show()
```

From the figure below, you can clearly see that the errors do not converge for large system sizes.

![](/figs/mcs01binlocal.png)

## Cluster updates

Near the critical temperature, the correlation length $\xi$ grows large and local updates become highly inefficient: each accepted move flips a single spin, so it takes $O(\xi^2)$ sweeps merely to decorrelate two neighboring spins.
This *critical slowing down* means the autocorrelation time diverges as
$$\tau \sim L^z,$$
where $z$ is the *dynamic critical exponent*.
It measures how quickly the autocorrelation time grows with the correlation length, $\tau \sim \xi^z$; at $T_C$ the correlation length is cut off by the lattice size, $\xi \sim L$, which gives $\tau \sim L^z$.
Unlike the static critical exponents, $z$ is not a property of the model alone but of the update algorithm used to simulate it: $z \approx 2$ for local updates but $z \approx 0.25$ for cluster algorithms such as Wolff or Swendsen–Wang.
Cluster updates flip entire correlated regions at once, essentially eliminating critical slowing down for the quantities measured here.

We therefore repeat the simulations with cluster updates, using fewer thermalization sweeps (the system decorrelates much faster) but more measurement sweeps to accumulate good statistics:

| **Parameter** | **Value** |
| :------- | :------- |
| THERMALIZATION | 1000 |
| SWEEPS | 100000 |
| UPDATE | "cluster" |

### Command line

The downloadable parameter file <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/mc-01-autocorrelations/parm1b" data-filename="parm1b" target="_blank" rel="noopener">`parm1b`</a> has the following contents:

```
LATTICE="square lattice"
T=2.269186
J=1
THERMALIZATION=1000
SWEEPS=100000
UPDATE="cluster"
MODEL="Ising"
{L=2;}
{L=4;}
{L=8;}
{L=16;}
{L=32;}
{L=48;}
```

Convert and run exactly as before:

```
parameter2xml parm1b
spinmc --Tmin 10 --write-xml parm1b.in.xml
```

### Python

The script <a class="alps-download" href="https://raw.githubusercontent.com/ALPSim/ALPS/master/tutorials/mc-01-autocorrelations/tutorial1b.py" data-filename="tutorial1b.py" target="_blank" rel="noopener">`tutorial1b.py`</a> follows the same structure as `tutorial1a.py`, with the updated parameters and `parm1b` as the file prefix:

```Python
import pyalps
import matplotlib.pyplot as plt
import pyalps.plot

parms = []
for l in [2,4,8,16,32,48]:
    parms.append(
        {
            'LATTICE'        : "square lattice",
            'T'              : 2.269186,
            'J'              : 1,
            'THERMALIZATION' : 1000,
            'SWEEPS'         : 100000,
            'UPDATE'         : "cluster",
            'MODEL'          : "Ising",
            'L'              : l
        }
    )

input_file = pyalps.writeInputFiles('parm1b', parms)
pyalps.runApplication('spinmc', input_file, Tmin=5, writexml=True)

binning = pyalps.loadBinningAnalysis(pyalps.getResultFiles(prefix='parm1b'), '|Magnetization|')
binning = pyalps.flatten(binning)

for dataset in binning:
    dataset.props['label'] = 'L=' + str(dataset.props['L'])

plt.figure()
plt.xlabel('binning level')
plt.ylabel('Error of |Magnetization|')
pyalps.plot.plot(binning)
plt.legend()
plt.show()
```

You will get curves looking like the ones below. The errors now level off far sooner than with local updates: for $L \le 32$ they reach a plateau and can be trusted, while for $L=48$ the error is still rising slightly at the largest binning level, so a longer run would be needed to fully converge it.

![](/figs/mcs01bincluster.png)

## Questions

Click on a question to show its answer; click again to hide it.

<details style="margin-bottom: 1rem">
<summary style="font-weight: 600; cursor: pointer">1. Are the errors converged? (To check this convert the run files as described above.)</summary>
<div style="margin: 0.6rem 0 0 1.2rem; padding-left: 0.9rem; border-left: 3px solid rgba(128,128,128,0.35)">

An error estimate is converged when it reaches a plateau as the binning level increases. The answer depends on the update scheme:

- **Local updates:** only the smallest lattices ($L=2, 4$) are clearly converged, and $L=8$ is roughly flat. For $L=16, 32, 48$ the error is still growing steeply at the largest binning level, so these errors cannot be trusted.
- **Cluster updates:** the errors plateau for $L \le 32$. For $L=48$ the error is still rising slightly at the largest binning level, so it is close to, but not fully, converged.

</div>
</details>

<details style="margin-bottom: 1rem">
<summary style="font-weight: 600; cursor: pointer">2. Why do longer autocorrelation times lead to slower error convergence?</summary>
<div style="margin: 0.6rem 0 0 1.2rem; padding-left: 0.9rem; border-left: 3px solid rgba(128,128,128,0.35)">

Consecutive measurements are correlated, so $N$ measurements contain only about $N/(1+2\tau)$ statistically independent samples. The naive error, which assumes independent samples, is therefore too small by a factor of about $\sqrt{1+2\tau}$.

Binning removes this bias only once the bins are much longer than $\tau$, because only then are neighboring bins effectively independent. A longer autocorrelation time therefore pushes the plateau to a higher binning level. At high binning levels there are few bins left, so the error estimate becomes noisy, and if $\tau$ is comparable to the length of the run, no plateau is reached at all.

(This is different from thermalization, which discards the early part of the run so that results do not depend on the initial configuration.)

</div>
</details>

<details style="margin-bottom: 1rem">
<summary style="font-weight: 600; cursor: pointer">3. On what system parameters do the autocorrelation times depend? Check by changing parameters in the input file.</summary>
<div style="margin: 0.6rem 0 0 1.2rem; padding-left: 0.9rem; border-left: 3px solid rgba(128,128,128,0.35)">

- **Temperature:** the autocorrelation time is largest near the critical temperature $T_C$, where the correlation length $\xi$ diverges. Moving away from $T_C$ (try e.g. $T=2.0$ or $T=3.0$) makes $\xi$ and hence $\tau$ much smaller.
- **System size:** at $T_C$ the correlation length is limited only by the lattice, so $\tau \sim L^z$ grows with $L$. This is why the larger lattices converge worst in the binning plots.
- **Update algorithm:** this is not a physical parameter, but it sets the dynamic critical exponent $z$ in $\tau \sim L^z$: about 2 for local updates and about 0.25 for cluster updates.

The autocorrelation time also depends on the observable being measured, so different quantities from the same run can have different $\tau$.

</div>
</details>

<details style="margin-bottom: 1rem">
<summary style="font-weight: 600; cursor: pointer">4. Can you explain why cluster updates are more efficient than local updates?</summary>
<div style="margin: 0.6rem 0 0 1.2rem; padding-left: 0.9rem; border-left: 3px solid rgba(128,128,128,0.35)">

Near $T_C$ the spins form large aligned domains of size about $\xi$. A local update tries to flip a single spin, but flipping a spin inside an aligned domain costs energy and is usually rejected. Domains therefore change only through slow, random motion of their walls, which takes about $\xi^2$ sweeps; this is critical slowing down, with $z \approx 2$.

Cluster algorithms such as Wolff or Swendsen–Wang build clusters by connecting aligned neighboring spins with probability $p = 1 - e^{-2J/T}$. These clusters match the correlated domains, and flipping a whole cluster is always accepted. A single cluster update therefore changes the configuration on the scale of $\xi$, so successive configurations decorrelate after only a few updates ($z \approx 0.25$).

The gain is not that each update is computed faster. Each update produces a far less correlated configuration, so fewer sweeps are needed for the same statistical accuracy.

</div>
</details>
