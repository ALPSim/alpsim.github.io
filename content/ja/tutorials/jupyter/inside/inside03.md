---
title: "Inside ALPS 3：どのフレームワークがプログラムを動かしているのか"
linkTitle: "Inside ALPS 3：どのフレームワークがプログラムを動かしているのか"
description: "scheduler、parapack、mcbase の各フレームワーク：実行の中断と再開、ファイルの比較、mcbase 上でのモンテカルロプログラムの作成。"
toc: true
math: true
weight: 3
cascade:
    type: docs
---
ALPS のシミュレーションプログラムはどれも**フレームワーク**（コードマップの第 3 層）の上に作られています。フレームワークとは、プログラムのうち物理ではない部分のことです。パラメータを読み込み、各タスクを実行し、いつ停止するかを判断し、チェックポイントを保存し、停止した計算を再開し、誤差棒を計算します。ALPS には 3 つのフレームワークがあり、プログラムがどれを使っているかによって、実行・停止・再開の方法が決まります。

**このノートブックで学ぶこと**

- フレームワークが行う処理を順を追って理解する
- プログラムがどのフレームワークを使っているかを見分ける
- **parapack**（`loop`）と **scheduler**（`dirloop_sse`）が時間制限で停止し、チェックポイントから再開する仕組みと、両者のファイルの違いを知る
- **mcbase** の上に小さなモンテカルロプログラムを Python で書いて、その仕組みを理解する

**必要なもの** `pip install pyalps`。pyalps 3.1.0 で動作確認しています。計算で生成されるファイルについては [Inside ALPS 1](../inside01/) で説明しています。

ノートブックをダウンロード: [inside-03-frameworks.ipynb](/codes/inside/ja/inside-03-frameworks.ipynb)

## 1. フレームワークの役割

```text
 parameters (job file, parameter file or dict)
   │
   ▼  read the parameters, make one task per parameter set
   │
   ├─▶ for each task:
   │      start one or more independent Monte Carlo runs ("clones" or "runs")
   │      │
   │      │  ┌────────────────────────────────────────────┐
   │      └─▶│ repeat:  update()   ← the program's physics │
   │         │          measure()  ← the program's physics │
   │         │ until the work is done or time is up        │
   │         └────────────────────────────────────────────┘
   │      save a checkpoint (configuration + measurements)
   │      combine the runs, compute means and error bars → results file
   │
   ▼
 results (.out.h5)  — or checkpoints to continue from next time
```

プログラムが用意するのは *physics* と記された 2 つの部分だけです。それ以外はすべてフレームワークが担います。ALPS では次のとおりです。

| フレームワーク | ソース | これを使うプログラム | 見分け方 |
| :--- | :--- | :--- | :--- |
| **scheduler** | `src/alps/scheduler` | `spinmc`, `dirloop_sse`, `worm`, `qwl`, `fulldiag`, `sparsediag`, `dmrg`, `hirschfye` | ログに `using the ALPS parallelizing scheduler`、ファイル `*.run1.h5` |
| **parapack** | `src/alps/parapack` | `loop`, `simplemc` | ログに `using ALPS/parapack scheduler`、ファイル `*.clone1.h5` |
| **mcbase** | `src/alps/mc` | `ct-hyb-segment`, `hybridization`, `interaction`, `ctaux`、Python のシミュレーション | XML ジョブではなくパラメータまたは HDF5 の入力、`update` と `measure` を持つ Python クラス |

scheduler が最も古く、parapack はスレッド、温度セット、レプリカ交換を加えたもの、mcbase は ALPSCore に由来する最も新しいものです。物理はフレームワークに依存せず、違うのはプログラムの動かし方だけです。

```python
import os, subprocess, time
import pyalps
import pyalps.hdf5 as hdf5

pkg = os.path.dirname(pyalps.__file__)
workdir = "inside03"
os.makedirs(workdir, exist_ok=True)
os.chdir(workdir)
for f in os.listdir("."):
    os.remove(f)

def run(program, *args):
    # ALPS プログラムを実行し、ログのうち引用案内の枠以外の行を返す
    out = subprocess.run([pyalps.check_existence(program), *args],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return [l for l in out.stdout.splitlines() if l.strip() and not l.startswith("*")]

def count(h5file, observable="Energy Density"):
    # 結果ファイル中の観測量の測定回数と現在の推定値
    ar = hdf5.archive(h5file, "r")
    base = "/simulation/results/" + observable
    return ar[base + "/count"], ar[base + "/mean/value"], ar[base + "/mean/error"]
```

## 2. 両方のプログラムで同じモデルを使う

16 × 16 の正方格子上のスピン 1/2 ハイゼンベルク反強磁性体を $T = 0.3$ でシミュレーションします。1 回の計算に数秒かかるよう、スイープ数を十分に大きくとります。2 つのプログラムは同じパラメータを読み込みます。

