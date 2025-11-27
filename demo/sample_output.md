# 📊 Git Summarizer Sample Output

This is a sample output from running `gitsum summarize` on a real-world open source project.

---

## Command

```bash
$ gitsum summarize ~/projects/fastapi --style comprehensive
```

---

## Output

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

Analyzing repository: /home/user/projects/fastapi
✓ Loaded 4,532 commits

═════════════════════════════════════════════════════════════════

╭──────────────────────── 📜 Git History Summary ────────────────────────╮
│                                                                         │
│   ╭────────────────────┬──────────────────────────────────────╮        │
│   │ 📊 Total Commits   │ 4,532                                │        │
│   │ 👥 Contributors    │ 412                                  │        │
│   │ 📅 First Commit    │ 2018-12-08                           │        │
│   │ 📅 Last Commit     │ 2024-11-24                           │        │
│   │ 📈 Daily Avg       │ 2.08 commits                         │        │
│   │ 📈 Weekly Avg      │ 14.6 commits                         │        │
│   │ 📈 Monthly Avg     │ 62.4 commits                         │        │
│   │ ⏸️  Longest Gap     │ 12 days                              │        │
│   │ ➕ Lines Added     │ 892,456                              │        │
│   │ ➖ Lines Deleted   │ 234,891                              │        │
│   ╰────────────────────┴──────────────────────────────────────╯        │
│                                                                         │
╰─────────────────────────────────────────────────────────────────────────╯

                    🔥 Major Changes (Top Impact)
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━┓
┃ SHA        ┃ Author          ┃ Message                                  ┃ Impact  ┃ Files ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━┩
│ a7b3c9d2   │ sebastianram... │ 🔧 Upgrade Starlette requirement to ...  │  12,456 │    89 │
│ f8e2d1c4   │ sebastianram... │ ♻️ Refactor internal routing system      │   8,934 │    67 │
│ c3d4e5f6   │ dependabot[bot] │ Bump starlette from 0.27.0 to 0.31.0    │   7,821 │    45 │
│ b2c3d4e5   │ sebastianram... │ ✨ Add support for Annotated dependencies│   6,543 │    34 │
│ e5f6g7h8   │ tiangolo        │ 📝 Update documentation for new release │   5,678 │   123 │
│ d4e5f6g7   │ github-actio... │ 🔧 Update pre-commit hooks              │   4,567 │    23 │
│ g7h8i9j0   │ sebastianram... │ 🐛 Fix OpenAPI schema generation        │   3,456 │    18 │
└────────────┴─────────────────┴──────────────────────────────────────────┴─────────┴───────┘

                           ⚠️ Riskiest Files
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ File                                         ┃ Risk  ┃ Changes ┃ Authors ┃ Factors                   ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ fastapi/applications.py                      │  89.4 │     234 │      56 │ High frequency, Complex   │
│ fastapi/routing.py                           │  87.2 │     198 │      48 │ Many contributors (+3)    │
│ fastapi/dependencies/utils.py                │  82.1 │     167 │      42 │ Heavy churn               │
│ fastapi/openapi/utils.py                     │  78.5 │     145 │      38 │ Recently modified         │
│ fastapi/params.py                            │  72.3 │     123 │      35 │ Frequently touched        │
│ ...astapi/dependencies/models.py             │  68.9 │     112 │      31 │ High complexity           │
│ fastapi/security/oauth2.py                   │  64.2 │      98 │      28 │ Security-sensitive        │
│ fastapi/responses.py                         │  58.7 │      87 │      25 │ Moderate risk             │
│ fastapi/encoders.py                          │  52.4 │      76 │      22 │ Low-moderate risk         │
│ tests/test_application.py                    │  48.1 │      67 │      19 │ Test file                 │
└──────────────────────────────────────────────┴───────┴─────────┴─────────┴───────────────────────────┘

                         👥 Developer Hotspots
┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Contributor          ┃ Commits ┃ Lines +    ┃ Lines -    ┃ Expertise                      ┃
┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Sebastián Ramírez    │   2,145 │   +456,789 │   -123,456 │ fastapi, docs                  │
│ dependabot[bot]      │     312 │    +45,678 │    -34,567 │ dependencies                   │
│ github-actions[bot]  │     234 │    +23,456 │    -12,345 │ automation                     │
│ Marcelo Trylesinski  │     156 │    +34,567 │    -18,234 │ fastapi/routing, tests         │
│ Yurii Karabas        │      98 │    +18,345 │     -8,567 │ fastapi/security               │
│ David Montague       │      87 │    +15,678 │     -7,234 │ docs, examples                 │
│ pre-commit-ci[bot]   │      76 │     +5,678 │     -4,567 │ formatting                     │
│ Kludex               │      65 │    +12,345 │     -5,678 │ fastapi/dependencies           │
└──────────────────────┴─────────┴────────────┴────────────┴────────────────────────────────┘

  🚌 Bus Factor: 2

                     📝 Commit Message Patterns

  fix          ████████████████████████░░░░░░   856  (18.9%)
  feat         ██████████████████░░░░░░░░░░░░   678  (15.0%)
  docs         █████████████████░░░░░░░░░░░░░   634  (14.0%)
  refactor     ██████████░░░░░░░░░░░░░░░░░░░░   423  (9.3%)
  test         █████████░░░░░░░░░░░░░░░░░░░░░   389  (8.6%)
  chore        ████████░░░░░░░░░░░░░░░░░░░░░░   345  (7.6%)
  perf         ███░░░░░░░░░░░░░░░░░░░░░░░░░░░   134  (3.0%)
  security     ██░░░░░░░░░░░░░░░░░░░░░░░░░░░░    89  (2.0%)

                        🔍 Detected Anomalies
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Severity   ┃ Type            ┃ Description                                        ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 🔴 HIGH    │ large_commit    │ Unusually large commit: 12,456 lines changed       │
│ 🟠 MEDIUM  │ large_commit    │ Unusually large commit: 8,934 lines changed        │
│ 🟡 LOW     │ commit_spike    │ Unusual spike: 47 commits on 2024-03-15            │
│ 🟡 LOW     │ commit_spike    │ Unusual spike: 38 commits on 2024-01-22            │
└────────────┴─────────────────┴────────────────────────────────────────────────────┘

╭─────────────────────────── 🤖 AI Summary ───────────────────────────╮
│                                                                      │
│ # FastAPI Repository Analysis                                        │
│                                                                      │
│ ## Overview                                                          │
│                                                                      │
│ FastAPI is a **highly active, well-maintained** open-source         │
│ project with strong development velocity. The repository shows      │
│ consistent activity over 6 years with 4,532 commits from 412        │
│ contributors.                                                        │
│                                                                      │
│ ## Key Findings                                                      │
│                                                                      │
│ ### ✅ Strengths                                                     │
│ - **Active development**: 14.6 commits/week average                 │
│ - **Strong documentation focus**: 14% of commits are docs           │
│ - **Large contributor base**: 412 unique contributors               │
│ - **Regular releases**: Short inactive periods (max 12 days)        │
│                                                                      │
│ ### ⚠️ Areas of Concern                                             │
│ - **Low bus factor (2)**: Heavy reliance on lead maintainer         │
│ - **High-risk core files**: `applications.py` and `routing.py`      │
│   have risk scores above 85                                         │
│ - **Complex dependency graph**: Utils module has high churn         │
│                                                                      │
│ ## Risk Assessment                                                   │
│                                                                      │
│ | Risk Area | Level | Details |                                     │
│ |-----------|-------|---------|                                     │
│ | Bus Factor | 🔴 High | 47% of commits from 1 contributor |        │
│ | Code Hotspots | 🟡 Medium | 3 files with risk > 80 |              │
│ | Maintenance | 🟢 Low | Active, regular updates |                  │
│ | Security | 🟢 Low | 2% security-focused commits |                 │
│                                                                      │
│ ## Recommendations                                                   │
│                                                                      │
│ 1. **Reduce bus factor risk**                                       │
│    - Document critical decision-making processes                    │
│    - Encourage more core contributor development                    │
│                                                                      │
│ 2. **Address high-risk files**                                      │
│    - `applications.py`: Consider splitting into smaller modules     │
│    - `routing.py`: Add comprehensive test coverage                  │
│                                                                      │
│ 3. **Continue documentation efforts**                               │
│    - Current 14% docs ratio is excellent                            │
│    - Consider adding architecture decision records (ADRs)           │
│                                                                      │
│ ## Conclusion                                                        │
│                                                                      │
│ FastAPI is a **healthy, thriving project** with excellent           │
│ documentation and development practices. The main concern is        │
│ knowledge concentration risk, which is common in creator-led        │
│ open source projects.                                                │
│                                                                      │
╰──────────────────────────────────────────────────────────────────────╯

