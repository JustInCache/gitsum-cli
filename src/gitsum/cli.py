"""Command-line interface for Git Summarizer."""

import json
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.text import Text
from rich import box

from gitsum import __version__
from gitsum.analyzer import GitAnalyzer
from gitsum.llm import LLMSummarizer
from gitsum.providers.base import SummaryStyle
from gitsum.contributors import get_bus_factor
from gitsum.utils import is_git_url, clone_repository, cleanup_temp_directory


# Initialize Typer app
app = typer.Typer(
    name="gitsum",
    help="🔍 Git Summarizer CLI - Analyze any Git repository and generate intelligent summaries.",
    add_completion=False,
    rich_markup_mode="rich",
)

console = Console()


def print_banner():
    """Print the application banner."""
    banner = """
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
"""
    console.print(banner, style="bold cyan")


def print_history_summary(analysis):
    """Print git history summary panel."""
    h = analysis.history
    
    # Create summary table
    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 1))
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="white")
    
    table.add_row("📊 Total Commits", f"{h.total_commits:,}")
    table.add_row("👥 Contributors", f"{h.total_authors}")
    table.add_row("📅 First Commit", h.first_commit_date.strftime("%Y-%m-%d") if h.first_commit_date else "N/A")
    table.add_row("📅 Last Commit", h.last_commit_date.strftime("%Y-%m-%d") if h.last_commit_date else "N/A")
    table.add_row("📈 Daily Avg", f"{h.daily_avg_commits:.2f} commits")
    table.add_row("📈 Weekly Avg", f"{h.weekly_avg_commits:.1f} commits")
    table.add_row("📈 Monthly Avg", f"{h.monthly_avg_commits:.1f} commits")
    table.add_row("⏸️  Longest Gap", f"{h.longest_inactive_days} days")
    table.add_row("➕ Lines Added", f"{h.total_lines_added:,}")
    table.add_row("➖ Lines Deleted", f"{h.total_lines_deleted:,}")
    
    console.print(Panel(
        table,
        title="[bold white]📜 Git History Summary[/bold white]",
        border_style="blue",
        padding=(1, 2),
    ))


def print_major_changes(analysis):
    """Print major changes table."""
    if not analysis.major_changes:
        return
    
    table = Table(
        title="🔥 Major Changes (Top Impact)",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
    )
    
    table.add_column("SHA", style="dim", width=10)
    table.add_column("Author", style="cyan", width=15)
    table.add_column("Message", style="white", width=40)
    table.add_column("Impact", justify="right", style="yellow")
    table.add_column("Files", justify="right", style="green")
    
    for change in analysis.major_changes[:7]:
        table.add_row(
            change.commit_sha[:8],
            change.author[:14],
            change.message[:38] + ("..." if len(change.message) > 38 else ""),
            f"{change.impact_score:,}",
            str(change.files_changed),
        )
    
    console.print(table)
    console.print()


def print_risk_files(analysis):
    """Print risky files table."""
    if not analysis.risk_files:
        return
    
    table = Table(
        title="⚠️ Riskiest Files",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold red",
    )
    
    table.add_column("File", style="white", width=45)
    table.add_column("Risk", justify="right", style="red")
    table.add_column("Changes", justify="right", style="yellow")
    table.add_column("Authors", justify="right", style="cyan")
    table.add_column("Factors", style="dim", width=25)
    
    for rf in analysis.risk_files[:10]:
        # Risk score color coding
        risk_style = "green" if rf.risk_score < 30 else "yellow" if rf.risk_score < 60 else "red"
        
        # Truncate path if needed
        path = rf.path
        if len(path) > 43:
            path = "..." + path[-40:]
        
        factors = ", ".join(rf.risk_factors[:2])
        if len(rf.risk_factors) > 2:
            factors += f" (+{len(rf.risk_factors) - 2})"
        
        table.add_row(
            path,
            Text(f"{rf.risk_score:.1f}", style=risk_style),
            str(rf.change_frequency),
            str(rf.author_count),
            factors[:23] + ("..." if len(factors) > 23 else ""),
        )
    
    console.print(table)
    console.print()


