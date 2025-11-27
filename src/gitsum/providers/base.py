"""Base provider interface for LLM summarization."""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional


class SummaryStyle(str, Enum):
    """Styles for summary generation."""

    EXECUTIVE = "executive"
    TECHNICAL = "technical"
    RISK = "risk"
    COMPREHENSIVE = "comprehensive"


class BaseProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, model: Optional[str] = None, **kwargs):
        """
        Initialize the provider.

        Args:
            model: Model name to use
            **kwargs: Additional provider-specific arguments
        """
        self.model = model
        self.config = kwargs

    @abstractmethod
    def generate_summary(
        self,
        sections: dict,
        style: SummaryStyle = SummaryStyle.COMPREHENSIVE,
    ) -> str:
        """
        Generate a summary from analysis sections.

        Args:
            sections: Dictionary containing analysis sections
            style: Style of summary to generate

        Returns:
            Generated summary text
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the provider is available (e.g., API key configured).

        Returns:
            True if provider is available
        """
        pass

    def get_system_prompt(self, style: SummaryStyle) -> str:
        """
        Get the system prompt for a given style.

        Args:
            style: Summary style

        Returns:
            System prompt text
        """
        prompts = {
            SummaryStyle.EXECUTIVE: """You are an expert technical analyst providing executive summaries.
Your audience is non-technical leadership who need to understand:
- Overall project health
- Key risks and concerns
- Team dynamics
- Actionable recommendations

Be concise, use bullet points, and focus on business impact.
Avoid technical jargon where possible.""",

            SummaryStyle.TECHNICAL: """You are a senior software engineer providing technical analysis.
Your audience is developers and technical leads who need to understand:
- Code quality indicators
- Technical debt areas
- Architecture patterns
- Specific files/areas needing attention

Be detailed, reference specific files, and provide actionable technical recommendations.""",

            SummaryStyle.RISK: """You are a risk analyst specializing in software projects.
Focus exclusively on:
- Security risks
- Code quality risks
- Knowledge concentration (bus factor)
- Technical debt
- Maintenance concerns

Prioritize risks by severity and provide mitigation recommendations.""",

            SummaryStyle.COMPREHENSIVE: """You are a comprehensive technical analyst.
Provide a complete analysis covering:
- Project overview and health
- Development patterns
- Risk assessment
- Team contributions
- Recommendations for improvement

Balance technical detail with accessibility.
Use clear section headers and bullet points.""",
        }
        return prompts.get(style, prompts[SummaryStyle.COMPREHENSIVE])

    def format_sections_as_text(self, sections: dict) -> str:
        """
        Format analysis sections as readable text for the LLM.

        Args:
            sections: Dictionary of analysis sections

        Returns:
            Formatted text
        """
        lines = []
        
        # Git History
        if "git_history" in sections:
            h = sections["git_history"]
            lines.append("## Git History")
            lines.append(f"- Total Commits: {h.get('total_commits', 0)}")
            lines.append(f"- Total Authors: {h.get('total_authors', 0)}")
            lines.append(f"- First Commit: {h.get('first_commit', 'N/A')}")
            lines.append(f"- Last Commit: {h.get('last_commit', 'N/A')}")
            lines.append(f"- Daily Average Commits: {h.get('daily_avg', 0)}")
            lines.append(f"- Weekly Average Commits: {h.get('weekly_avg', 0)}")
            lines.append(f"- Longest Inactive Period: {h.get('longest_inactive_days', 0)} days")
            lines.append(f"- Total Lines Added: {h.get('total_lines_added', 0)}")
            lines.append(f"- Total Lines Deleted: {h.get('total_lines_deleted', 0)}")
            lines.append("")
        
        # Major Changes
        if "major_changes" in sections and sections["major_changes"]:
            lines.append("## Major Changes (Top Impact)")
            for mc in sections["major_changes"]:
                lines.append(f"- [{mc.get('sha', '')}] {mc.get('message', '')} "
                           f"(Impact: {mc.get('impact_score', 0)}, "
                           f"Files: {mc.get('files_changed', 0)}, "
                           f"Author: {mc.get('author', '')})")
            lines.append("")
        
        # Risk Files
        if "risk_files" in sections and sections["risk_files"]:
            lines.append("## Riskiest Files")
            for rf in sections["risk_files"]:
                factors = ", ".join(rf.get("risk_factors", []))
                lines.append(f"- {rf.get('path', '')} "
                           f"(Risk: {rf.get('risk_score', 0)}, "
                           f"Changes: {rf.get('change_frequency', 0)}, "
                           f"Authors: {rf.get('author_count', 0)})")
                if factors:
                    lines.append(f"  Factors: {factors}")
            lines.append("")
        
        # Developer Hotspots
        if "developer_hotspots" in sections and sections["developer_hotspots"]:
            lines.append("## Developer Hotspots")
            for dh in sections["developer_hotspots"]:
                areas = ", ".join(dh.get("expertise_areas", []))
                lines.append(f"- {dh.get('name', '')} "
                           f"(Commits: {dh.get('commits', 0)}, "
                           f"Lines Added: {dh.get('lines_added', 0)})")
                if areas:
                    lines.append(f"  Expertise: {areas}")
            lines.append("")
        
        # Commit Patterns
        if "commit_patterns" in sections and sections["commit_patterns"]:
            lines.append("## Commit Message Patterns")
            for cp in sections["commit_patterns"]:
                lines.append(f"- {cp.get('keyword', '')}: "
                           f"{cp.get('count', 0)} commits "
                           f"({cp.get('percentage', 0)}%)")
            lines.append("")
        
        # Anomalies
        if "anomalies" in sections and sections["anomalies"]:
            lines.append("## Detected Anomalies")
            for a in sections["anomalies"]:
                lines.append(f"- [{a.get('severity', 'medium').upper()}] "
                           f"{a.get('type', '')}: {a.get('description', '')}")
            lines.append("")
        
        return "\n".join(lines)

    def build_user_prompt(self, sections: dict, style: SummaryStyle) -> str:
        """
        Build the user prompt with analysis data.

        Args:
            sections: Analysis sections
            style: Summary style

        Returns:
            User prompt text
        """
        formatted_data = self.format_sections_as_text(sections)
        
        style_instructions = {
            SummaryStyle.EXECUTIVE: "Provide an executive summary suitable for leadership.",
            SummaryStyle.TECHNICAL: "Provide a detailed technical analysis.",
            SummaryStyle.RISK: "Focus on risk analysis and mitigation strategies.",
            SummaryStyle.COMPREHENSIVE: "Provide a comprehensive analysis covering all aspects.",
        }
        
        instruction = style_instructions.get(style, style_instructions[SummaryStyle.COMPREHENSIVE])
        
        return f"""Analyze the following Git repository data and {instruction}

{formatted_data}

Please provide:
1. A brief summary (2-3 sentences)
2. Key findings (bullet points)
3. Risk assessment
4. Recommendations

Format your response with clear headers using markdown."""

