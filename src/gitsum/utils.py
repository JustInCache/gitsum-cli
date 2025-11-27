"""Utility functions for Git Summarizer."""

import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime
import numpy as np
from git import Repo, InvalidGitRepositoryError, NoSuchPathError, GitCommandError
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn


console = Console()


# Regex patterns for Git URLs
GIT_URL_PATTERNS = [
    r'^https?://github\.com/[\w\-\.]+/[\w\-\.]+(?:\.git)?/?$',
    r'^https?://gitlab\.com/[\w\-\.]+/[\w\-\.]+(?:\.git)?/?$',
    r'^https?://bitbucket\.org/[\w\-\.]+/[\w\-\.]+(?:\.git)?/?$',
    r'^git@github\.com:[\w\-\.]+/[\w\-\.]+(?:\.git)?$',
    r'^git@gitlab\.com:[\w\-\.]+/[\w\-\.]+(?:\.git)?$',
    r'^https?://[\w\-\.]+/[\w\-\.]+/[\w\-\.]+(?:\.git)?/?$',  # Generic git hosting
]


def is_git_url(path: str) -> bool:
    """
    Check if the given path is a Git URL.

    Args:
        path: Path or URL string

    Returns:
        True if it's a Git URL
    """
    for pattern in GIT_URL_PATTERNS:
        if re.match(pattern, path, re.IGNORECASE):
            return True
    return False


def extract_repo_name(url: str) -> str:
    """
    Extract repository name from a Git URL.

    Args:
        url: Git repository URL

    Returns:
        Repository name
    """
    # Remove trailing slash and .git
    url = url.rstrip('/').rstrip('.git')
    # Get last part of URL
    return url.split('/')[-1]


def clone_repository(url: str, depth: Optional[int] = None) -> Tuple[Optional[str], Optional[str]]:
    """
    Clone a Git repository from URL to a temporary directory.

    Args:
        url: Git repository URL
        depth: Optional shallow clone depth (None for full clone)

    Returns:
        Tuple of (temp_directory_path, error_message)
        If successful, error_message is None
        If failed, temp_directory_path is None
    """
    try:
        # Create temporary directory
        repo_name = extract_repo_name(url)
        temp_dir = tempfile.mkdtemp(prefix=f"gitsum_{repo_name}_")
        
        console.print(f"[cyan]Cloning repository:[/cyan] {url}")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task("[cyan]Cloning...", total=None)
            
            # Clone with optional depth
            clone_kwargs = {"url": url, "to_path": temp_dir}
            if depth:
                clone_kwargs["depth"] = depth
            
            Repo.clone_from(**clone_kwargs)
            progress.update(task, completed=True)
        
        console.print(f"[green]✓[/green] Cloned to temporary directory")
        return temp_dir, None
        
    except GitCommandError as e:
        error_msg = str(e)
        if "not found" in error_msg.lower() or "does not exist" in error_msg.lower():
            return None, f"Repository not found: {url}"
        elif "authentication" in error_msg.lower() or "permission" in error_msg.lower():
            return None, f"Authentication required or access denied: {url}"
        else:
            return None, f"Failed to clone repository: {error_msg}"
    except Exception as e:
        return None, f"Error cloning repository: {e}"


def cleanup_temp_directory(path: str) -> None:
    """
    Clean up a temporary directory.

    Args:
        path: Path to temporary directory
    """
    try:
        if path and os.path.exists(path) and path.startswith(tempfile.gettempdir()):
            shutil.rmtree(path)
            console.print(f"[dim]Cleaned up temporary files[/dim]")
    except Exception as e:
        console.print(f"[yellow]Warning:[/yellow] Could not clean up temp directory: {e}")


def load_repository(path: str) -> Optional[Repo]:
    """
    Safely load a Git repository.

    Args:
        path: Path to the repository

    Returns:
        Repo object if successful, None otherwise
    """
    try:
        repo_path = Path(path).resolve()
        if not repo_path.exists():
            console.print(f"[red]Error:[/red] Path does not exist: {repo_path}")
            return None

        repo = Repo(repo_path)
        if repo.bare:
            console.print(f"[yellow]Warning:[/yellow] Repository is bare: {repo_path}")

        return repo
    except InvalidGitRepositoryError:
        console.print(f"[red]Error:[/red] Not a valid Git repository: {path}")
        return None
    except NoSuchPathError:
        console.print(f"[red]Error:[/red] Path does not exist: {path}")
        return None
    except Exception as e:
        console.print(f"[red]Error:[/red] Failed to load repository: {e}")
        return None


def create_progress_context(description: str = "Analyzing..."):
    """
    Create a Rich progress context for long-running operations.

    Args:
        description: Description text for the progress bar

    Returns:
        Progress context manager
    """
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    )


def calculate_statistics(values: list) -> dict:
    """
    Calculate basic statistics for a list of numeric values.

    Args:
        values: List of numeric values

    Returns:
        Dictionary with statistics
    """
    if not values:
        return {
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "min": 0,
            "max": 0,
            "total": 0,
        }

    arr = np.array(values)
    return {
        "mean": float(np.mean(arr)),
        "median": float(np.median(arr)),
        "std": float(np.std(arr)),
        "min": int(np.min(arr)),
        "max": int(np.max(arr)),
        "total": int(np.sum(arr)),
    }


