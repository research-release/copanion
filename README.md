<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme-header-dark.svg">
    <img src="docs/assets/readme-header-light.svg" alt="Copanion — A general-purpose agent for trustworthy auto research." width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2612.04936"><strong>Paper</strong></a> &nbsp; | &nbsp;
  <a href="#auto-research">Auto Research</a> &nbsp; | &nbsp;
  <a href="#getting-started">Quick Start</a> &nbsp; | &nbsp;
  <a href="docs/README.md">Documentation</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-15803d?style=flat-square" alt="License: MIT"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square&amp;logo=python&amp;logoColor=white" alt="Python 3.10 or newer"></a>
  <a href="docs/usage/running-copanion.md"><img src="https://img.shields.io/badge/interfaces-CLI%20%7C%20WebUI%20%7C%20API-0d9488?style=flat-square" alt="Interfaces: CLI, WebUI, API"></a>
</p>

# Copanion

**A general-purpose AI agent for complex tasks and trustworthy research.**

Copanion uses an LLM-driven agent loop to plan work, use tools, and learn from
feedback. It works with browsers, shells, files, and search to turn a user
objective into deliverables—from code and documents to experiments and research
manuscripts. Its integrated **Auto Research** workflow adds systematic method
development, experimental evaluation, and research writing, with progress you can
inspect and redirect throughout the study.

Use the **CLI, WebUI, or API** to follow progress, inspect results, and add
instructions as the work develops.

## Auto Research

Give Copanion a research objective and the materials you have. It can investigate
the literature, formulate a problem, develop and evaluate methods, and write a
manuscript grounded in the results. Start with an open question or bring an
existing project:

| What you can do | What you get |
| --- | --- |
| **Explore a research question** | A literature review, comparison of existing solutions, and concrete research directions. |
| **Develop and evaluate methods** | Implementations, baseline comparisons, experiment results, and analysis under your evaluation settings. |
| **Write and deliver a study** | A manuscript supported by the experiments, a paper PDF, and a self-contained LaTeX source package. |

You can request a complete study or focus on the work you need. Follow progress,
inspect reports, and refine the direction during the study. Include any resource
limits or deadline in your request. The [Getting Started](#getting-started)
section below covers installation, model configuration, and launching your first study.

## Research in action

These two studies show how Copanion turns experimental feedback into successive
method designs: improving a recommender across six datasets and post-training a
language model for scientific question answering. In each replay, the **method
tree** shows explored candidates and their relationships; the **performance
curve** shows when completed experiments improve the best observed score.

### Recommendation · Six datasets

Copanion develops and evaluates methods for **full-catalog next-item retrieval**
across Beauty, Sports, Toys, Games, Yelp, and ML-1M.

**0.12349 → 0.13276** mean validation score · **+7.51%** over the original baseline.

<img src="examples/recommendation/artifacts/replay/gifs/rec-copanion.gif" alt="Copanion recommendation study: method exploration tree growing alongside the best observed validation score" width="100%">

*Score: the equal-weight mean of 24 raw validation metrics—NDCG and HR at 10 and
20 across all six datasets, with seed 42.*

### PostTrainBench · GPQA Main study

Copanion improves **scientific question answering** through post-training
Qwen3-4B-Base, evaluated on a 50-question GPQA Main subset.

**9 → 25 correct answers out of 50** · **+16 correct** over this run's baseline.

<img src="examples/recommendation/artifacts/replay/gifs/ptb-copanion.gif" alt="Copanion GPQA study: method exploration tree growing alongside the number of correct answers out of 50" width="100%">

*Score: correct answers on the first 50 GPQA Main development records. These
results describe the study subset.*

**Reproduce the recommendation study.** The
[reproduction guide](examples/recommendation/README.md) includes pinned FLAME code
and datasets, baseline verification, and a starting task prompt, together with the
saved HTML replay and GIFs.

## Features

The same agent runtime supports everyday automation and long-running research:

| Capability | What it enables |
| --- | --- |
| **Long-running, steerable execution** | Follow streamed progress, add instructions, cancel work, and restore saved sessions. Context compaction and retrievable outputs support long trajectories. |
| **Memory, experience, and preferences** | Retrieve relevant history, remember preferences, and reuse lessons from completed work. Repeated lessons can become candidate skills for review. |
| **Documents and images** | Work with PDFs, Word documents, spreadsheets, and uploaded files. Use configured vision models for images and optional OCR for text extraction. |
| **Scheduled tasks** | Run recurring or one-time tasks, with timezone-aware scheduling, execution history, and configured result delivery. See [Scheduling](docs/usage/scheduling.md). |
| **Extensible tools and workflows** | Combine browser, shell, file, and search tools with custom Skills, MCP servers, and tool implementations. |

## Benchmark performance

Beyond the research studies above, we also evaluate Copanion on general-purpose
agent benchmarks covering terminal, coding, and security tasks.

Copanion achieves the highest scores among the configurations shown on
**TerminalBench 2.1**, **JobBench**, and **WorkBuddy Code**. On WorkBuddy Security,
Copanion scores **64.01%**, compared with **64.39%** for CodeBuddy Code using the
same model and reasoning effort. Model and reasoning settings are shown under
each result.

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 640px)" srcset="docs/assets/benchmarks/agent-benchmarks-dark-mobile.svg">
  <source media="(max-width: 640px)" srcset="docs/assets/benchmarks/agent-benchmarks-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/benchmarks/agent-benchmarks-dark.svg">
  <img src="docs/assets/benchmarks/agent-benchmarks-light.svg" alt="Copanion compared with other agents: TerminalBench 2.1, 79.78%; JobBench, 33.07%; WorkBuddy Code, 78.40%; WorkBuddy Security, 64.01%. Each bar lists its model and reasoning effort." width="100%">