```python
parms = {
    "LATTICE": "square lattice",
    "L": 16,
    "MODEL": "spin",
    "local_S": 0.5,
    "J": 1,
    "T": 0.3,
    "THERMALIZATION": 2000,
    "SWEEPS": 60000,
    "SEED": 3,
}
pp_job = pyalps.writeInputFiles("pp", [dict(parms, ALGORITHM="loop")])
ss_job = pyalps.writeInputFiles("ss", [parms])
print(pp_job, ss_job)
```

```text
pp.in.xml ss.in.xml
```

## 3. parapack: `loop`

scheduler または parapack の上に作られたプログラムは `-T seconds`（または `--time-limit`）を受け付け、指定した時間が経つと計算を停止します。`loop` に 2 秒を与えますが、これでは計算は終わりません。

```python
log = run("loop", "-T", "2", "pp.in.xml")
print("\n".join(l for l in log if "parapack" in l or "time limit" in l or "suspended (" in l))
print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("pp")))
```

```text
using ALPS/parapack scheduler
  time limit = 2 seconds
[2026-Dec-20 11:24:03]: time limit reached
[2026-Dec-20 11:24:03]: clone[1,1] suspended (59.5% done) on threadgroup[1]

files: ['pp.in.xml', 'pp.task1.clone1', 'pp.task1.clone1.h5', 'pp.task1.in.xml', 'pp.task1.out.h5', 'pp.task1.out.xml']
```

parapack はクローン（clone）を**中断（suspended）**し、2 つのチェックポイントファイルを書き出しました。

- `pp.task1.clone1.h5` には、パラメータ、計算のログ、それまでの測定結果が入っています。
- `pp.task1.clone1` にはシミュレーションの配位そのもの（ループとスピン）が入っており、停止したところから正確に再開できます。

parapack はそれまでのデータの評価も行っています。`pp.task1.out.h5` にはすでに結果が入っていますが、最後まで終えた計算に比べて測定回数が少なく、誤差棒が大きくなっています。

```python
n, mean, err = count("pp.task1.out.h5")
print(f"after 2 s:  {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
after 2 s:   34864 measurements, E/N = -0.65976 ± 0.00036
```

再開するには、**同じジョブファイル**でもう一度実行します。parapack は中断されたクローンを見つけ、そのチェックポイントを読み込んで計算を続けます。時間制限を付けなければ最後まで実行されます。

```python
log = run("loop", "pp.in.xml")
print("\n".join(l for l in log if "resuming" in l or "finished" in l))
n, mean, err = count("pp.task1.out.h5")
print(f"\nfinished:   {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
print("files:", sorted(f for f in os.listdir(".") if f.startswith("pp")))
```

```text
  new = 1, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 0, skipped = 0
[2026-Dec-20 11:24:03]: resuming a suspended clone[1,1] on threadgroup[1]
[2026-Dec-20 11:24:05]: clone[1,1] finished on threadgroup[1]
[2026-Dec-20 11:24:05]: all tasks have been finished
  new = 0, running = 0, continuing = 0, suspended = 0, finished = 0, completed = 1, skipped = 0

finished:    60000 measurements, E/N = -0.65956 ± 0.00027
files: ['pp.in.xml', 'pp.out.xml', 'pp.task1.clone1.h5', 'pp.task1.in.xml', 'pp.task1.out.h5', 'pp.task1.out.xml']
```

測定回数は中断なしの計算と同じく `SWEEPS` になりました。配位ファイル `pp.task1.clone1` はなくなっています。parapack はこのファイルを終了していないクローンについてだけ保持します。

## 4. scheduler: `dirloop_sse`

scheduler は時間制限を数秒おきにしか確認しません。`--Tmin` と `--Tmax` で確認の間隔の最小値と最大値を設定します（デフォルトは 60 秒と 900 秒）。2 秒の制限がすぐに検出されるよう、両方を 1 秒に設定します。

```python
log = run("dirloop_sse", "-T", "2", "--Tmin", "1", "--Tmax", "1", "ss.in.xml")
print("\n".join(l for l in log if "scheduler" in l or "Time limit" in l or "Checkpointing" in l))
print("\nfiles:", sorted(f for f in os.listdir(".") if f.startswith("ss")))
n, mean, err = count("ss.task1.out.h5")
print(f"\nafter 2 s:  {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
using the ALPS parallelizing scheduler
Time limit exceeded
Checkpointing Simulation 1

files: ['ss.in.xml', 'ss.out.xml', 'ss.task1.in.xml', 'ss.task1.out.h5', 'ss.task1.out.run1', 'ss.task1.out.run1.h5', 'ss.task1.out.xml']

after 2 s:   50054 measurements, E/N = -0.65984 ± 0.00029
```

