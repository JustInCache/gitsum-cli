"""Contributor analysis for Git repositories."""

from collections import defaultdict
from pathlib import Path

from gitsum.models import CommitInfo, ContributorInfo
from gitsum.utils import normalize_author_name, normalize_email


class ContributorAnalyzer:
    """Analyzer for contributor patterns and hotspots."""

    def __init__(self, commits: list[CommitInfo], file_changes: dict):
        """
        Initialize the contributor analyzer.

        Args:
            commits: List of CommitInfo objects
            file_changes: Dictionary of file changes from GitAnalyzer
        """
        self.commits = commits
        self.file_changes = file_changes
        self.contributor_data: dict = defaultdict(lambda: {
            "name": "",
            "email": "",
            "commit_count": 0,
            "lines_added": 0,
            "lines_deleted": 0,
            "files": defaultdict(int),
            "directories": defaultdict(int),
            "first_commit": None,
            "last_commit": None,
        })

    def analyze(self, top_n: int = 10) -> list[ContributorInfo]:
        """
        Analyze contributors and return detailed information.

        Args:
            top_n: Number of top contributors to return

        Returns:
            List of ContributorInfo objects sorted by commit count
        """
        # Aggregate data by contributor
        self._aggregate_contributor_data()
        
        # Build contributor info objects
        contributors = []
        for author_key, data in self.contributor_data.items():
            # Get primary files (top 10 most touched)
            primary_files = sorted(
                data["files"].items(),
                key=lambda x: x[1],
                reverse=True
            )[:10]
            
            # Get expertise areas (directories)
            expertise_areas = sorted(
                data["directories"].items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
            
            contributors.append(ContributorInfo(
                name=data["name"],
                email=data["email"],
                commit_count=data["commit_count"],
                lines_added=data["lines_added"],
                lines_deleted=data["lines_deleted"],
                files_touched=list(data["files"].keys()),
                first_commit_date=data["first_commit"],
                last_commit_date=data["last_commit"],
                primary_files=[f[0] for f in primary_files],
                expertise_areas=[d[0] for d in expertise_areas],
            ))
        
        # Sort by commit count
        contributors.sort(key=lambda c: c.commit_count, reverse=True)
        return contributors[:top_n]

    def _aggregate_contributor_data(self) -> None:
        """Aggregate commit data by contributor."""
        for commit in self.commits:
            # Use normalized email as key for deduplication
            author_key = normalize_email(commit.author_email)
            
            data = self.contributor_data[author_key]
            
            # Store name and email (use latest)
            data["name"] = commit.author
            data["email"] = commit.author_email
            
            # Aggregate stats
            data["commit_count"] += 1
            data["lines_added"] += commit.lines_added
            data["lines_deleted"] += commit.lines_deleted
            
            # Track first and last commit dates
            if data["first_commit"] is None or commit.date < data["first_commit"]:
                data["first_commit"] = commit.date
            if data["last_commit"] is None or commit.date > data["last_commit"]:
                data["last_commit"] = commit.date
        
        # Track file ownership from file_changes
        for file_path, changes in self.file_changes.items():
            for author_name in changes["authors"]:
                # Find matching contributor by normalized name
                for author_key, data in self.contributor_data.items():
                    if normalize_author_name(data["name"]) == author_name:
                        data["files"][file_path] += changes["count"]
                        
                        # Track directory expertise
                        parts = Path(file_path).parts
                        if len(parts) > 1:
                            directory = str(Path(*parts[:-1]))
                            data["directories"][directory] += changes["count"]
                        break

    def get_file_ownership(self) -> dict[str, list[tuple[str, int]]]:
        """
        Get file ownership mapping.

        Returns:
            Dictionary mapping file paths to list of (author, contribution_count) tuples
        """
        ownership = defaultdict(list)
        
        for author_key, data in self.contributor_data.items():
            for file_path, count in data["files"].items():
                ownership[file_path].append((data["name"], count))
        
        # Sort each file's contributors by contribution count
        for file_path in ownership:
            ownership[file_path].sort(key=lambda x: x[1], reverse=True)
        
        return dict(ownership)

    def get_knowledge_concentration(self) -> list[dict]:
        """
        Identify areas of high knowledge concentration.

        Files owned primarily by a single contributor represent 
        knowledge concentration risk.

        Returns:
            List of files with high knowledge concentration
        """
        concentration = []
        ownership = self.get_file_ownership()
        
        for file_path, contributors in ownership.items():
            if len(contributors) < 2:
                continue
            
            total_contributions = sum(c[1] for c in contributors)
            top_contributor = contributors[0]
            top_percentage = (top_contributor[1] / total_contributions) * 100
            
            if top_percentage >= 70:
                concentration.append({
                    "file": file_path,
                    "primary_owner": top_contributor[0],
                    "ownership_percentage": round(top_percentage, 1),
                    "total_contributors": len(contributors),
                })
        
        # Sort by ownership percentage
        concentration.sort(key=lambda x: x["ownership_percentage"], reverse=True)
        return concentration[:20]

    def get_contributor_timeline(self) -> list[dict]:
        """
        Get contributor activity timeline.

        Returns:
            List of contributors with their active periods
        """
        timeline = []
        
        for author_key, data in self.contributor_data.items():
            if data["first_commit"] and data["last_commit"]:
                active_days = (data["last_commit"] - data["first_commit"]).days + 1
                timeline.append({
                    "name": data["name"],
                    "first_commit": data["first_commit"],
                    "last_commit": data["last_commit"],
                    "active_days": active_days,
                    "commit_count": data["commit_count"],
                    "commits_per_day": round(data["commit_count"] / max(active_days, 1), 2),
                })
        
        # Sort by commit count
        timeline.sort(key=lambda x: x["commit_count"], reverse=True)
        return timeline


def get_bus_factor(contributors: list[ContributorInfo], threshold: float = 0.5) -> int:
    """
    Calculate the bus factor of a project.

    The bus factor is the minimum number of developers who would need 
    to leave for the project to stall.

    Args:
        contributors: List of ContributorInfo objects
        threshold: Percentage of commits that core contributors should cover

    Returns:
        Bus factor number
    """
    if not contributors:
        return 0
    
    total_commits = sum(c.commit_count for c in contributors)
    if total_commits == 0:
        return 0
    
    cumulative = 0
    bus_factor = 0
    
    # Contributors should already be sorted by commit count
    for contributor in contributors:
        cumulative += contributor.commit_count
        bus_factor += 1
        
        if cumulative / total_commits >= threshold:
            break
    
    return bus_factor

