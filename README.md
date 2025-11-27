# 🔍 Git Summarizer CLI

<div align="center">

```
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   ██████╗ ██╗████████╗███████╗██╗   ██╗███╗   ███╗           ║
║  ██╔════╝ ██║╚══██╔══╝██╔════╝██║   ██║████╗ ████║           ║
║  ██║  ███╗██║   ██║   ███████╗██║   ██║██╔████╔██║           ║
║  ██║   ██║██║   ██║   ╚════██║██║   ██║██║╚██╔╝██║           ║
║  ╚██████╔╝██║   ██║   ███████║╚██████╔╝██║ ╚═╝ ██║           ║
║   ╚═════╝ ╚═╝   ╚═╝   ╚══════╝ ╚═════╝ ╚═╝     ╚═╝           ║
║                                                               ║
║          Git Repository Intelligence & Insights               ║
╚═══════════════════════════════════════════════════════════════╝
```

**Analyze any Git repository and generate intelligent summaries with LLM-powered insights.**

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Examples](#-examples) • [Architecture](#-architecture) • [Contributing](#-contributing) • [Support](#-support-the-project)

</div>

---

## ✨ Why Git Summarizer?

Ever joined a new project and wondered:
- 🤔 *"What's the commit history like?"*
- ⚠️ *"Which files are the riskiest?"*
- 👥 *"Who knows what in this codebase?"*
- 📊 *"What patterns do the commits follow?"*

**Git Summarizer** answers all these questions in seconds, providing actionable insights through beautiful terminal output and optional LLM-powered summaries.

---

## 🚀 Features

### 📜 **Git History Analysis**
- Total commits, authors, and timeline
- Commit tempo (daily/weekly/monthly averages)
- Longest inactive periods
- Code churn statistics

### 🔥 **Major Change Detection**
- Identify high-impact commits
- Track large diffs and refactors
- Calculate commit "impact scores"

### ⚠️ **Riskiest Files Identification**
Score files by:
- Change frequency
- Total lines modified
- Number of contributors
- Recency of changes
- Estimated complexity

### 👥 **Developer Hotspots**
- Top contributors by commits and lines
- File ownership mapping
- Knowledge concentration analysis
- Bus factor calculation

### 📝 **Commit Pattern Analysis**
- Detect keywords: `fix`, `feat`, `refactor`, `docs`, etc.
- Generate frequency tables
- Identify team conventions

### 🔍 **Anomaly Detection**
- Unusually large commits
- Commit spikes
- Suspicious patterns

### 🤖 **LLM-Powered Summaries**
- Executive summaries for leadership
- Technical deep-dives for engineers
- Risk-focused reports
- Comprehensive analysis

---

## 📦 Installation

### Using pip

```bash
pip install git-summarizer
```

### From Source

```bash
git clone https://github.com/git-summarizer/git-summarizer.git
cd git-summarizer
pip install -e .
```

### Development Setup

```bash
pip install -e ".[dev]"
```

---

## 🎯 Usage

### Basic Analysis

```bash
# Analyze current directory
gitsum summarize .

# Analyze a specific repository
gitsum summarize ~/projects/my-repo

# Analyze with commit limit
gitsum summarize . --limit-commits 500
```

### 🌐 Remote Repository Analysis

Analyze any public Git repository directly by URL:

```bash
# GitHub repositories
gitsum summarize https://github.com/fastapi/fastapi

# GitLab repositories
gitsum summarize https://gitlab.com/gitlab-org/gitlab

# BitBucket repositories
gitsum summarize https://bitbucket.org/user/repo

# Shallow clone for faster analysis (last 100 commits)
gitsum summarize https://github.com/user/repo --shallow

# Custom clone depth
gitsum summarize https://github.com/user/repo --clone-depth 500
```

### Advanced Options

```bash
# Use different LLM provider
gitsum summarize . --provider openai

# Choose summary style
gitsum summarize . --style executive    # For leadership
gitsum summarize . --style technical    # For engineers
gitsum summarize . --style risk         # Risk-focused
gitsum summarize . --style comprehensive  # Everything (default)

# Export to JSON
gitsum summarize . --json output.json

# Skip LLM summarization
gitsum summarize . --no-llm

# Enable debug mode
gitsum summarize . --debug
```

### Environment Variables

```bash
# Set OpenAI API key for LLM summaries
export OPENAI_API_KEY=sk-your-key-here
```

---

## 📋 Examples

### Quick Start

```bash
$ gitsum summarize .
```

**Output:**
```
╔═══════════════════════════════════════════════════════════════╗
║   ██████╗ ██╗████████╗███████╗██╗   ██╗███╗   ███╗           ║
║  ██╔════╝ ██║╚══██╔══╝██╔════╝██║   ██║████╗ ████║           ║
║  ...                                                          ║
╚═══════════════════════════════════════════════════════════════╝

Analyzing repository: /home/user/my-project
✓ Loaded 1,247 commits

═════════════════════════════════════════════════════════════════

╭──────────────────── 📜 Git History Summary ────────────────────╮
│ ╭────────────────────┬─────────────────────────────────╮       │
│ │ 📊 Total Commits   │ 1,247                           │       │
│ │ 👥 Contributors    │ 23                              │       │
│ │ 📅 First Commit    │ 2021-03-15                      │       │
│ │ 📅 Last Commit     │ 2024-11-24                      │       │
│ │ 📈 Daily Avg       │ 0.93 commits                    │       │
│ │ 📈 Weekly Avg      │ 6.5 commits                     │       │
│ │ ⏸️  Longest Gap     │ 45 days                         │       │
│ │ ➕ Lines Added     │ 156,234                         │       │
│ │ ➖ Lines Deleted   │ 89,102                          │       │
│ ╰────────────────────┴─────────────────────────────────╯       │
╰────────────────────────────────────────────────────────────────╯

            ⚠️ Riskiest Files
┏━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┓
┃ File                     ┃ Risk ┃ Changes ┃ Authors  ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━┩
│ src/core/engine.py       │ 87.3 │ 156     │ 8        │
│ src/api/handlers.py      │ 72.1 │ 89      │ 6        │
│ src/utils/helpers.py     │ 65.4 │ 67      │ 5        │
└──────────────────────────┴──────┴─────────┴──────────┘

            📝 Commit Message Patterns

  fix          ████████████████████░░░░░░░░░░   312  (25.0%)
  feat         █████████████░░░░░░░░░░░░░░░░░   198  (15.9%)
  refactor     ████████░░░░░░░░░░░░░░░░░░░░░░   124  (9.9%)
  docs         ██████░░░░░░░░░░░░░░░░░░░░░░░░    89  (7.1%)
  test         █████░░░░░░░░░░░░░░░░░░░░░░░░░    78  (6.3%)

  🚌 Bus Factor: 3
```

See [EXAMPLES.md](EXAMPLES.md) for more detailed examples.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         CLI Layer                            │
│                    (Typer + Rich UI)                         │
├─────────────────────────────────────────────────────────────┤
│                      Core Analyzers                          │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐    │
│  │ GitAnalyzer │  │ RiskAnalyzer │  │ ContributorAnalyzer│   │
│  └─────────────┘  └──────────────┘  └──────────────────┘    │
├─────────────────────────────────────────────────────────────┤
│                     LLM Provider Layer                       │
│  ┌─────────────────┐  ┌──────────────────────────────┐      │
│  │  BaseProvider   │  │  OpenAIProvider              │      │
│  │  (Abstract)     │  │  (GPT-4o-mini)               │      │
│  └─────────────────┘  └──────────────────────────────┘      │
├─────────────────────────────────────────────────────────────┤
│                      Data Models                             │
│        (Pydantic: CommitInfo, RiskFile, etc.)               │
├─────────────────────────────────────────────────────────────┤
│                      Git Backend                             │
│                      (GitPython)                             │
└─────────────────────────────────────────────────────────────┘
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed design documentation.

---

## 🔌 Provider System

Git Summarizer uses a pluggable provider system for LLM integration:

### Built-in Providers

| Provider | Model | Description |
|----------|-------|-------------|
| `openai` | gpt-4o-mini | Default, high-quality summaries |

### Adding Custom Providers

```python
from gitsum.providers.base import BaseProvider, SummaryStyle

class MyProvider(BaseProvider):
    def generate_summary(self, sections: dict, style: SummaryStyle) -> str:
        # Your implementation
        pass
    
    def is_available(self) -> bool:
        # Check if provider is configured
        return True
```

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=gitsum

# Run specific test file
pytest tests/test_analyzer.py
```

---

## 🤝 Contributing

We welcome contributions! Here's how to get started:

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Make your changes**
4. **Run tests**
   ```bash
   pytest
   ```
5. **Submit a pull request**

### Development Guidelines

- Follow [PEP 8](https://pep8.org/) style guide
- Use [Black](https://black.readthedocs.io/) for formatting
- Add tests for new features
- Update documentation as needed

---

## ☕ Support the Project

If this repo saved you time or sparked an idea, consider buying me a coffee to keep the prompts flowing. ❤️ 

<a href="https://buymeacoffee.com/connectankush">
  <img src="img/bmc.png" alt="Buy Me a Coffee" width="150">
</a>

[https://buymeacoffee.com/connectankush](https://buymeacoffee.com/connectankush)

Your support and feedback are valuable in maintaining and improving the extension.

<a href="https://buymeacoffee.com/connectankush">
  <img src="img/bmc-qr-code.png" alt="Buy Me a Coffee QR" width="150">
</a>

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [GitPython](https://gitpython.readthedocs.io/) for Git repository access
- [Typer](https://typer.tiangolo.com/) for CLI framework
- [Rich](https://rich.readthedocs.io/) for beautiful terminal output
- [OpenAI](https://openai.com/) for LLM capabilities

---

<div align="center">

**Made with ❤️ by the Git Summarizer Team**

[Report Bug](https://github.com/git-summarizer/git-summarizer/issues) • [Request Feature](https://github.com/git-summarizer/git-summarizer/issues)

</div>