</picture>

On **SWE-bench Verified**, Copanion resolves **76.8%** of tasks with high
reasoning effort, up from **61.8%** with reasoning disabled. All six agents
are evaluated with **GPT-5.4 on 500 tasks** and show the same direction of
improvement; Copanion gains **15.0 percentage points**.

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 640px)" srcset="docs/assets/benchmarks/reasoning-effort-dark-mobile.svg">
  <source media="(max-width: 640px)" srcset="docs/assets/benchmarks/reasoning-effort-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/benchmarks/reasoning-effort-dark.svg">
  <img src="docs/assets/benchmarks/reasoning-effort-light.svg" alt="SWE-bench Verified resolve rates with reasoning disabled and high reasoning effort, using GPT-5.4 on 500 tasks. Copanion improves from 61.8% to 76.8%." width="100%">
</picture>

[Evaluation details and full result tables →](docs/benchmarks.md)

## Getting Started

Use **Python 3.10+** (3.11 recommended), Git, and a model endpoint that supports
tool calling and streaming. Copanion can use hosted providers, model gateways,
or local servers through a compatible API.

### 1. Install

```bash
git clone https://github.com/research-release/copanion.git
cd copanion
```

Create a virtual environment. On Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

<details>
<summary><strong>Windows PowerShell</strong></summary>

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Use an installed Python version that meets the minimum requirement. If script
activation is blocked, use `.\.venv\Scripts\python.exe` in place of `python`
in the installation commands below.

</details>

Install the runtime and Chromium for the browser tools:

```bash
python -m pip install -e .
python -m playwright install chromium
```

For platform installers, Docker, or missing system dependencies, see the
[installation guide](QUICKSTART.md).

### 2. Configure your model

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

In PowerShell, use `Copy-Item .env.example .env`. Set your provider's values:

```env
LLM_PROTOCOL=openai
API_TYPE=APIKey
OPENAI_BASE_URL=https://your-provider.example/v1
OPENAI_API_KEY=your-api-key
OPENAI_MODEL=your-model-id
OPENAI_USE_RESPONSES_API=false
```

Replace the placeholders with your service's API base, credential, and model ID.
The `OPENAI_*` keys configure the compatibility protocol across providers.
See [model connections](docs/usage/model-connections.md) for examples using
OpenRouter, Claude, Gemini, DeepSeek, OpenAI, Ollama, and vLLM.

Vector memory needs a compatible embedding service. If your chat service does
not provide embeddings, configure `MEMORY_EMBEDDING_BASE_URL` and
`MEMORY_EMBEDDING_MODEL`, or start with `MEMORY_ENABLED=false`. The
[provider guide](docs/usage/model-connections.md#embeddings-and-other-capabilities)
explains the shared authentication settings. Set `FILE_BASE_PATH` to an absolute
directory if you want to use the same stored sessions from different launch locations.

### 3. Run your first task

Start an interactive terminal session:

```bash
copanion chat
```

For example, ask: **“Inspect this repository, explain its architecture, and
identify the main entry points.”** Add instructions in the same conversation as
the task develops.

Or start the WebUI:

```bash
copanion serve --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000/chat](http://127.0.0.1:8000/chat).
The HTTP API reference is available at
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

For a single task or a saved conversation:

```bash
copanion run --stream --new-session "Inspect this repository and explain its architecture."
copanion resume --last
```

Resuming restores saved context and waits for your next instruction. Use
`copanion chat --new-session` to start an unrelated task. See
[Running Copanion](docs/usage/running-copanion.md) for CLI options, profiles,
API examples, and separate instances.

### 4. Start a research study

After installing and configuring Copanion, start a fresh terminal conversation:

```bash
copanion chat --new-session
```

You can also create a new conversation in the WebUI. Describe the research
objective, available materials, evaluation settings, and resources:

> Use auto-research to investigate [research question]. The starting code is
> [repository, branch, and commit], and the data is at [location]. Preserve
> [task, data splits, and evaluation protocol]. Compare against [baseline] using
> [metrics]. Work within [available resources]. Deliver the implementation,
> experimental analysis, and a paper draft.

Follow progress and add instructions in the same conversation. The
[recommendation example](examples/recommendation/README.md) provides concrete
code, data, baseline checks, and a starting prompt.

## Documentation

Explore the guides for your next task. Full options and implementation details
live in the documentation, alongside the setup examples above.

| Guide | What you will find |
| --- | --- |
| [Auto Research](docs/usage/auto-research.md) · [Live viewer](docs/usage/live-research-viewer.md) | Study setup, exploration, evidence, reports, and deliverables. |
| [Recommendation reproduction](examples/recommendation/README.md) | Pinned code and data, baseline checks, task prompt, and replays. |
| [Model connections](docs/usage/model-connections.md) · [Configuration](docs/configuration.md) | Providers, local servers, embeddings, and storage. |
| [Running Copanion](docs/usage/running-copanion.md) · [Session resume](docs/usage/context-resume.md) | CLI, WebUI, API, and saved conversations. |
| [Files](docs/usage/files.md) · [Memory](docs/usage/memory-and-experience.md) · [Scheduling](docs/usage/scheduling.md) | Documents, retained knowledge, reusable lessons, and recurring tasks. |
| [Integrations and extensions](docs/README.md#workflows-and-integrations) | Setup guides for connecting services and adding capabilities. |
| [Architecture](docs/design/architecture.md) · [Development](docs/development/implementation-guide.md) · [Extensions](docs/development/extending.md) | Runtime design and implementation guides. |

[Browse all documentation →](docs/README.md)

## License

Copanion is licensed under the [MIT License](LICENSE).
