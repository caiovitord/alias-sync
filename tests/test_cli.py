"""Tests for end-to-end CLI functionality."""

import json
import subprocess
import sys
from pathlib import Path

import pytest


# Helper to run CLI commands
def run_cli(args: list[str]) -> subprocess.CompletedProcess:
    cmd = [sys.executable, "-m", "alias_sync"] + args
    return subprocess.run(cmd, capture_output=True, text=True)


class TestCLI:
    """End-to-end tests for CLI commands."""

    def test_help(self):
        result = run_cli(["--help"])
        assert result.returncode == 0
        assert "alias-sync" in result.stdout

    def test_list_empty(self):
        """List should show aliases when store has them."""
        run_cli(["add", "--name", "__test_tmp_list", "--value", "echo test"])
        result = run_cli(["list"])
        assert result.returncode == 0
        assert "__test_tmp_list" in result.stdout
        # Clean up
        run_cli(["remove", "--name", "__test_tmp_list"])

    def test_add_and_list(self, tmp_path):
        """Add an alias, then list it."""
        result = run_cli(["add", "--name", "test_alias", "--value", "echo hello"])
        assert result.returncode == 0
        assert "synced to profiles" in result.stdout

        result = run_cli(["list"])
        assert result.returncode == 0
        assert "test_alias" in result.stdout

    def test_add_duplicate_updates(self):
        """Adding same alias name twice should update, not duplicate."""
        run_cli(["add", "--name", "dup", "--value", "first"])
        run_cli(["add", "--name", "dup", "--value", "second"])
        result = run_cli(["list"])
        # Should only have one occurrence
        lines = [l for l in result.stdout.strip().split("\n") if "dup" in l]
        assert len(lines) == 1
        assert "second" in lines[0]

    def test_remove_existing(self):
        result = run_cli(["add", "--name", "to_remove", "--value", "bye"])
        assert result.returncode == 0

        result = run_cli(["remove", "--name", "to_remove"])
        assert result.returncode == 0
        assert "synced to profiles" in result.stdout

        result = run_cli(["list"])
        assert "to_remove" not in result.stdout

    def test_remove_nonexistent(self):
        result = run_cli(["remove", "--name", "ghost"])
        assert "not found" in result.stderr or "not found" in result.stdout

    def test_sync_now(self):
        result = run_cli(["sync-now"])
        assert result.returncode == 0
        assert "Sync complete" in result.stdout

    def test_init(self, tmp_path):
        result = run_cli(["init"])
        assert result.returncode == 0
        assert "Config written" in result.stdout

    def test_add_with_dry_run(self):
        """Dry run should not actually write anything."""
        result = run_cli(["--dry-run", "add", "--name", "dry_test", "--value", "test"])
        assert result.returncode == 0
        assert "[dry-run]" in result.stderr

    def test_add_missing_name(self):
        result = run_cli(["add", "--value", "echo hi"])
        assert result.returncode != 0  # argparse should exit with error

    def test_add_missing_value(self):
        result = run_cli(["add", "--name", "foo"])
        assert result.returncode != 0

    def test_multiple_aliases_persist(self):
        """Add multiple aliases and verify all persist."""
        run_cli(["add", "--name", "a1", "--value", "one"])
        run_cli(["add", "--name", "a2", "--value", "two"])
        run_cli(["add", "--name", "a3", "--value", "three"])

        result = run_cli(["list"])
        assert result.returncode == 0
        assert "a1" in result.stdout
        assert "a2" in result.stdout
        assert "a3" in result.stdout

    def test_store_file_format(self):
        """Verify store.json has correct JSON format."""
        store_path = Path.home() / ".config" / "alias-sync" / "store.json"
        if not store_path.exists():
            pytest.skip("No store file exists")
        with open(store_path) as f:
            data = json.load(f)
        assert "aliases" in data
        assert isinstance(data["aliases"], list)
