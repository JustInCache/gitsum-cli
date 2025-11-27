"""Core Git repository analyzer."""

from datetime import datetime, timezone
from collections import defaultdict
from typing import Optional
import re

from git import Repo, Commit
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn

from gitsum.models import (
    CommitInfo,
    HistorySummary,
    MajorChange,
    CommitPattern,
    AnalysisResult,
)
from gitsum.models.history_model import AnomalyInfo
from gitsum.utils import (
    load_repository,
    clean_commit_message,
    calculate_days_between,
    normalize_author_name,
    safe_division,
)
from gitsum.risk import RiskAnalyzer
from gitsum.contributors import ContributorAnalyzer


console = Console()


class GitAnalyzer:
    """Main analyzer for Git repositories."""

    # Common commit message patterns to detect
    COMMIT_PATTERNS = [
        ("fix", r"\b(fix|bug|hotfix|patch)\b"),
        ("feat", r"\b(feat|feature|add|new)\b"),
        ("refactor", r"\b(refactor|restructure|reorganize)\b"),
        ("docs", r"\b(docs|documentation|readme)\b"),
        ("test", r"\b(test|testing|spec)\b"),
        ("chore", r"\b(chore|build|ci|deps)\b"),
        ("style", r"\b(style|format|lint)\b"),
        ("perf", r"\b(perf|performance|optimize|speed)\b"),
        ("security", r"\b(security|vulnerability|cve)\b"),
        ("breaking", r"\b(breaking|break|major)\b"),
        ("wip", r"\b(wip|work in progress)\b"),
        ("merge", r"\b(merge|merged)\b"),
        ("revert", r"\b(revert|rollback)\b"),
    ]

    def __init__(self, repo_path: str, limit_commits: Optional[int] = None, debug: bool = False):
        """
        Initialize the Git analyzer.

        Args:
            repo_path: Path to the Git repository
            limit_commits: Maximum number of commits to analyze
            debug: Enable debug output
        """
        self.repo_path = repo_path
        self.limit_commits = limit_commits
        self.debug = debug
        self.repo: Optional[Repo] = None
        self.commits: list[Commit] = []
        self.commit_infos: list[CommitInfo] = []
        self.file_changes: dict = defaultdict(lambda: {
            "count": 0,
            "lines_added": 0,
            "lines_deleted": 0,
            "authors": set(),
            "last_changed": None,
        })

    def load(self) -> bool:
        """Load the repository and prepare for analysis."""
        self.repo = load_repository(self.repo_path)
        if not self.repo:
            return False

        try:
            # Get all commits
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                task = progress.add_task("[cyan]Loading commits...", total=None)
                
                commits_iter = self.repo.iter_commits()
                self.commits = list(commits_iter)
                
                if self.limit_commits and len(self.commits) > self.limit_commits:
                    self.commits = self.commits[:self.limit_commits]
                
                progress.update(task, completed=True)
                
            console.print(f"[green]✓[/green] Loaded {len(self.commits)} commits")
            return True
            
        except Exception as e:
            console.print(f"[red]Error loading commits:[/red] {e}")
            if self.debug:
                import traceback
                traceback.print_exc()
            return False

    def analyze(self) -> Optional[AnalysisResult]:
        """
        Perform complete repository analysis.

        Returns:
            AnalysisResult object containing all analysis data
        """
        if not self.repo or not self.commits:
            console.print("[red]Error:[/red] Repository not loaded. Call load() first.")
            return None

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            console=console,
        ) as progress:
            # Process commits
            task = progress.add_task("[cyan]Processing commits...", total=len(self.commits))
            self._process_commits(progress, task)
            
            # Analyze history
            progress.update(task, description="[cyan]Analyzing history...")
            history = self._analyze_history()
            
            # Find major changes
            progress.update(task, description="[cyan]Finding major changes...")
            major_changes = self._find_major_changes()
            
            # Analyze commit patterns
            progress.update(task, description="[cyan]Analyzing commit patterns...")
            patterns = self._analyze_commit_patterns()
            
            # Detect anomalies
            progress.update(task, description="[cyan]Detecting anomalies...")
            anomalies = self._detect_anomalies()
            
            # Analyze risk files
            progress.update(task, description="[cyan]Analyzing file risks...")
            risk_analyzer = RiskAnalyzer(self.file_changes)
            risk_files = risk_analyzer.analyze()
            
            # Analyze contributors
            progress.update(task, description="[cyan]Analyzing contributors...")
            contributor_analyzer = ContributorAnalyzer(self.commit_infos, self.file_changes)
            contributors = contributor_analyzer.analyze()

        return AnalysisResult(
            repository_path=self.repo_path,
            analysis_date=datetime.now(),
            history=history,
            major_changes=major_changes,
            risk_files=risk_files,
            contributors=contributors,
            commit_patterns=patterns,
            anomalies=anomalies,
        )

    def _process_commits(self, progress: Progress, task) -> None:
        """Process all commits and extract information."""
        for commit in self.commits:
            try:
                commit_info = self._extract_commit_info(commit)
                self.commit_infos.append(commit_info)
                
                # Track file changes
                self._track_file_changes(commit)
                
            except Exception as e:
                if self.debug:
                    console.print(f"[yellow]Warning:[/yellow] Error processing commit {commit.hexsha[:8]}: {e}")
            
            progress.update(task, advance=1)

    def _extract_commit_info(self, commit: Commit) -> CommitInfo:
        """Extract information from a single commit."""
        stats = commit.stats.total
        
        # Handle timezone-aware datetime
        committed_dt = commit.committed_datetime
        if committed_dt.tzinfo is None:
            committed_dt = committed_dt.replace(tzinfo=timezone.utc)
        
        return CommitInfo(
            sha=commit.hexsha,
            author=commit.author.name if commit.author else "Unknown",
            author_email=commit.author.email if commit.author else "unknown@unknown.com",
            date=committed_dt,
            message=commit.message.strip(),
            lines_added=stats.get("insertions", 0),
            lines_deleted=stats.get("deletions", 0),
            files_changed=stats.get("files", 0),
        )

    def _track_file_changes(self, commit: Commit) -> None:
        """Track file-level changes from a commit."""
        try:
            for file_path, stats in commit.stats.files.items():
                self.file_changes[file_path]["count"] += 1
                self.file_changes[file_path]["lines_added"] += stats.get("insertions", 0)
                self.file_changes[file_path]["lines_deleted"] += stats.get("deletions", 0)
                self.file_changes[file_path]["authors"].add(
                    normalize_author_name(commit.author.name if commit.author else "Unknown")
                )
                
                # Track last changed date
                commit_date = commit.committed_datetime
                current_last = self.file_changes[file_path]["last_changed"]
                if current_last is None or commit_date > current_last:
                    self.file_changes[file_path]["last_changed"] = commit_date
                    
        except Exception as e:
            if self.debug:
                console.print(f"[yellow]Warning:[/yellow] Error tracking file changes: {e}")

    def _analyze_history(self) -> HistorySummary:
        """Analyze the git history and return a summary."""
        if not self.commit_infos:
            return HistorySummary(total_commits=0)

        # Sort commits by date
        sorted_commits = sorted(self.commit_infos, key=lambda c: c.date)
        
        first_commit = sorted_commits[0]
        last_commit = sorted_commits[-1]
        
        # Calculate total stats
        total_added = sum(c.lines_added for c in self.commit_infos)
        total_deleted = sum(c.lines_deleted for c in self.commit_infos)
        
        # Get unique authors
        unique_authors = set(c.author for c in self.commit_infos)
        
        # Calculate commit tempo
        first_date = first_commit.date
        last_date = last_commit.date
        total_days = max(1, calculate_days_between(first_date, last_date))
        
        daily_avg = len(self.commit_infos) / total_days
        weekly_avg = daily_avg * 7
        monthly_avg = daily_avg * 30
        
        # Find longest inactive period
        longest_inactive = 0
        inactive_start = None
        inactive_end = None
        
        for i in range(1, len(sorted_commits)):
            gap_days = calculate_days_between(
                sorted_commits[i-1].date,
                sorted_commits[i].date
            )
            if gap_days > longest_inactive:
                longest_inactive = gap_days
                inactive_start = sorted_commits[i-1].date
                inactive_end = sorted_commits[i].date

        return HistorySummary(
            total_commits=len(self.commit_infos),
            first_commit_date=first_date,
            last_commit_date=last_date,
            first_commit_sha=first_commit.sha,
            last_commit_sha=last_commit.sha,
            first_commit_author=first_commit.author,
            last_commit_author=last_commit.author,
            total_authors=len(unique_authors),
            daily_avg_commits=daily_avg,
            weekly_avg_commits=weekly_avg,
            monthly_avg_commits=monthly_avg,
            longest_inactive_days=longest_inactive,
            inactive_period_start=inactive_start,
            inactive_period_end=inactive_end,
            total_lines_added=total_added,
            total_lines_deleted=total_deleted,
        )

    def _find_major_changes(self, top_n: int = 10) -> list[MajorChange]:
        """Find the most impactful commits."""
        # Sort by impact score
        sorted_commits = sorted(
            self.commit_infos,
            key=lambda c: c.impact_score,
            reverse=True
        )
        
        major_changes = []
        for commit in sorted_commits[:top_n]:
            major_changes.append(MajorChange(
                commit_sha=commit.sha,
                author=commit.author,
                date=commit.date,
                message=clean_commit_message(commit.message),
                impact_score=commit.impact_score,
                files_changed=commit.files_changed,
                lines_added=commit.lines_added,
                lines_deleted=commit.lines_deleted,
            ))
        
        return major_changes

    def _analyze_commit_patterns(self) -> list[CommitPattern]:
        """Analyze commit message patterns."""
        pattern_counts = defaultdict(lambda: {"count": 0, "examples": []})
        total_commits = len(self.commit_infos)
        
        for commit in self.commit_infos:
            message_lower = commit.message.lower()
            
            for pattern_name, pattern_regex in self.COMMIT_PATTERNS:
                if re.search(pattern_regex, message_lower, re.IGNORECASE):
                    pattern_counts[pattern_name]["count"] += 1
                    if len(pattern_counts[pattern_name]["examples"]) < 3:
                        pattern_counts[pattern_name]["examples"].append(
                            clean_commit_message(commit.message)
                        )
        
        patterns = []
        for keyword, data in sorted(pattern_counts.items(), key=lambda x: x[1]["count"], reverse=True):
            if data["count"] > 0:
                patterns.append(CommitPattern(
                    keyword=keyword,
                    count=data["count"],
                    percentage=safe_division(data["count"] * 100, total_commits),
                    example_messages=data["examples"],
                ))
        
        return patterns

    def _detect_anomalies(self) -> list[AnomalyInfo]:
        """Detect anomalies in the commit history."""
        anomalies = []
        
        if len(self.commit_infos) < 5:
            return anomalies
        
        # Calculate statistics for anomaly detection
        impact_scores = [c.impact_score for c in self.commit_infos]
        avg_impact = sum(impact_scores) / len(impact_scores)
        
        # Detect unusually large commits (3x average impact)
        threshold = avg_impact * 3
        for commit in self.commit_infos:
            if commit.impact_score > threshold and commit.impact_score > 500:
                anomalies.append(AnomalyInfo(
                    anomaly_type="large_commit",
                    description=f"Unusually large commit: {commit.impact_score} lines changed",
                    severity="medium" if commit.impact_score < 2000 else "high",
                    commit_sha=commit.sha,
                    date=commit.date,
                    details={
                        "lines_added": commit.lines_added,
                        "lines_deleted": commit.lines_deleted,
                        "files_changed": commit.files_changed,
                        "message": clean_commit_message(commit.message),
                    },
                ))
        
        # Detect commit spikes (group by day)
        daily_commits = defaultdict(list)
        for commit in self.commit_infos:
            day_key = commit.date.strftime("%Y-%m-%d")
            daily_commits[day_key].append(commit)
        
        if len(daily_commits) > 7:
            daily_counts = [len(commits) for commits in daily_commits.values()]
            avg_daily = sum(daily_counts) / len(daily_counts)
            
            for day, commits in daily_commits.items():
                if len(commits) > avg_daily * 5 and len(commits) > 10:
                    anomalies.append(AnomalyInfo(
                        anomaly_type="commit_spike",
                        description=f"Unusual spike: {len(commits)} commits on {day}",
                        severity="low",
                        date=commits[0].date,
                        details={
                            "commit_count": len(commits),
                            "average_daily": round(avg_daily, 1),
                        },
                    ))
        
        return anomalies[:10]  # Limit to top 10 anomalies