def print_contributors(analysis):
    """Print contributor hotspots."""
    if not analysis.contributors:
        return
    
    table = Table(
        title="👥 Developer Hotspots",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold green",
    )
    
    table.add_column("Contributor", style="cyan", width=20)
    table.add_column("Commits", justify="right", style="white")
    table.add_column("Lines +", justify="right", style="green")
    table.add_column("Lines -", justify="right", style="red")
    table.add_column("Expertise", style="dim", width=30)
    
    for c in analysis.contributors[:8]:
        expertise = ", ".join(c.expertise_areas[:2]) if c.expertise_areas else "-"
        if len(expertise) > 28:
            expertise = expertise[:25] + "..."
        
        table.add_row(
            c.name[:18] + ("..." if len(c.name) > 18 else ""),
            str(c.commit_count),
            f"+{c.lines_added:,}",
            f"-{c.lines_deleted:,}",
            expertise,
        )
    
    # Calculate and show bus factor
    bus_factor = get_bus_factor(analysis.contributors)
    
    console.print(table)
    
    bus_style = "red" if bus_factor <= 2 else "yellow" if bus_factor <= 4 else "green"
    console.print(f"\n  🚌 [bold]Bus Factor:[/bold] [{bus_style}]{bus_factor}[/{bus_style}]", style="dim")
    console.print()


def print_commit_patterns(analysis):
    """Print commit message patterns."""
    if not analysis.commit_patterns:
        return
    
    console.print(Panel.fit(
        "[bold]📝 Commit Message Patterns[/bold]",
        border_style="yellow",
    ))
    
    max_count = max(p.count for p in analysis.commit_patterns) if analysis.commit_patterns else 1
    
    for pattern in analysis.commit_patterns[:8]:
        bar_width = int((pattern.count / max_count) * 30)
        bar = "█" * bar_width + "░" * (30 - bar_width)
        
        keyword_style = {
            "fix": "red",
            "feat": "green",
            "refactor": "yellow",
            "docs": "blue",
            "test": "magenta",
            "chore": "dim",
            "security": "bold red",
        }.get(pattern.keyword, "white")
        
        console.print(
            f"  [{keyword_style}]{pattern.keyword:12}[/{keyword_style}] "
            f"[cyan]{bar}[/cyan] "
            f"[white]{pattern.count:4}[/white] "
            f"[dim]({pattern.percentage:.1f}%)[/dim]"
        )
    
    console.print()


def print_anomalies(analysis):
    """Print detected anomalies."""
    if not analysis.anomalies:
        return
    
    table = Table(
        title="🔍 Detected Anomalies",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold yellow",
    )
    
    table.add_column("Severity", width=10)
    table.add_column("Type", style="cyan", width=15)
    table.add_column("Description", style="white", width=50)
    
    severity_styles = {
        "low": ("🟡", "yellow"),
        "medium": ("🟠", "dark_orange"),
        "high": ("🔴", "red"),
    }
    
    for anomaly in analysis.anomalies[:5]:
        icon, style = severity_styles.get(anomaly.severity, ("🟠", "yellow"))
        table.add_row(
            Text(f"{icon} {anomaly.severity.upper()}", style=style),
            anomaly.anomaly_type,
            anomaly.description[:48] + ("..." if len(anomaly.description) > 48 else ""),
        )
    
    console.print(table)
    console.print()


def print_llm_summary(summary: str):
    """Print the LLM-generated summary."""
    console.print(Panel(
        Markdown(summary),
        title="[bold white]🤖 AI Summary[/bold white]",
        border_style="magenta",
        padding=(1, 2),
    ))


def save_json_output(analysis, output_path: str, summary: Optional[str] = None):
    """Save analysis results to JSON file."""
    result = analysis.model_dump(mode="json")
    if summary:
        result["llm_summary"] = summary
    
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2, default=str)
    
    console.print(f"\n[green]✓[/green] Results saved to: {output_path}")


