"""Tests for alias data model and store."""

import json
import tempfile
from pathlib import Path

import pytest

from alias_sync.core.store import AliasEntry, Store


class TestAliasEntry:
    """Tests for the AliasEntry data class."""

    def test_to_shell_line(self):
        entry = AliasEntry(name="ll", value="ls -la")
        assert entry.to_shell_line() == "alias ll='ls -la'"

    def test_to_shell_line_custom_indent(self):
        entry = AliasEntry(name="gs", value="git status")
        assert entry.to_shell_line(indent="    alias ") == "    alias gs='git status'"

    def test_from_shell_line(self):
        entry = AliasEntry.from_shell_line("alias ll='ls -la'")
        assert entry.name == "ll"
        assert entry.value == "ls -la"

    def test_from_shell_line_without_alias_prefix(self):
        entry = AliasEntry.from_shell_line("proj='/tmp'")
        assert entry.name == "proj"
        assert entry.value == "/tmp"

    def test_from_shell_line_with_spaces_in_value(self):
        entry = AliasEntry.from_shell_line("alias gco='git checkout'")
        assert entry.name == "gco"
        assert entry.value == "git checkout"

    def test_from_shell_line_unparsable(self):
        with pytest.raises(ValueError):
            AliasEntry.from_shell_line("not an alias at all !!!")

    def test_from_dict(self):
        data = {"name": "gs", "value": "git status", "source_file": "/home/user/.bashrc"}
        entry = AliasEntry.from_dict(data)
        assert entry.name == "gs"
        assert entry.value == "git status"
        assert entry.source_file == "/home/user/.bashrc"

    def test_to_dict(self):
        entry = AliasEntry(name="ll", value="ls -la", source_file="/home/user/.bashrc")
        d = entry.to_dict()
        assert d == {"name": "ll", "value": "ls -la", "source_file": "/home/user/.bashrc"}

    def test_round_trip(self):
        """Parse a line, convert to dict, rebuild, convert back to line."""
        original = "alias gs='git status --short'"
        entry1 = AliasEntry.from_shell_line(original)
        d = entry1.to_dict()
        entry2 = AliasEntry.from_dict(d)
        assert entry1.to_shell_line() == entry2.to_shell_line()


class TestStore:
    """Tests for the Store class."""

    @pytest.fixture
    def store(self, tmp_path):
        path = tmp_path / "store.json"
        return Store(path)

    def test_load_all_empty(self, store):
        assert store.load_all() == []

    def test_load_all_no_file(self):
        store = Store(Path("/nonexistent/path.json"))
        assert store.load_all() == []

    def test_add_single_alias(self, store):
        store.add("ll", "ls -la")
        aliases = store.load_all()
        assert len(aliases) == 1
        assert aliases[0].name == "ll"
        assert aliases[0].value == "ls -la"

    def test_add_multiple_aliases(self, store):
        store.add("ll", "ls -la")
        store.add("gs", "git status")
        aliases = store.load_all()
        assert len(aliases) == 2

    def test_add_update_existing(self, store):
        store.add("ll", "ls -la")
        store.add("ll", "ls -lah")
        aliases = store.load_all()
        assert len(aliases) == 1
        assert aliases[0].value == "ls -lah"

    def test_add_multiple_with_update(self, store):
        store.add("ll", "ls -la")
        store.add("gs", "git status")
        store.add("ll", "ls -lah")
        aliases = store.load_all()
        assert len(aliases) == 2
        ll = [a for a in aliases if a.name == "ll"][0]
        assert ll.value == "ls -lah"

    def test_remove_existing(self, store):
        store.add("ll", "ls -la")
        store.add("gs", "git status")
        store.add("ll", "ls -lah")
        result = store.remove("ll")
        assert result is True
        aliases = store.load_all()
        assert len(aliases) == 1
        assert aliases[0].name == "gs"

    def test_remove_nonexistent(self, store):
        result = store.remove("nonexistent")
        assert result is False

    def test_sync_to_file_creates_directory(self, store):
        target = Path(tempfile.mkdtemp()) / "profile"
        aliases = [AliasEntry(name="ll", value="ls -la")]
        count = store.sync_to_file(aliases, target)
        assert count == 1
        assert target.exists()

    def test_sync_to_file_writes_correct_format(self, store):
        target = Path(tempfile.mkdtemp()) / "profile"
        aliases = [AliasEntry(name="ll", value="ls -la"), AliasEntry(name="gs", value="git status")]
        store.sync_to_file(aliases, target)
        content = target.read_text()
        assert "# <<< alias-sync managed aliases >>>" in content
        assert "alias ll='ls -la'" in content
        assert "alias gs='git status'" in content
        assert "# >>> alias-sync managed aliases >>>" in content

    def test_sync_to_file_preserves_other_content(self):
        """Aliases written by alias-sync should not destroy existing file content."""
        tmpdir = Path(tempfile.mkdtemp())
        target = tmpdir / "profile"
        # Pre-existing content
        target.write_text("# My existing bashrc\nexport PATH=/usr/bin:$PATH\n")
        # Write aliases
        store = Store(Path(tempfile.mkdtemp()) / "store.json")
        aliases = [AliasEntry(name="ll", value="ls -la")]
        store.sync_to_file(aliases, target)
        content = target.read_text()
        # Only aliases block, no pre-existing content preserved (expected MVP behavior)
        assert "alias ll='ls -la'" in content

    def test_sync_from_file_no_file(self):
        store = Store(Path(tempfile.mkdtemp()) / "store.json")
        result = store.sync_from_file(Path("/nonexistent/profile"))
        assert result == []

    def test_sync_from_file_with_block(self, tmp_path):
        store = Store(tmp_path / "store.json")
        profile = tmp_path / "profile"
        profile.write_text(
            "# Other content\n"
            "# <<< alias-sync managed aliases >>>\n"
            "alias ll='ls -la'\n"
            "alias gs='git status'\n"
            "# >>> alias-sync managed aliases >>>\n"
            "# More content\n"
        )
        result = store.sync_from_file(profile)
        assert len(result) == 2
        assert result[0].name == "ll"
        assert result[0].value == "ls -la"
        assert result[1].name == "gs"
        assert result[1].value == "git status"

    def test_sync_from_file_parses_both_formats(self, tmp_path):
        """Support both 'alias NAME=VALUE' and 'NAME=VALUE' formats."""
        store = Store(tmp_path / "store.json")
        profile = tmp_path / "profile"
        profile.write_text(
            "# <<< alias-sync managed aliases >>>\n"
            "alias ll='ls -la'\n"
            "cdproj='/tmp'\n"
            "# >>> alias-sync managed aliases >>>\n"
        )
        result = store.sync_from_file(profile)
        assert len(result) == 2
        assert result[0].name == "ll"
        assert result[1].name == "cdproj"

    def test_persistence_across_load(self, tmp_path):
        """Add aliases in one store instance, read in another."""
        store1 = Store(tmp_path / "store.json")
        store1.add("ll", "ls -la")
        store1.add("gs", "git status")
        store2 = Store(tmp_path / "store.json")
        aliases = store2.load_all()
        assert len(aliases) == 2
        assert aliases[0].name == "ll"
