"""Data models for Git history and analysis results."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CommitInfo(BaseModel):
    """Information about a single commit."""

    sha: str = Field(..., description="Commit SHA hash")
    author: str = Field(..., description="Author name")
    author_email: str = Field(..., description="Author email")
    date: datetime = Field(..., description="Commit datetime")
    message: str = Field(..., description="Commit message")
    lines_added: int = Field(default=0, description="Lines added in this commit")
    lines_deleted: int = Field(default=0, description="Lines deleted in this commit")
    files_changed: int = Field(default=0, description="Number of files changed")
    impact_score: int = Field(default=0, description="Impact score (lines added + deleted)")

    def model_post_init(self, __context: object) -> None:
        """Calculate impact score after initialization."""
        self.impact_score = self.lines_added + self.lines_deleted


class FileChange(BaseModel):
    """Information about changes to a single file."""

    path: str = Field(..., description="File path")
    lines_added: int = Field(default=0, description="Lines added")
    lines_deleted: int = Field(default=0, description="Lines deleted")
    change_type: str = Field(default="modified", description="Type of change: added, deleted, modified")


class HistorySummary(BaseModel):
    """Summary of repository git history."""

    total_commits: int = Field(..., description="Total number of commits")
    first_commit_date: Optional[datetime] = Field(None, description="Date of first commit")
    last_commit_date: Optional[datetime] = Field(None, description="Date of last commit")
    first_commit_sha: Optional[str] = Field(None, description="SHA of first commit")
    last_commit_sha: Optional[str] = Field(None, description="SHA of last commit")
    first_commit_author: Optional[str] = Field(None, description="Author of first commit")
    last_commit_author: Optional[str] = Field(None, description="Author of last commit")
    total_authors: int = Field(default=0, description="Total unique authors")
    daily_avg_commits: float = Field(default=0.0, description="Average commits per day")
    weekly_avg_commits: float = Field(default=0.0, description="Average commits per week")
    monthly_avg_commits: float = Field(default=0.0, description="Average commits per month")
    longest_inactive_days: int = Field(default=0, description="Longest inactive period in days")
    inactive_period_start: Optional[datetime] = Field(None, description="Start of longest inactive period")
    inactive_period_end: Optional[datetime] = Field(None, description="End of longest inactive period")
    total_lines_added: int = Field(default=0, description="Total lines added")
    total_lines_deleted: int = Field(default=0, description="Total lines deleted")


class MajorChange(BaseModel):
    """Information about a major change in the repository."""

    commit_sha: str = Field(..., description="Commit SHA")
    author: str = Field(..., description="Author name")
    date: datetime = Field(..., description="Commit date")
    message: str = Field(..., description="Commit message")
    impact_score: int = Field(..., description="Impact score")
    files_changed: int = Field(..., description="Number of files changed")
    lines_added: int = Field(default=0, description="Lines added")
    lines_deleted: int = Field(default=0, description="Lines deleted")


class RiskFile(BaseModel):
    """Information about a risky file."""

    path: str = Field(..., description="File path")
    risk_score: float = Field(..., description="Overall risk score (0-100)")
    change_frequency: int = Field(default=0, description="Number of times changed")
    total_lines_changed: int = Field(default=0, description="Total lines changed")
    author_count: int = Field(default=0, description="Number of unique authors")
    last_changed: Optional[datetime] = Field(None, description="Last modification date")
    recency_score: float = Field(default=0.0, description="Recency score (0-1)")
    complexity_score: float = Field(default=0.0, description="Complexity score placeholder")
    risk_factors: list[str] = Field(default_factory=list, description="List of risk factors")


class ContributorInfo(BaseModel):
    """Information about a contributor."""

    name: str = Field(..., description="Contributor name")
    email: str = Field(..., description="Contributor email")
    commit_count: int = Field(default=0, description="Number of commits")
    lines_added: int = Field(default=0, description="Total lines added")
    lines_deleted: int = Field(default=0, description="Total lines deleted")
    files_touched: list[str] = Field(default_factory=list, description="Files this contributor has touched")
    first_commit_date: Optional[datetime] = Field(None, description="First commit date")
    last_commit_date: Optional[datetime] = Field(None, description="Last commit date")
    primary_files: list[str] = Field(default_factory=list, description="Files with most contributions")
    expertise_areas: list[str] = Field(default_factory=list, description="Areas of expertise (directories)")


class CommitPattern(BaseModel):
    """Commit message pattern analysis."""

    keyword: str = Field(..., description="Pattern keyword")
    count: int = Field(..., description="Number of occurrences")
    percentage: float = Field(..., description="Percentage of total commits")
    example_messages: list[str] = Field(default_factory=list, description="Example commit messages")


class AnomalyInfo(BaseModel):
    """Information about detected anomalies."""

    anomaly_type: str = Field(..., description="Type of anomaly")
    description: str = Field(..., description="Description of the anomaly")
    severity: str = Field(default="medium", description="Severity: low, medium, high")
    commit_sha: Optional[str] = Field(None, description="Related commit SHA")
    date: Optional[datetime] = Field(None, description="Date of anomaly")
    details: dict = Field(default_factory=dict, description="Additional details")


class AnalysisResult(BaseModel):
    """Complete analysis result for a repository."""

    repository_path: str = Field(..., description="Path to the repository")
    analysis_date: datetime = Field(default_factory=datetime.now, description="Date of analysis")
    history: HistorySummary = Field(..., description="Git history summary")
    major_changes: list[MajorChange] = Field(default_factory=list, description="Major changes")
    risk_files: list[RiskFile] = Field(default_factory=list, description="Risky files")
    contributors: list[ContributorInfo] = Field(default_factory=list, description="Contributor info")
    commit_patterns: list[CommitPattern] = Field(default_factory=list, description="Commit patterns")
    anomalies: list[AnomalyInfo] = Field(default_factory=list, description="Detected anomalies")
    llm_summary: Optional[str] = Field(None, description="LLM-generated summary")

    def to_sections(self) -> dict:
        """Convert analysis result to sections for LLM summarization."""
        return {
            "git_history": {
                "total_commits": self.history.total_commits,
                "total_authors": self.history.total_authors,
                "first_commit": str(self.history.first_commit_date) if self.history.first_commit_date else None,
                "last_commit": str(self.history.last_commit_date) if self.history.last_commit_date else None,
                "daily_avg": round(self.history.daily_avg_commits, 2),
                "weekly_avg": round(self.history.weekly_avg_commits, 2),
                "longest_inactive_days": self.history.longest_inactive_days,
                "total_lines_added": self.history.total_lines_added,
                "total_lines_deleted": self.history.total_lines_deleted,
            },
            "major_changes": [
                {
                    "sha": mc.commit_sha[:8],
                    "author": mc.author,
                    "date": str(mc.date),
                    "message": mc.message[:100],
                    "impact_score": mc.impact_score,
                    "files_changed": mc.files_changed,
                }
                for mc in self.major_changes[:10]
            ],
            "risk_files": [
                {
                    "path": rf.path,
                    "risk_score": round(rf.risk_score, 1),
                    "change_frequency": rf.change_frequency,
                    "author_count": rf.author_count,
                    "risk_factors": rf.risk_factors,
                }
                for rf in self.risk_files[:10]
            ],
            "developer_hotspots": [
                {
                    "name": c.name,
                    "commits": c.commit_count,
                    "lines_added": c.lines_added,
                    "primary_files": c.primary_files[:5],
                    "expertise_areas": c.expertise_areas[:3],
                }
                for c in self.contributors[:10]
            ],
            "commit_patterns": [
                {
                    "keyword": cp.keyword,
                    "count": cp.count,
                    "percentage": round(cp.percentage, 1),
                }
                for cp in self.commit_patterns
            ],
            "anomalies": [
                {
                    "type": a.anomaly_type,
                    "description": a.description,
                    "severity": a.severity,
                }
                for a in self.anomalies
            ],
        }

