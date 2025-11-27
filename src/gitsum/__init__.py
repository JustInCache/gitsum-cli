"""
Git Summarizer CLI - Analyze any Git repository and generate intelligent summaries.

A powerful command-line tool that provides:
- Git history analysis
- Major change detection
- Risk file identification
- Developer hotspot mapping
- Commit pattern analysis
- LLM-powered summaries
"""

__version__ = "0.1.0"
__author__ = "Git Summarizer Team"

from gitsum.analyzer import GitAnalyzer
from gitsum.risk import RiskAnalyzer
from gitsum.contributors import ContributorAnalyzer

__all__ = [
    "__version__",
    "GitAnalyzer",
    "RiskAnalyzer",
    "ContributorAnalyzer",
]