def format_date(dt: datetime) -> str:
    """Format datetime for display."""
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def format_relative_time(dt: datetime) -> str:
    """Format datetime as relative time (e.g., '2 days ago')."""
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    delta = now - dt

    if delta.days > 365:
        years = delta.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif delta.days > 30:
        months = delta.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif delta.days > 0:
        return f"{delta.days} day{'s' if delta.days > 1 else ''} ago"
    elif delta.seconds > 3600:
        hours = delta.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif delta.seconds > 60:
        minutes = delta.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "just now"


def clean_commit_message(message: str) -> str:
    """Clean up commit message for display."""
    # Get first line only
    first_line = message.split("\n")[0].strip()
    # Truncate if too long
    if len(first_line) > 80:
        return first_line[:77] + "..."
    return first_line


def truncate_path(path: str, max_length: int = 50) -> str:
    """Truncate long file paths for display."""
    if len(path) <= max_length:
        return path
    
    parts = path.split(os.sep)
    if len(parts) <= 2:
        return "..." + path[-(max_length - 3):]
    
    # Keep first and last parts
    return f"{parts[0]}/.../{parts[-1]}"


def get_file_extension(path: str) -> str:
    """Get file extension from path."""
    return Path(path).suffix.lower()


def is_binary_file(path: str) -> bool:
    """Check if a file is likely binary based on extension."""
    binary_extensions = {
        ".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf",
        ".zip", ".tar", ".gz", ".rar", ".7z",
        ".exe", ".dll", ".so", ".dylib",
        ".pyc", ".pyo", ".class",
        ".woff", ".woff2", ".ttf", ".eot",
        ".mp3", ".mp4", ".wav", ".avi", ".mov",
    }
    return get_file_extension(path) in binary_extensions


def calculate_days_between(start: datetime, end: datetime) -> int:
    """Calculate days between two dates."""
    if start.tzinfo and not end.tzinfo:
        end = end.replace(tzinfo=start.tzinfo)
    elif end.tzinfo and not start.tzinfo:
        start = start.replace(tzinfo=end.tzinfo)
    
    delta = end - start
    return max(0, delta.days)


def normalize_author_name(name: str) -> str:
    """Normalize author name for comparison."""
    return name.strip().lower()


def normalize_email(email: str) -> str:
    """Normalize email for comparison."""
    return email.strip().lower()


def group_commits_by_period(commits: list, period: str = "daily") -> dict:
    """
    Group commits by time period.

    Args:
        commits: List of commits with date attribute
        period: 'daily', 'weekly', or 'monthly'

    Returns:
        Dictionary mapping period key to list of commits
    """
    groups = {}
    
    for commit in commits:
        if hasattr(commit, "date"):
            dt = commit.date
        elif hasattr(commit, "committed_datetime"):
            dt = commit.committed_datetime
        else:
            continue
            
        if period == "daily":
            key = dt.strftime("%Y-%m-%d")
        elif period == "weekly":
            key = dt.strftime("%Y-W%W")
        elif period == "monthly":
            key = dt.strftime("%Y-%m")
        else:
            key = dt.strftime("%Y-%m-%d")
        
        if key not in groups:
            groups[key] = []
        groups[key].append(commit)
    
    return groups


def estimate_complexity_score(file_path: str, lines_changed: int, change_count: int) -> float:
    """
    Estimate a complexity score for a file based on heuristics.
    
    This is a placeholder for actual cyclomatic complexity analysis.
    
    Args:
        file_path: Path to the file
        lines_changed: Total lines changed
        change_count: Number of times changed
        
    Returns:
        Complexity score between 0 and 1
    """
    # Base score from file extension
    extension = get_file_extension(file_path)
    extension_weights = {
        ".py": 0.6,
        ".js": 0.6,
        ".ts": 0.65,
        ".tsx": 0.7,
        ".jsx": 0.7,
        ".java": 0.7,
        ".cpp": 0.75,
        ".c": 0.7,
        ".go": 0.6,
        ".rs": 0.7,
        ".rb": 0.55,
        ".php": 0.6,
    }
    base_score = extension_weights.get(extension, 0.5)
    
    # Adjust based on path depth (deeper = potentially more complex)
    depth = len(Path(file_path).parts)
    depth_factor = min(depth / 10, 0.3)
    
    # Adjust based on change frequency (more changes = potentially more complex)
    change_factor = min(change_count / 50, 0.3)
    
    # Adjust based on lines changed
    lines_factor = min(lines_changed / 5000, 0.2)
    
    return min(1.0, base_score + depth_factor + change_factor + lines_factor)


def format_number(n: int) -> str:
    """Format a number with commas for readability."""
    return f"{n:,}"


def safe_division(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safe division that returns default on division by zero."""
    if denominator == 0:
        return default
    return numerator / denominator

