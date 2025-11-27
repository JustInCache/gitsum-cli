"""Tests for analyzer, risk, and contributors modules."""

import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from git import Repo

from gitsum.analyzer import GitAnalyzer
from gitsum.risk import RiskAnalyzer, calculate_file_risk_score
from gitsum.contributors import ContributorAnalyzer, get_bus_factor
from gitsum.models import CommitInfo, ContributorInfo
from gitsum.utils import (
    load_repository,
    calculate_statistics,
    format_relative_time,
    clean_commit_message,
    truncate_path,
    estimate_complexity_score,
    is_git_url,
    extract_repo_name,
)


@pytest.fixture
def sample_git_repo():
    """Create a sample git repository for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Repo.init(tmpdir)
        
        # Configure user
        repo.config_writer().set_value("user", "name", "Test User").release()
        repo.config_writer().set_value("user", "email", "test@example.com").release()
        
        # Create initial commit
        test_file = Path(tmpdir) / "main.py"
        test_file.write_text("def main():\n    pass\n")
        repo.index.add(["main.py"])
        repo.index.commit("Initial commit")
        
        # Add more files and commits
        utils_file = Path(tmpdir) / "utils.py"
        utils_file.write_text("def helper():\n    return True\n")
        repo.index.add(["utils.py"])
        repo.index.commit("feat: Add utils module")
        
        # Modify main.py multiple times
        for i in range(3):
            test_file.write_text(f"def main():\n    print({i})\n")
            repo.index.add(["main.py"])
            repo.index.commit(f"fix: Update main iteration {i}")
        
        yield tmpdir


class TestGitAnalyzer:
    """Tests for GitAnalyzer class."""

    def test_load_valid_repo(self, sample_git_repo):
        """Test loading a valid repository."""
        analyzer = GitAnalyzer(sample_git_repo)
        assert analyzer.load() is True
        assert len(analyzer.commits) > 0

    def test_load_invalid_path(self):
        """Test loading non-existent path."""
        analyzer = GitAnalyzer("/nonexistent/path")
        assert analyzer.load() is False

    def test_load_non_git_directory(self):
        """Test loading a non-git directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analyzer = GitAnalyzer(tmpdir)
            assert analyzer.load() is False

    def test_analyze_produces_result(self, sample_git_repo):
        """Test that analysis produces valid result."""
        analyzer = GitAnalyzer(sample_git_repo)
        analyzer.load()
        result = analyzer.analyze()
        
        assert result is not None
        assert result.history.total_commits >= 5
        assert result.history.total_authors >= 1

    def test_analyze_with_limit(self, sample_git_repo):
        """Test analysis with commit limit."""
        analyzer = GitAnalyzer(sample_git_repo, limit_commits=2)
        analyzer.load()
        
        assert len(analyzer.commits) == 2

    def test_major_changes_detected(self, sample_git_repo):
        """Test that major changes are detected."""
        analyzer = GitAnalyzer(sample_git_repo)
        analyzer.load()
        result = analyzer.analyze()
        
        assert len(result.major_changes) > 0

    def test_commit_patterns_detected(self, sample_git_repo):
        """Test that commit patterns are detected."""
        analyzer = GitAnalyzer(sample_git_repo)
        analyzer.load()
        result = analyzer.analyze()
        
        # Should detect 'fix' and 'feat' patterns
        pattern_keywords = [p.keyword for p in result.commit_patterns]
        assert "fix" in pattern_keywords or "feat" in pattern_keywords

    def test_file_changes_tracked(self, sample_git_repo):
        """Test that file changes are tracked."""
        analyzer = GitAnalyzer(sample_git_repo)
        analyzer.load()
        analyzer.analyze()
        
        assert len(analyzer.file_changes) > 0
        assert "main.py" in analyzer.file_changes


