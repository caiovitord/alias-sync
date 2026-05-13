"""Tests for the Runner (service) class."""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from alias_sync.core.config import Config
from alias_sync.core.store import Store
from alias_sync.service.runner import Runner


class TestRunner:
    """Tests for the Runner service."""

    @pytest.fixture
    def tmp_config(self, tmp_path):
        store = tmp_path / "store.json"
        pid_dir = tmp_path / "run"
        bash_aliases = tmp_path / "bash_aliases"
        zsh_aliases = tmp_path / "zsh_aliases"
        bash_aliases.write_text("# empty\n")
        zsh_aliases.write_text("# empty\n")
        return Config(
            store_path=store,
            interval_seconds=1,  # fast for tests
            pid_dir=pid_dir,
            bash_aliases=bash_aliases,
            zsh_aliases=zsh_aliases,
        )

    def test_runner_init(self, tmp_config):
        runner = Runner(tmp_config)
        assert runner.config == tmp_config
        assert runner.running is False

    def test_sync_once_writes_both_profiles(self, tmp_config):
        runner = Runner(tmp_config)

        # Add aliases to store
        store = Store(tmp_config.store_path)
        store.add("ll", "ls -la")
        store.add("gs", "git status")

        runner.sync_once()

        bash_content = tmp_config.bash_aliases.read_text()
        zsh_content = tmp_config.zsh_aliases.read_text()

        assert "alias ll='ls -la'" in bash_content
        assert "alias gs='git status'" in bash_content
        assert "alias ll='ls -la'" in zsh_content
        assert "alias gs='git status'" in zsh_content

    def test_sync_once_bidi_bash_to_zsh(self, tmp_config):
        """Bash aliases should be written to zsh profile."""
        runner = Runner(tmp_config)
        store = Store(tmp_config.store_path)
        store.add("ll", "ls -la")
        runner.sync_once()

        zsh = tmp_config.zsh_aliases.read_text()
        assert "alias ll='ls -la'" in zsh

    def test_sync_once_bidi_zsh_to_bash(self, tmp_config):
        """Zsh aliases should be written to bash profile."""
        runner = Runner(tmp_config)
        store = Store(tmp_config.store_path)
        store.add("gs", "git status")
        runner.sync_once()

        bash = tmp_config.bash_aliases.read_text()
        assert "alias gs='git status'" in bash

    def test_is_running_false_no_pid(self, tmp_config):
        runner = Runner(tmp_config)
        assert runner.is_running() is False

    def test_stop_no_pid_file(self, tmp_config):
        runner = Runner(tmp_config)
        runner.stop()  # Should not crash

    def test_pid_file_cleaned_on_stale(self, tmp_config):
        """If PID file exists but process doesn't, stop should clean it."""
        runner = Runner(tmp_config)
        tmp_config.pid_dir.mkdir(parents=True, exist_ok=True)
        (tmp_config.pid_dir / "alias-sync.pid").write_text("99999")  # non-existent PID
        runner.stop()  # Should clean stale PID
        assert not (tmp_config.pid_dir / "alias-sync.pid").exists()

    def test_sync_once_empty_store(self, tmp_config):
        """Syncing with empty store should still produce valid profile content."""
        runner = Runner(tmp_config)
        runner.sync_once()
        content = tmp_config.bash_aliases.read_text()
        assert "# <<< alias-sync managed aliases >>>" in content
        assert "# >>> alias-sync managed aliases >>>" in content
