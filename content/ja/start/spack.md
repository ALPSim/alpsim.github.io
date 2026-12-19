
---
title: Spackでインストール
description: "ALPS Spack インストール"
weight: 4
aliases:
  - /install/spack/
toc: true
cascade:
    type: docs
---

{{< callout type="info" >}}
現在、`spack install alps`でインストールされるのはALPS 3.0.0です。ALPS 3.1.0のSpackレシピは準備中です。利用可能になるまでは、3.1.0は[pipで](../install/)または[ソースから](../source)インストールしてください。
{{< /callout >}}

[Spack](https://spack.io)は、ALPSとそのすべての依存関係を、ご自身のディレクトリ内でソースから
ビルドします。HPCクラスタ、特にソフトウェアがすでにSpackで管理されているクラスタで使ってください。
Spackをまだセットアップしていない場合は、先にSpackの[Getting Started](https://spack.readthedocs.io/en/latest/getting_started.html)に従ってください。

```ShellSession
spack install alps
```

ビルドには長い時間がかかります。クラスタでは、ログインノードではなくバッチジョブで実行してください。

```ShellSession
spack load alps
```

新しいシェルとバッチジョブスクリプトでは毎回、このコマンドを繰り返してください。

解決しない場合は、[issueを作成](https://github.com/ALPSim/ALPS/issues)するか、
[Discord](https://discord.com/invite/JRNWnnva9g)で質問してください。
