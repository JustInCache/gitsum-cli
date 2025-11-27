"""LLM summarization orchestration module."""

from typing import Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from gitsum.models import AnalysisResult
from gitsum.providers import get_provider, BaseProvider, SummaryStyle


console = Console()


class LLMSummarizer:
    """Orchestrates LLM-based summarization of analysis results."""

    def __init__(
        self,
        provider_name: str = "openai",
        style: SummaryStyle = SummaryStyle.COMPREHENSIVE,
        **provider_kwargs,
    ):
        """
        Initialize the LLM summarizer.

        Args:
            provider_name: Name of the LLM provider
            style: Summary style to use
            **provider_kwargs: Additional arguments for the provider
        """
        self.provider_name = provider_name
        self.style = style
        self.provider_kwargs = provider_kwargs
        self._provider: Optional[BaseProvider] = None

    @property
    def provider(self) -> BaseProvider:
        """Lazy-load the LLM provider."""
        if self._provider is None:
            self._provider = get_provider(self.provider_name, **self.provider_kwargs)
        return self._provider

    def summarize(self, analysis: AnalysisResult) -> str:
        """
        Generate a summary for the analysis result.

        Args:
            analysis: AnalysisResult from GitAnalyzer

        Returns:
            Generated summary text
        """
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task("[cyan]Generating LLM summary...", total=None)
            
            # Convert analysis to sections
            sections = analysis.to_sections()
            
            # Generate summary
            summary = self.provider.generate_summary(sections, self.style)
            
            progress.update(task, completed=True)
        
        return summary

    def is_available(self) -> bool:
        """Check if the LLM provider is available."""
        return self.provider.is_available()


def summarize_analysis(
    analysis: AnalysisResult,
    provider: str = "openai",
    style: str = "comprehensive",
    **kwargs,
) -> str:
    """
    Convenience function to summarize an analysis result.

    Args:
        analysis: AnalysisResult from GitAnalyzer
        provider: LLM provider name
        style: Summary style ('executive', 'technical', 'risk', 'comprehensive')
        **kwargs: Additional provider arguments

    Returns:
        Generated summary text
    """
    # Convert style string to enum
    try:
        style_enum = SummaryStyle(style.lower())
    except ValueError:
        console.print(f"[yellow]Warning:[/yellow] Unknown style '{style}', using 'comprehensive'")
        style_enum = SummaryStyle.COMPREHENSIVE
    
    summarizer = LLMSummarizer(
        provider_name=provider,
        style=style_enum,
        **kwargs,
    )
    
    return summarizer.summarize(analysis)


def generate_quick_summary(sections: dict, style: str = "comprehensive") -> str:
    """
    Generate a quick summary from raw sections without AnalysisResult.

    Args:
        sections: Dictionary of analysis sections
        style: Summary style

    Returns:
        Generated summary
    """
    try:
        style_enum = SummaryStyle(style.lower())
    except ValueError:
        style_enum = SummaryStyle.COMPREHENSIVE
    
    provider = get_provider("openai")
    return provider.generate_summary(sections, style_enum)

