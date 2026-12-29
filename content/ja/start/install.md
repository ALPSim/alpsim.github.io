---
title: インストール
description: "ALPSをインストールして最初のシミュレーションを実行する"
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

### ALPSをインストール

```ShellSession
pip install pyalps
```

{{< badge content="Linux x86_64" icon="os-linux" >}}
{{< badge content="macOS 15以降、Appleシリコン" icon="os-apple" >}}
{{< badge content="Windows（WSL経由）" icon="os-windows" >}}
{{< badge content="Python ≥ 3.10" icon="os-python" >}}

PythonパッケージとALPSのプログラム（`spinmc`、`dmrg`など）がインストールされます。pipがシステムのPythonへのインストールを拒否する場合は、[venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)または[condaの環境](https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html)を使ってください。

**その他のシステム（IntelのMac、Linux ARMなど）、並列（MPI）実行、独自のコンパイラ・数値ライブラリが必要ですか？**

<div class="btn-grid" style="grid-template-columns: repeat(2, 1fr);"><a href="../source/" class="btn btn-outlined-primary"><span class="material-icons">code</span> ソースからビルド</a><a href="../spack/" class="btn btn-outlined-primary"><span class="material-icons">inventory_2</span> Spackでインストール</a></div>

### 最初の例を実行

{{< cards >}}
  {{< card link="../mc" title="古典モンテカルロ法" subtitle="2次元Isingモデルの相転移" icon="chart-bar" >}}
  {{< card link="../qmc" title="量子モンテカルロ法" subtitle="ハイブリダイゼーション展開ソルバーによるKondoスクリーニング" icon="sparkles" >}}
  {{< card link="../dmrg" title="密度行列繰り込み群法" subtitle="Heisenberg鎖の基底状態エネルギー" icon="link" >}}
  {{< card link="../ed" title="厳密対角化法" subtitle="スピン鎖の三重項ギャップ" icon="calculator" >}}
{{< /cards >}}

### さらに学ぶ

{{< cards >}}
  {{< card link="../../tutorials" title="チュートリアル" subtitle="手法ごとのステップバイステップのシリーズ" icon="academic-cap" >}}
  {{< card link="../../documentation" title="ドキュメント" subtitle="入力ファイル、格子、モデル、Pythonインターフェース" icon="book-open" >}}
  {{< card link="../../documentation/codedev" title="独自のシミュレーションを書く" subtitle="ALPS ライブラリの上に自分のコードを構築" icon="code" >}}
  {{< card link="https://discord.com/invite/JRNWnnva9g" title="Discordで質問" subtitle="質問、問題、フィードバック" icon="discord" >}}
{{< /cards >}}

{{% /steps %}}