@app.command()
def summarize(
    repo_path: str = typer.Argument(
        ".",
        help="Path to the Git repository or a public Git URL (GitHub, GitLab, etc.)",
    ),
    limit_commits: Optional[int] = typer.Option(
        None,
        "--limit-commits", "-n",
        help="Limit the number of commits to analyze",
    ),
    provider: str = typer.Option(
        "openai",
        "--provider", "-p",
        help="LLM provider for summarization (openai)",
    ),
    style: str = typer.Option(
        "comprehensive",
        "--style", "-s",
        help="Summary style: executive, technical, risk, comprehensive",
    ),
    json_output: Optional[str] = typer.Option(
        None,
        "--json", "-j",
        help="Save results to JSON file",
    ),
    no_llm: bool = typer.Option(
        False,
        "--no-llm",
        help="Skip LLM summarization",
    ),
    shallow: bool = typer.Option(
        False,
        "--shallow",
        help="Use shallow clone for remote URLs (faster, but limited history)",
    ),
    clone_depth: Optional[int] = typer.Option(
        None,
        "--clone-depth",
        help="Clone depth for remote URLs (implies shallow clone)",
    ),
    debug: bool = typer.Option(
        False,
        "--debug", "-d",
        help="Enable debug output",
    ),
):
    """
    🔍 Analyze a Git repository and generate a comprehensive summary.
    
    Supports both local paths and remote Git URLs.
    
    Examples:
    
        gitsum summarize .
        
        gitsum summarize ~/projects/my-repo --limit-commits 500
        
        gitsum summarize https://github.com/fastapi/fastapi
        
        gitsum summarize https://github.com/user/repo --shallow
        
        gitsum summarize . --provider openai --style executive
        
        gitsum summarize . --json output.json
    """
    print_banner()
    
    temp_dir = None
    
    try:
        # Check if input is a Git URL
        if is_git_url(repo_path):
            # Determine clone depth
            depth = clone_depth if clone_depth else (100 if shallow else None)
            
            # Clone the repository
            temp_dir, error = clone_repository(repo_path, depth=depth)
            
            if error:
                console.print(f"[red]Error:[/red] {error}")
                raise typer.Exit(1)
            
            path = Path(temp_dir)
            console.print(f"[bold]Analyzing remote repository:[/bold] {repo_path}\n")
        else:
            # Local path
            path = Path(repo_path).resolve()
            console.print(f"[bold]Analyzing repository:[/bold] {path}\n")
        
        # Initialize analyzer
        analyzer = GitAnalyzer(
            repo_path=str(path),
            limit_commits=limit_commits,
            debug=debug,
        )
        
        # Load repository
        if not analyzer.load():
            console.print("[red]Failed to load repository. Exiting.[/red]")
            raise typer.Exit(1)
        
        # Perform analysis
        console.print()
        analysis = analyzer.analyze()
        
        if not analysis:
            console.print("[red]Analysis failed. Exiting.[/red]")
            raise typer.Exit(1)
        
        # Update repository path in analysis to show original URL if applicable
        if is_git_url(repo_path):
            analysis.repository_path = repo_path
        
        console.print("\n" + "═" * 65 + "\n")
        
        # Print all sections
        print_history_summary(analysis)
        print_major_changes(analysis)
        print_risk_files(analysis)
        print_contributors(analysis)
        print_commit_patterns(analysis)
        print_anomalies(analysis)
        
        # LLM Summary
        llm_summary = None
        if not no_llm:
            try:
                style_enum = SummaryStyle(style.lower())
            except ValueError:
                console.print(f"[yellow]Unknown style '{style}', using 'comprehensive'[/yellow]")
                style_enum = SummaryStyle.COMPREHENSIVE
            
            summarizer = LLMSummarizer(
                provider_name=provider,
                style=style_enum,
            )
            
            llm_summary = summarizer.summarize(analysis)
            print_llm_summary(llm_summary)
        
        # Save JSON output if requested
        if json_output:
            save_json_output(analysis, json_output, llm_summary)
        
        # Final message
        console.print(
            f"\n[dim]Analysis completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]"
        )
    
    finally:
        # Clean up temporary directory if we cloned a repo
        if temp_dir:
            cleanup_temp_directory(temp_dir)


@app.command()
def version():
    """Show version information."""
    console.print(f"[bold cyan]gitsum[/bold cyan] version [bold]{__version__}[/bold]")


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(
        False,
        "--version", "-v",
        help="Show version and exit",
        is_eager=True,
    ),
):
    """
    🔍 Git Summarizer CLI - Analyze any Git repository.
    
    Run 'gitsum summarize <path>' to analyze a repository.
    """
    if version:
        console.print(f"[bold cyan]gitsum[/bold cyan] version [bold]{__version__}[/bold]")
        raise typer.Exit()
    
    if ctx.invoked_subcommand is None:
        console.print(ctx.get_help())


if __name__ == "__main__":
    app()

