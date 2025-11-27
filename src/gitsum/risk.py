"""Risk analysis for files in a Git repository."""

from datetime import datetime, timezone
from typing import Optional

from gitsum.models import RiskFile
from gitsum.utils import estimate_complexity_score, is_binary_file


class RiskAnalyzer:
    """Analyzer for identifying risky files in a repository."""

    # Weights for risk score calculation
    WEIGHTS = {
        "change_frequency": 0.30,
        "lines_changed": 0.20,
        "author_count": 0.15,
        "recency": 0.20,
        "complexity": 0.15,
    }

    def __init__(self, file_changes: dict):
        """
        Initialize the risk analyzer.

        Args:
            file_changes: Dictionary of file changes from GitAnalyzer
        """
        self.file_changes = file_changes

    def analyze(self, top_n: int = 10) -> list[RiskFile]:
        """
        Analyze files and return the riskiest ones.

        Args:
            top_n: Number of risky files to return

        Returns:
            List of RiskFile objects sorted by risk score
        """
        risk_files = []
        
        # Calculate max values for normalization
        max_changes = max((f["count"] for f in self.file_changes.values()), default=1)
        max_lines = max(
            (f["lines_added"] + f["lines_deleted"] for f in self.file_changes.values()),
            default=1
        )
        max_authors = max((len(f["authors"]) for f in self.file_changes.values()), default=1)
        
        now = datetime.now(timezone.utc)
        
        for file_path, data in self.file_changes.items():
            # Skip binary files
            if is_binary_file(file_path):
                continue
            
            # Calculate individual scores (normalized to 0-1)
            change_freq_score = data["count"] / max_changes
            
            total_lines = data["lines_added"] + data["lines_deleted"]
            lines_score = total_lines / max_lines
            
            author_score = len(data["authors"]) / max_authors
            
            # Recency score - more recent = higher risk
            recency_score = self._calculate_recency_score(data["last_changed"], now)
            
            # Complexity score (placeholder)
            complexity_score = estimate_complexity_score(
                file_path, total_lines, data["count"]
            )
            
            # Calculate weighted risk score
            risk_score = (
                self.WEIGHTS["change_frequency"] * change_freq_score +
                self.WEIGHTS["lines_changed"] * lines_score +
                self.WEIGHTS["author_count"] * author_score +
                self.WEIGHTS["recency"] * recency_score +
                self.WEIGHTS["complexity"] * complexity_score
            ) * 100
            
            # Determine risk factors
            risk_factors = self._identify_risk_factors(
                data, change_freq_score, lines_score, author_score,
                recency_score, complexity_score
            )
            
            risk_files.append(RiskFile(
                path=file_path,
                risk_score=risk_score,
                change_frequency=data["count"],
                total_lines_changed=total_lines,
                author_count=len(data["authors"]),
                last_changed=data["last_changed"],
                recency_score=recency_score,
                complexity_score=complexity_score,
                risk_factors=risk_factors,
            ))
        
        # Sort by risk score and return top N
        risk_files.sort(key=lambda f: f.risk_score, reverse=True)
        return risk_files[:top_n]

    def _calculate_recency_score(
        self, last_changed: Optional[datetime], now: datetime
    ) -> float:
        """
        Calculate recency score based on last change date.
        
        More recent changes = higher score (more risk from active development).

        Args:
            last_changed: DateTime of last change
            now: Current datetime

        Returns:
            Recency score between 0 and 1
        """
        if last_changed is None:
            return 0.0
        
        # Ensure timezone awareness
        if last_changed.tzinfo is None:
            last_changed = last_changed.replace(tzinfo=timezone.utc)
        
        days_ago = (now - last_changed).days
        
        # Score decay: files changed recently get higher scores
        # 0 days = 1.0, 30 days = 0.5, 90 days = 0.25, 365+ days = ~0.1
        if days_ago <= 0:
            return 1.0
        elif days_ago <= 7:
            return 0.9
        elif days_ago <= 30:
            return 0.7
        elif days_ago <= 90:
            return 0.4
        elif days_ago <= 180:
            return 0.2
        else:
            return 0.1

    def _identify_risk_factors(
        self,
        data: dict,
        change_freq: float,
        lines: float,
        authors: float,
        recency: float,
        complexity: float,
    ) -> list[str]:
        """
        Identify specific risk factors for a file.

        Args:
            data: File change data
            change_freq: Normalized change frequency score
            lines: Normalized lines changed score
            authors: Normalized author count score
            recency: Recency score
            complexity: Complexity score

        Returns:
            List of risk factor descriptions
        """
        factors = []
        
        if change_freq > 0.7:
            factors.append("High change frequency")
        
        if lines > 0.6:
            factors.append("Large total changes")
        
        if authors > 0.5 and len(data["authors"]) > 3:
            factors.append(f"Many contributors ({len(data['authors'])})")
        
        if recency > 0.8:
            factors.append("Recently modified")
        
        if complexity > 0.7:
            factors.append("High estimated complexity")
        
        if data["count"] > 50:
            factors.append("Frequently touched file")
        
        total_lines = data["lines_added"] + data["lines_deleted"]
        if total_lines > 1000:
            factors.append(f"Heavy churn ({total_lines:,} lines)")
        
        return factors


def calculate_file_risk_score(
    change_count: int,
    lines_changed: int,
    author_count: int,
    days_since_change: int,
    complexity: float = 0.5,
) -> float:
    """
    Calculate a risk score for a single file.
    
    Utility function for quick risk assessment.

    Args:
        change_count: Number of times the file was changed
        lines_changed: Total lines changed
        author_count: Number of unique authors
        days_since_change: Days since last change
        complexity: Complexity score (0-1)

    Returns:
        Risk score between 0 and 100
    """
    # Normalize inputs
    freq_score = min(change_count / 100, 1.0)
    lines_score = min(lines_changed / 5000, 1.0)
    author_score = min(author_count / 10, 1.0)
    
    # Recency (inverse - more recent = higher)
    if days_since_change <= 7:
        recency_score = 1.0
    elif days_since_change <= 30:
        recency_score = 0.7
    elif days_since_change <= 90:
        recency_score = 0.4
    else:
        recency_score = 0.2
    
    # Weighted calculation
    risk = (
        0.30 * freq_score +
        0.20 * lines_score +
        0.15 * author_score +
        0.20 * recency_score +
        0.15 * complexity
    ) * 100
    
    return round(risk, 2)