class TestRiskAnalyzer:
    """Tests for RiskAnalyzer class."""

    @pytest.fixture
    def sample_file_changes(self):
        """Sample file changes data."""
        return {
            "src/main.py": {
                "count": 50,
                "lines_added": 500,
                "lines_deleted": 300,
                "authors": {"alice", "bob", "charlie"},
                "last_changed": datetime.now(timezone.utc),
            },
            "config.json": {
                "count": 5,
                "lines_added": 20,
                "lines_deleted": 10,
                "authors": {"alice"},
                "last_changed": datetime(2023, 1, 1, tzinfo=timezone.utc),
            },
            "README.md": {
                "count": 10,
                "lines_added": 100,
                "lines_deleted": 50,
                "authors": {"bob"},
                "last_changed": datetime(2024, 6, 1, tzinfo=timezone.utc),
            },
        }

    def test_analyze_returns_risk_files(self, sample_file_changes):
        """Test that analysis returns risk files."""
        analyzer = RiskAnalyzer(sample_file_changes)
        risk_files = analyzer.analyze()
        
        assert len(risk_files) > 0
        # Main.py should be riskiest due to high change frequency
        assert risk_files[0].path == "src/main.py"

    def test_risk_score_range(self, sample_file_changes):
        """Test that risk scores are in valid range."""
        analyzer = RiskAnalyzer(sample_file_changes)
        risk_files = analyzer.analyze()
        
        for rf in risk_files:
            assert 0 <= rf.risk_score <= 100

    def test_risk_factors_identified(self, sample_file_changes):
        """Test that risk factors are identified."""
        analyzer = RiskAnalyzer(sample_file_changes)
        risk_files = analyzer.analyze()
        
        # High frequency file should have risk factors
        high_risk = next(rf for rf in risk_files if rf.path == "src/main.py")
        assert len(high_risk.risk_factors) > 0

    def test_calculate_file_risk_score(self):
        """Test standalone risk score calculation."""
        score = calculate_file_risk_score(
            change_count=50,
            lines_changed=1000,
            author_count=5,
            days_since_change=7,
            complexity=0.7,
        )
        
        assert 0 <= score <= 100
        # High values should produce high score
        assert score > 50


class TestContributorAnalyzer:
    """Tests for ContributorAnalyzer class."""

    @pytest.fixture
    def sample_commits(self):
        """Sample commit data."""
        now = datetime.now(timezone.utc)
        return [
            CommitInfo(
                sha="abc123",
                author="Alice",
                author_email="alice@example.com",
                date=now,
                message="feat: Add feature",
                lines_added=100,
                lines_deleted=10,
                files_changed=3,
            ),
            CommitInfo(
                sha="def456",
                author="Alice",
                author_email="alice@example.com",
                date=now,
                message="fix: Bug fix",
                lines_added=20,
                lines_deleted=5,
                files_changed=1,
            ),
            CommitInfo(
                sha="ghi789",
                author="Bob",
                author_email="bob@example.com",
                date=now,
                message="docs: Update docs",
                lines_added=50,
                lines_deleted=0,
                files_changed=2,
            ),
        ]

    @pytest.fixture
    def sample_file_changes(self):
        """Sample file changes data."""
        return {
            "main.py": {
                "count": 10,
                "lines_added": 200,
                "lines_deleted": 50,
                "authors": {"alice"},
                "last_changed": datetime.now(timezone.utc),
            },
        }

    def test_analyze_returns_contributors(self, sample_commits, sample_file_changes):
        """Test that analysis returns contributors."""
        analyzer = ContributorAnalyzer(sample_commits, sample_file_changes)
        contributors = analyzer.analyze()
        
        assert len(contributors) == 2  # Alice and Bob

    def test_contributor_commit_count(self, sample_commits, sample_file_changes):
        """Test that commit counts are correct."""
        analyzer = ContributorAnalyzer(sample_commits, sample_file_changes)
        contributors = analyzer.analyze()
        
        alice = next(c for c in contributors if c.name == "Alice")
        assert alice.commit_count == 2

    def test_contributors_sorted_by_commits(self, sample_commits, sample_file_changes):
        """Test that contributors are sorted by commit count."""
        analyzer = ContributorAnalyzer(sample_commits, sample_file_changes)
        contributors = analyzer.analyze()
        
        # Alice has more commits, should be first
        assert contributors[0].name == "Alice"

    def test_get_bus_factor(self):
        """Test bus factor calculation."""
        contributors = [
            ContributorInfo(
                name="Alice",
                email="alice@example.com",
                commit_count=50,
            ),
            ContributorInfo(
                name="Bob",
                email="bob@example.com",
                commit_count=30,
            ),
            ContributorInfo(
                name="Charlie",
                email="charlie@example.com",
                commit_count=20,
            ),
        ]
        
        bus_factor = get_bus_factor(contributors, threshold=0.5)
        assert bus_factor == 1  # Alice alone has 50% of commits

    def test_get_bus_factor_empty(self):
        """Test bus factor with no contributors."""
        assert get_bus_factor([]) == 0