Analysis completed at 2024-11-24 10:45:32
```

---

## JSON Output

When using `--json output.json`, the following structure is generated:

```json
{
  "repository_path": "/home/user/projects/fastapi",
  "analysis_date": "2024-11-24T10:45:32.123456",
  "history": {
    "total_commits": 4532,
    "first_commit_date": "2018-12-08T15:23:45+00:00",
    "last_commit_date": "2024-11-24T08:30:12+00:00",
    "first_commit_sha": "abc123def456",
    "last_commit_sha": "789ghi012jkl",
    "first_commit_author": "Sebastián Ramírez",
    "last_commit_author": "dependabot[bot]",
    "total_authors": 412,
    "daily_avg_commits": 2.08,
    "weekly_avg_commits": 14.6,
    "monthly_avg_commits": 62.4,
    "longest_inactive_days": 12,
    "total_lines_added": 892456,
    "total_lines_deleted": 234891
  },
  "major_changes": [
    {
      "commit_sha": "a7b3c9d2",
      "author": "Sebastián Ramírez",
      "date": "2024-11-15T14:30:00+00:00",
      "message": "🔧 Upgrade Starlette requirement to latest version",
      "impact_score": 12456,
      "files_changed": 89,
      "lines_added": 8234,
      "lines_deleted": 4222
    }
  ],
  "risk_files": [
    {
      "path": "fastapi/applications.py",
      "risk_score": 89.4,
      "change_frequency": 234,
      "total_lines_changed": 45678,
      "author_count": 56,
      "last_changed": "2024-11-20T09:15:00+00:00",
      "recency_score": 0.9,
      "complexity_score": 0.85,
      "risk_factors": [
        "High change frequency",
        "Many contributors (56)",
        "High estimated complexity"
      ]
    }
  ],
  "contributors": [
    {
      "name": "Sebastián Ramírez",
      "email": "tiangolo@gmail.com",
      "commit_count": 2145,
      "lines_added": 456789,
      "lines_deleted": 123456,
      "files_touched": ["fastapi/applications.py", "fastapi/routing.py"],
      "first_commit_date": "2018-12-08T15:23:45+00:00",
      "last_commit_date": "2024-11-24T08:30:12+00:00",
      "primary_files": ["fastapi/applications.py", "docs/en/docs/index.md"],
      "expertise_areas": ["fastapi", "docs"]
    }
  ],
  "commit_patterns": [
    {
      "keyword": "fix",
      "count": 856,
      "percentage": 18.9,
      "example_messages": [
        "🐛 Fix OpenAPI schema generation for complex types",
        "Fix typo in documentation",
        "🐛 Fix dependency injection for nested routers"
      ]
    }
  ],
  "anomalies": [
    {
      "anomaly_type": "large_commit",
      "description": "Unusually large commit: 12,456 lines changed",
      "severity": "high",
      "commit_sha": "a7b3c9d2",
      "date": "2024-11-15T14:30:00+00:00",
      "details": {
        "lines_added": 8234,
        "lines_deleted": 4222,
        "files_changed": 89
      }
    }
  ],
  "llm_summary": "# FastAPI Repository Analysis\n\n## Overview\n\nFastAPI is a **highly active, well-maintained** open-source project..."
}
```

---

## Notes

- Output colors and formatting require a terminal that supports ANSI escape codes
- The LLM summary quality depends on the OpenAI API availability and model used
- Large repositories may take longer to analyze; use `--limit-commits` for faster results

