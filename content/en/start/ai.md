---
title: AI Assistants
linkTitle: AI Assistants
description: "Give ChatGPT, Claude or another AI assistant the ALPS documentation, one page or the whole site."
weight: 20
---

AI assistants such as ChatGPT, Claude, Gemini or Copilot can help you set up and understand ALPS simulations, but on their own they often get ALPS details wrong: parameter names, lattice names, or which program to run. They give much better answers when they can read the ALPS documentation. This website provides it in a form assistants read easily.

{{< callout type="warning" >}}
An assistant can still make mistakes. Check the parameter files it writes against the tutorials, and check its results on a small system before running a large one.
{{< /callout >}}

## One page

Documentation and tutorial pages have a **Copy page** button at the top. Its menu offers:

- **Copy as Markdown**: copies the page as plain text, ready to paste into any assistant.
- **View as Markdown**: opens the plain-text version of the page.
- **Open in ChatGPT** and **Open in Claude**: start a chat that asks the assistant to read the page.

The plain-text version of every page is at the page address followed by `index.md`, for example [`/tutorials/ed/ed01/index.md`](/tutorials/ed/ed01/index.md).

## The whole site

Two files describe the whole site, following the [llms.txt](https://llmstxt.org) convention:

| File | Content |
|---|---|
| [`/llms.txt`](/llms.txt) | A list of all pages, with a one-line description and a link to the plain-text version of each |
| [`/llms-full.txt`](/llms-full.txt) | All pages in one file (about 1.7 MB) |

Assistants that can browse the web can start from `llms.txt` and open the pages they need, for example:

```text
Read https://alps.comp-phys.org/llms.txt, then answer: how do I compute the spin gap of an S=1 chain with ALPS?
```

`llms-full.txt` is larger than many chat assistants accept in one message. It suits tools that index files, such as coding assistants or projects with uploaded documents. The Japanese and Chinese pages have their own files at `/ja/llms.txt` and `/zh-cn/llms.txt` (and `llms-full.txt`).

## Connecting an assistant to your ALPS installation

{{< callout type="info" >}}
**In development.** An MCP server for ALPS is being discussed in [ALPS issue #556](https://github.com/ALPSim/ALPS/issues/556). It is not part of a pyalps release yet.
{{< /callout >}}

MCP (Model Context Protocol) is an open standard for connecting AI assistants to tools on your computer. With an ALPS MCP server, an assistant such as Claude Code, Claude Desktop, Cursor or VS Code Copilot could look up models and lattices in your installed `models.xml` and `lattices.xml`, check a parameter file with `parameter2xml` before giving it to you, run a small exact diagonalization to check its answer, and cite the documentation pages and papers it used. The server would run on your own computer, so answers match the ALPS version you have installed.