class TestUtils:
    """Tests for utility functions."""

    def test_load_repository_valid(self, sample_git_repo):
        """Test loading valid repository."""
        repo = load_repository(sample_git_repo)
        assert repo is not None

    def test_load_repository_invalid(self):
        """Test loading invalid path."""
        repo = load_repository("/nonexistent/path")
        assert repo is None

    def test_calculate_statistics_empty(self):
        """Test statistics with empty list."""
        stats = calculate_statistics([])
        assert stats["mean"] == 0.0
        assert stats["total"] == 0

    def test_calculate_statistics_values(self):
        """Test statistics calculation."""
        stats = calculate_statistics([1, 2, 3, 4, 5])
        assert stats["mean"] == 3.0
        assert stats["total"] == 15
        assert stats["min"] == 1
        assert stats["max"] == 5

    def test_clean_commit_message(self):
        """Test commit message cleaning."""
        # Long message should be truncated
        long_msg = "A" * 100
        cleaned = clean_commit_message(long_msg)
        assert len(cleaned) <= 80
        
        # Multiline should return first line
        multiline = "First line\nSecond line"
        cleaned = clean_commit_message(multiline)
        assert cleaned == "First line"

    def test_truncate_path(self):
        """Test path truncation."""
        short_path = "src/main.py"
        assert truncate_path(short_path) == short_path
        
        long_path = "very/long/path/to/some/deeply/nested/file.py"
        truncated = truncate_path(long_path, max_length=30)
        assert len(truncated) <= 30

    def test_estimate_complexity_score(self):
        """Test complexity score estimation."""
        score = estimate_complexity_score("main.py", 1000, 50)
        assert 0 <= score <= 1
        
        # Python file should have base complexity
        py_score = estimate_complexity_score("test.py", 100, 5)
        txt_score = estimate_complexity_score("test.txt", 100, 5)
        assert py_score >= txt_score


class TestGitUrlUtils:
    """Tests for Git URL utility functions."""

    def test_is_git_url_github(self):
        """Test GitHub URL detection."""
        assert is_git_url("https://github.com/user/repo") is True
        assert is_git_url("https://github.com/user/repo.git") is True
        assert is_git_url("https://github.com/user-name/repo-name") is True
        assert is_git_url("https://github.com/org/repo/") is True

    def test_is_git_url_gitlab(self):
        """Test GitLab URL detection."""
        assert is_git_url("https://gitlab.com/user/repo") is True
        assert is_git_url("https://gitlab.com/user/repo.git") is True

    def test_is_git_url_bitbucket(self):
        """Test BitBucket URL detection."""
        assert is_git_url("https://bitbucket.org/user/repo") is True
        assert is_git_url("https://bitbucket.org/user/repo.git") is True

    def test_is_git_url_ssh(self):
        """Test SSH URL detection."""
        assert is_git_url("git@github.com:user/repo.git") is True
        assert is_git_url("git@gitlab.com:user/repo.git") is True

    def test_is_git_url_local_paths(self):
        """Test that local paths are not detected as URLs."""
        assert is_git_url(".") is False
        assert is_git_url("./repo") is False
        assert is_git_url("/home/user/repo") is False
        assert is_git_url("~/projects/repo") is False
        assert is_git_url("relative/path/repo") is False

    def test_extract_repo_name_github(self):
        """Test repository name extraction from GitHub URLs."""
        assert extract_repo_name("https://github.com/user/myrepo") == "myrepo"
        assert extract_repo_name("https://github.com/user/myrepo.git") == "myrepo"
        assert extract_repo_name("https://github.com/user/myrepo/") == "myrepo"

    def test_extract_repo_name_with_dots(self):
        """Test repo name extraction with dots in name."""
        assert extract_repo_name("https://github.com/user/my.repo") == "my.repo"
        assert extract_repo_name("https://github.com/user/repo.js.git") == "repo.js"

    def test_extract_repo_name_ssh(self):
        """Test repo name extraction from SSH URLs."""
        assert extract_repo_name("git@github.com:user/myrepo.git") == "myrepo"


class TestIntegration:
    """Integration tests for the full analysis pipeline."""

    def test_full_analysis_pipeline(self, sample_git_repo):
        """Test complete analysis pipeline."""
        analyzer = GitAnalyzer(sample_git_repo)
        assert analyzer.load() is True
        
        result = analyzer.analyze()
        assert result is not None
        
        # Verify all sections are populated
        assert result.history is not None
        assert result.history.total_commits > 0
        assert len(result.major_changes) > 0
        assert len(result.risk_files) >= 0
        assert len(result.contributors) > 0
        assert len(result.commit_patterns) > 0

    def test_to_sections_conversion(self, sample_git_repo):
        """Test conversion to LLM sections."""
        analyzer = GitAnalyzer(sample_git_repo)
        analyzer.load()
        result = analyzer.analyze()
        
        sections = result.to_sections()
        
        assert "git_history" in sections
        assert "major_changes" in sections
        assert "risk_files" in sections
        assert "developer_hotspots" in sections
        assert "commit_patterns" in sections