scheduler のファイルは parapack のものとは異なります。

- チェックポイントは `ss.task1.out.run1.h5` と `ss.task1.out.run1` です（*クローン*ではなく*ラン*（run））。
- ジョブの出力ファイル `ss.out.xml` がすでに書き出されており、タスクが実行中であることが記録されています。

```python
print(open("ss.out.xml").read())
```

```text
<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="/path/to/site-packages/pyalps/xml/ALPS.xsl"?>
<JOB xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://xml.comp-phys.org/2003/8/job.xsd">
  <TASK status="running">
    <INPUT file="ss.task1.out.xml"/>
  </TASK>
</JOB>
```

再開するには、各タスクの進行状況を記録している**出力**ファイル `ss.out.xml` を指定してプログラムを実行します。`ss.in.xml` を再び実行すると、新しいランが最初から始まり、結果が上書きされてしまいます。

```python
log = run("dirloop_sse", "--Tmin", "1", "--Tmax", "1", "ss.out.xml")
print("\n".join(l for l in log if "Loading" in l or "Finished" in l))
n, mean, err = count("ss.task1.out.h5")
print(f"\nfinished:   {n:6d} measurements, E/N = {mean:.5f} ± {err:.5f}")
```

```text
Loading information about run 1 from file /home/user/inside03/ss.task1.out.run1
Loading run 1 locally on 0
Finished with everything.

finished:    60000 measurements, E/N = -0.65996 ± 0.00026
```

2 つのプログラムは同じモデルをシミュレーションしたので、エネルギーは誤差棒の範囲内で一致するはずです。

```python
(_, a, da), (_, b, db) = count("pp.task1.out.h5"), count("ss.task1.out.h5")
print(f"loop        {a:.5f} ± {da:.5f}")
print(f"dirloop_sse {b:.5f} ± {db:.5f}")
print(f"difference  {(a - b) / (da**2 + db**2) ** 0.5:+.1f} combined error bars")
```

```text
loop        -0.65956 ± 0.00027
dirloop_sse -0.65996 ± 0.00026
difference  +1.1 combined error bars
```

## 5. mcbase: 物理を書けば、フレームワークが付いてくる

mcbase は Python から `pyalps.ngs.mcbase` として使えるため、最も直接的に利用できるフレームワークです。4 つのメソッドを持つクラスを書けば、残りは継承によって得られます。

| 自分で書くもの | mcbase が提供するもの |
| :--- | :--- |
| `update()`: 1 モンテカルロスイープ | `self.parameters`、`self.random`（シード付きの乱数生成器） |
| `measure()`: 観測量の記録 | `self.measurements`（ビニングと誤差解析付き） |
| `fraction_completed()`: 作業の進捗の割合 | `run(stop)`: 完了するか `stop()` が真になるまでの update/measure ループ |
| `save(ar)`、`load(ar)`: 独自の状態 | パラメータ、測定結果、乱数生成器の HDF5 への保存と読み込み |

1 次元イジング模型 $H = -\sum_i s_i s_{i+1}$ を、単一スピンのメトロポリス更新で扱う例を示します。

```python
import numpy as np
import pyalps.ngs as ngs

class IsingChain(ngs.mcbase):
    def __init__(self, parms, seed=42):
        ngs.mcbase.__init__(self, parms, seed)
        self.measurements << ngs.RealObservable("Energy Density")
        self.measurements << ngs.RealObservable("Magnetization^2")
        self.L = int(self.parameters["L"])
        self.beta = 1.0 / float(self.parameters["T"])
        self.thermalization = int(self.parameters["THERMALIZATION"])
        self.total = int(self.parameters["SWEEPS"])
        self.sweeps = 0
        self.spins = np.array([1.0 if self.random() < 0.5 else -1.0 for _ in range(self.L)])

    def update(self):
        for _ in range(self.L):
            i = int(self.L * self.random())
            field = self.spins[(i + 1) % self.L] + self.spins[i - 1]
            if self.random() < np.exp(-2 * self.beta * self.spins[i] * field):
                self.spins[i] *= -1

    def measure(self):
        self.sweeps += 1
        if self.sweeps > self.thermalization:
            self.measurements["Energy Density"] << -np.dot(self.spins, np.roll(self.spins, 1)) / self.L
            self.measurements["Magnetization^2"] << self.spins.mean() ** 2

    def fraction_completed(self):
        if self.sweeps < self.thermalization:
            return 0.0
        return (self.sweeps - self.thermalization) / self.total

    def save(self, ar):
        ngs.mcbase.save(self, ar)
        ar["checkpoint/sweeps"] = self.sweeps
        ar["checkpoint/spins"] = self.spins

    def load(self, ar):
        ngs.mcbase.load(self, ar)
        self.sweeps = int(ar["checkpoint/sweeps"])
        self.spins = np.array(ar["checkpoint/spins"])
```

