---
title: AI 助手
linkTitle: AI 助手
description: "把 ALPS 文档交给 ChatGPT、Claude 等 AI 助手：单个页面或整个网站。"
weight: 20
---

ChatGPT、Claude、Gemini、Copilot 等 AI 助手可以帮助你准备和理解 ALPS 模拟，但仅凭自身，它们常常弄错 ALPS 的细节：参数名、晶格名，或者应该运行哪个程序。让它们读取 ALPS 文档后，回答会准确得多。本网站以助手容易读取的形式提供文档。

{{< callout type="warning" >}}
助手仍可能出错。请对照教程检查它写出的参数文件，并在运行大系统之前先用小系统核对结果。
{{< /callout >}}

## 单个页面

文档和教程页面顶部有一个 **复制页面** 按钮，其菜单提供：

- **复制为 Markdown**：把页面复制为纯文本，可直接粘贴到任何助手中。
- **以 Markdown 查看**：打开页面的纯文本版本。
- **Open in ChatGPT** 和 **Open in Claude**：开始一个对话，请助手阅读该页面。

每个页面的纯文本版本位于页面地址后加 `index.md` 处，例如 [`/zh-cn/tutorials/ed/ed01/index.md`](/zh-cn/tutorials/ed/ed01/index.md)。

## 整个网站

两个文件按照 [llms.txt](https://llmstxt.org) 约定描述整个网站：

| 文件 | 内容 |
|---|---|
| [`/zh-cn/llms.txt`](/zh-cn/llms.txt) | 所有页面的列表，每页附一行说明和指向其纯文本版本的链接 |
| [`/zh-cn/llms-full.txt`](/zh-cn/llms-full.txt) | 所有页面合并为一个文件（约 1.5 MB） |

能浏览网页的助手可以从 `llms.txt` 开始，打开所需的页面，例如：

```text
请阅读 https://alps.comp-phys.org/zh-cn/llms.txt，然后回答：如何用 ALPS 计算 S=1 链的自旋能隙？
```

`llms-full.txt` 超出了许多聊天助手单条消息能接受的长度，适合能为文件建立索引的工具，例如编程助手或可上传文档的项目功能。英文版位于 `/llms.txt`，日文版位于 `/ja/llms.txt`（以及 `llms-full.txt`）。

## 把助手连接到你的 ALPS 安装

{{< callout type="info" >}}
**开发中。** ALPS 的 MCP 服务器正在 [ALPS issue #556](https://github.com/ALPSim/ALPS/issues/556) 中讨论，尚未包含在 pyalps 发布版本中。
{{< /callout >}}

MCP（Model Context Protocol，模型上下文协议）是把 AI 助手连接到你计算机上工具的开放标准。有了 ALPS 的 MCP 服务器，Claude Code、Claude Desktop、Cursor、VS Code Copilot 等助手就可以在你已安装的 `models.xml` 和 `lattices.xml` 中查找模型和晶格，在把参数文件交给你之前用 `parameter2xml` 检查，运行小规模精确对角化来验证回答，并注明所用的文档页面和论文。服务器运行在你自己的计算机上，因此回答与你安装的 ALPS 版本一致。
