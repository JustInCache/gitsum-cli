"""Tests for CLI module."""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
from typer.testing import CliRunner
from git import Repo

from gitsum.cli import app


runner = CliRunner()


@pytest.fixture
def temp_git_repo():
    """Create a temporary Git repository for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Repo.init(tmpdir)
        
        # Create some files and commits
        test_file = Path(tmpdir) / "test.py"
        test_file.write_text("print('hello')\n")
        
        repo.index.add(["test.py"])
        repo.index.commit("Initial commit")
        
        # Add more commits
        test_file.write_text("print('hello world')\n")
        repo.index.add(["test.py"])
        repo.index.commit("feat: Update message")
        
        readme = Path(tmpdir) / "README.md"
        readme.write_text("# Test Project\n")
        repo.index.add(["README.md"])
        repo.index.commit("docs: Add README")
        
        yield tmpdir


class TestCLI:
    """Tests for CLI commands."""

    def test_version_option(self):
        """Test --version flag shows version."""
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "gitsum" in result.stdout
        assert "version" in result.stdout

    def test_version_command(self):
        """Test version subcommand."""
        result = runner.invoke(app, ["version"])
        assert result.exit_code == 0
        assert "gitsum" in result.stdout

    def test_help(self):
        """Test help output."""
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "summarize" in result.stdout
        assert "Git Summarizer" in result.stdout

    def test_summarize_help(self):
        """Test summarize command help."""
        result = runner.invoke(app, ["summarize", "--help"])
        assert result.exit_code == 0
        assert "--limit-commits" in result.stdout
        assert "--provider" in result.stdout
        assert "--json" in result.stdout

    def test_summarize_invalid_path(self):
        """Test summarize with invalid path."""
        result = runner.invoke(app, ["summarize", "/nonexistent/path"])
        assert result.exit_code == 1

    def test_summarize_not_git_repo(self):
        """Test summarize on non-git directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = runner.invoke(app, ["summarize", tmpdir])
            assert result.exit_code == 1
            assert "not a valid Git repository" in result.stdout.lower() or "error" in result.stdout.lower()

    def test_summarize_real_repo(self, temp_git_repo):
        """Test summarize on a real git repository."""
        result = runner.invoke(app, ["summarize", temp_git_repo, "--no-llm"])
        assert result.exit_code == 0
        assert "Git History Summary" in result.stdout
        assert "commits" in result.stdout.lower()

    def test_summarize_with_limit(self, temp_git_repo):
        """Test summarize with commit limit."""
        result = runner.invoke(app, [
            "summarize", temp_git_repo,
            "--limit-commits", "2",
            "--no-llm"
        ])
        assert result.exit_code == 0
        assert "Git History Summary" in result.stdout

    def test_summarize_with_json_output(self, temp_git_repo):
        """Test summarize with JSON output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = Path(tmpdir) / "output.json"
            result = runner.invoke(app, [
                "summarize", temp_git_repo,
                "--json", str(json_path),
                "--no-llm"
            ])
            assert result.exit_code == 0
            assert json_path.exists()
            
            # Verify JSON content
            import json
            with open(json_path) as f:
                data = json.load(f)
            assert "repository_path" in data
            assert "history" in data

    def test_summarize_debug_mode(self, temp_git_repo):
        """Test summarize with debug flag."""
        result = runner.invoke(app, [
            "summarize", temp_git_repo,
            "--debug",
            "--no-llm"
        ])
        assert result.exit_code == 0

    def test_summarize_style_option(self, temp_git_repo):
        """Test different summary styles."""
        for style in ["executive", "technical", "risk", "comprehensive"]:
            result = runner.invoke(app, [
                "summarize", temp_git_repo,
                "--style", style,
                "--no-llm"
            ])
            assert result.exit_code == 0


class TestCLIEdgeCases:
    """Edge case tests for CLI."""

    def test_empty_repo(self):
        """Test with an empty repository (no commits)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Repo.init(tmpdir)
            result = runner.invoke(app, ["summarize", tmpdir, "--no-llm"])
            # Should handle gracefully
            assert result.exit_code in [0, 1]

    def test_current_directory_default(self, temp_git_repo):
        """Test that current directory is used when no path given."""
        original_cwd = os.getcwd()
        try:
            os.chdir(temp_git_repo)
            result = runner.invoke(app, ["summarize", "--no-llm"])
            assert result.exit_code == 0
        finally:
            os.chdir(original_cwd)


class TestCLIRemoteURLs:
    """Tests for remote URL handling in CLI."""

    def test_help_shows_url_support(self):
        """Test that help mentions URL support."""
        result = runner.invoke(app, ["summarize", "--help"])
        assert result.exit_code == 0
        assert "URL" in result.stdout or "url" in result.stdout.lower()

    def test_shallow_option_exists(self):
        """Test that shallow clone option exists."""
        result = runner.invoke(app, ["summarize", "--help"])
        assert result.exit_code == 0
        assert "--shallow" in result.stdout

    def test_clone_depth_option_exists(self):
        """Test that clone-depth option exists."""
        result = runner.invoke(app, ["summarize", "--help"])
        assert result.exit_code == 0
        assert "--clone-depth" in result.stdout

    def test_invalid_url_fails_gracefully(self):
        """Test that invalid URLs fail gracefully."""
        result = runner.invoke(app, [
            "summarize",
            "https://github.com/nonexistent-user-12345/nonexistent-repo-67890",
            "--no-llm"
        ])
        # Should fail but not crash
        assert result.exit_code == 1
        assert "error" in result.stdout.lower() or "not found" in result.stdout.lower()