`run(stop)` は、`fraction_completed()` が 1 に達するか `stop()` が `True` を返すまで、`update()` と `measure()` を呼び出します。ここでは時間制限を模して 5000 スイープで停止し、チェックポイントを保存してから、新しいプロセスがするのと同じように**新しい**オブジェクトで計算を続けます。

```python
ising_parms = {"L": 16, "T": 2.0, "THERMALIZATION": 1000, "SWEEPS": 20000}

sim = IsingChain(ising_parms, seed=42)
done = sim.run(lambda: sim.sweeps >= 5000)
print("finished:", done, " sweeps:", sim.sweeps, f" fraction: {sim.fraction_completed():.2f}")

with hdf5.archive("ising.clone0.h5", "w") as ar:
    ar["/"] = sim                       # sim.save(ar) が呼ばれる

resumed = IsingChain(ising_parms, seed=42)
with hdf5.archive("ising.clone0.h5", "r") as ar:
    resumed.load(ar)
print("resumed at sweep", resumed.sweeps)
done = resumed.run(lambda: False)
print("finished:", done, " sweeps:", resumed.sweeps)
```

```text
finished: False  sweeps: 5000  fraction: 0.20
resumed at sweep 5000
finished: True  sweeps: 21000
```

`collectResults` は測定結果を誤差棒付きの結果にまとめ、`saveResults` はそれを C++ のプログラムと同じ構造で書き出します。そのため、`loadMeasurements` は他の ALPS の結果ファイルと同じようにこれを読み込めます。

```python
results = ngs.collectResults(resumed)
with hdf5.archive("ising.out.h5", "w") as ar:
    ngs.saveResults(results, resumed.parameters, ar, "/simulation/results")

E = pyalps.loadMeasurements(["ising.out.h5"], ["Energy Density"])[0][0].y[0]

# 周期境界イジング環の厳密なエネルギー: E/N = -t (1 + t^(L-2)) / (1 + t^L), t = tanh(beta)
L, beta = 16, 1 / 2.0
t = np.tanh(beta)
exact = -t * (1 + t ** (L - 2)) / (1 + t ** L)
print(f"Monte Carlo {E.mean:.5f} ± {E.error:.5f}   exact {exact:.5f}"
      f"   difference {(E.mean - exact) / E.error:+.1f} error bars")
```

```text
Monte Carlo -0.46420 ± 0.00227   exact -0.46212   difference -0.9 error bars
```

mcbase の上に作られた C++ のプログラム（`ct-hyb-segment`, `hybridization`, `interaction`, `ctaux`）も、`update` と `measure` を C++ で書くという同じ方法で作られています。[Inside ALPS 4](../inside04/) ではそのうちの 1 つを実行します。

## 6. まとめ

| | scheduler | parapack | mcbase |
| :--- | :--- | :--- | :--- |
| 例 | `dirloop_sse` | `loop` | 上の `IsingChain`、`ct-hyb-segment` |
| 入力 | XML ジョブ（`writeInputFiles`, `parameter2xml`） | XML ジョブ | パラメータ（dict、ファイル、HDF5） |
| チェックポイント | `*.out.run1.h5` + `*.out.run1` | `*.clone1.h5` + `*.clone1` | `save` が書き出すもの（慣例で `*.clone0.h5`） |
| 停止 | `-T seconds`（`--Tmin` … `--Tmax` 秒ごとに確認） | `-T seconds` | `run` の `stop` コールバック |
| 再開 | `*.out.xml` を指定して実行 | `*.in.xml` を指定して再実行 | チェックポイントを `load` し、再び `run` を呼ぶ |
| 結果 | `*.task1.out.h5` | `*.task1.out.h5` | `saveResults` → 同じ構造 |
| 並列化 | MPI（`--mpi`） | スレッド（`-r`, `-p`）と MPI | MPI（C++ の `mpiadapter`） |
| その他の機能 | | 温度セット、レプリカ交換 | Python のサブクラス |

- プログラムの物理は update と measure のステップにあり、停止、チェックポイント、誤差解析はフレームワークが提供します。
- プログラムのフレームワークを知るには、ログの最初の数行かチェックポイントファイルを見ます。
- `runApplication` では、時間制限を `T=seconds` として渡します。（pyalps 3.1.0 では `runApplication(..., Tmax=…)` が綴りの誤ったオプションを渡してしまうため、`--Tmax` が必要なときは上の例のようにプログラムを直接呼び出してください。）

**次へ：** [Inside ALPS 4：プログラムからプログラムへ](../inside04/) では、DMFT 計算のデータが `dmft` から不純物ソルバーを経て `maxent` へ渡る流れを追います。
