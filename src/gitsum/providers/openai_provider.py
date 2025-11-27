"""OpenAI provider for LLM summarization."""

import os
from typing import Optional

from rich.console import Console

from gitsum.providers.base import BaseProvider, SummaryStyle


console = Console()


class OpenAIProvider(BaseProvider):
    """OpenAI-based LLM provider for generating summaries."""

    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        **kwargs,
    ):
        """
        Initialize the OpenAI provider.

        Args:
            model: Model name (default: gpt-4o-mini)
            api_key: OpenAI API key (default: from OPENAI_API_KEY env var)
            **kwargs: Additional arguments
        """
        super().__init__(model=model or self.DEFAULT_MODEL, **kwargs)
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self._client = None

    @property
    def client(self):
        """Lazy-load the OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "OpenAI package not installed. Install with: pip install openai"
                )
        return self._client

    def is_available(self) -> bool:
        """Check if OpenAI is available (API key configured)."""
        return bool(self.api_key)

    def generate_summary(
        self,
        sections: dict,
        style: SummaryStyle = SummaryStyle.COMPREHENSIVE,
    ) -> str:
        """
        Generate a summary using OpenAI's API.

        Args:
            sections: Dictionary containing analysis sections
            style: Style of summary to generate

        Returns:
            Generated summary text
        """
        if not self.is_available():
            return self._generate_fallback_summary(sections, style)

        try:
            system_prompt = self.get_system_prompt(style)
            user_prompt = self.build_user_prompt(sections, style)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                max_tokens=2000,
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            console.print(f"[yellow]Warning:[/yellow] LLM summarization failed: {e}")
            return self._generate_fallback_summary(sections, style)

    def _generate_fallback_summary(self, sections: dict, style: SummaryStyle) -> str:
        """
        Generate a basic summary without LLM when API is unavailable.

        Args:
            sections: Analysis sections
            style: Summary style

        Returns:
            Basic summary text
        """
        lines = ["# Repository Analysis Summary", ""]
        lines.append("*Note: LLM summarization unavailable. Showing raw analysis.*")
        lines.append("")

        # Overview
        if "git_history" in sections:
            h = sections["git_history"]
            lines.append("## Overview")
            lines.append(f"This repository contains **{h.get('total_commits', 0):,}** commits "
                        f"from **{h.get('total_authors', 0)}** contributors.")
            lines.append(f"- Active period: {h.get('first_commit', 'N/A')} to {h.get('last_commit', 'N/A')}")
            lines.append(f"- Average: {h.get('weekly_avg', 0):.1f} commits/week")
            lines.append(f"- Total code churn: +{h.get('total_lines_added', 0):,} / -{h.get('total_lines_deleted', 0):,} lines")
            lines.append("")

        # Riskiest Files
        if "risk_files" in sections and sections["risk_files"]:
            lines.append("## ⚠️ Riskiest Files")
            lines.append("")
            lines.append("| File | Risk Score | Changes | Authors |")
            lines.append("|------|------------|---------|---------|")
            for rf in sections["risk_files"][:5]:
                lines.append(f"| `{rf.get('path', '')}` | {rf.get('risk_score', 0):.1f} | "
                           f"{rf.get('change_frequency', 0)} | {rf.get('author_count', 0)} |")
            lines.append("")

        # Top Contributors
        if "developer_hotspots" in sections and sections["developer_hotspots"]:
            lines.append("## 👥 Top Contributors")
            lines.append("")
            for dh in sections["developer_hotspots"][:5]:
                lines.append(f"- **{dh.get('name', '')}**: {dh.get('commits', 0)} commits, "
                           f"+{dh.get('lines_added', 0):,} lines")
            lines.append("")

        # Commit Patterns
        if "commit_patterns" in sections and sections["commit_patterns"]:
            lines.append("## 📝 Commit Patterns")
            lines.append("")
            for cp in sections["commit_patterns"][:5]:
                bar_length = int(cp.get('percentage', 0) / 5)
                bar = "█" * bar_length + "░" * (20 - bar_length)
                lines.append(f"- `{cp.get('keyword', ''):10}` {bar} {cp.get('percentage', 0):.1f}%")
            lines.append("")

        # Anomalies
        if "anomalies" in sections and sections["anomalies"]:
            lines.append("## 🔍 Detected Anomalies")
            lines.append("")
            for a in sections["anomalies"]:
                severity_icon = {"low": "🟡", "medium": "🟠", "high": "🔴"}.get(
                    a.get("severity", "medium"), "🟠"
                )
                lines.append(f"- {severity_icon} **{a.get('type', '')}**: {a.get('description', '')}")
            lines.append("")

        # Recommendations
        lines.append("## 💡 Recommendations")
        lines.append("")
        
        recommendations = []
        
        if "risk_files" in sections and sections["risk_files"]:
            top_risk = sections["risk_files"][0]
            if top_risk.get("risk_score", 0) > 50:
                recommendations.append(f"- Review `{top_risk.get('path', '')}` - highest risk score")
        
        if "git_history" in sections:
            h = sections["git_history"]
            if h.get("longest_inactive_days", 0) > 90:
                recommendations.append(f"- Address {h.get('longest_inactive_days', 0)}-day inactive period")
        
        if "developer_hotspots" in sections and len(sections["developer_hotspots"]) < 3:
            recommendations.append("- Consider expanding contributor base (bus factor risk)")
        
        if not recommendations:
            recommendations.append("- No critical recommendations at this time")
        
        lines.extend(recommendations)
        
        return "\n".join(lines)

