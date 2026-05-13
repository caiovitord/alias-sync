"""Tests for CLI parser."""

import pytest
import argparse

from alias_sync.cli.parser import build_parser


class TestBuildParser:
    """Tests for the argparse CLI parser."""

    @pytest.fixture
    def parser(self):
        return build_parser()

    def test_help(self, parser, capsys):
        with pytest.raises(SystemExit):
            parser.parse_args(["--help"])
        captured = capsys.readouterr()
        assert "alias-sync" in captured.out

    def test_default_command_none(self, parser):
        args = parser.parse_args([])
        assert args.command is None

    def test_verbose_flag(self, parser):
        args = parser.parse_args(["-v"])
        assert args.verbose is True

    def test_dry_run_flag(self, parser):
        args = parser.parse_args(["--dry-run"])
        assert args.dry_run is True

    def test_list_command(self, parser):
        args = parser.parse_args(["list"])
        assert args.command == "list"

    def test_add_command(self, parser):
        args = parser.parse_args(["add", "--name", "ll", "--value", "ls -la"])
        assert args.command == "add"
        assert args.name == "ll"
        assert args.value == "ls -la"

    def test_add_command_missing_name(self, parser):
        with pytest.raises(SystemExit):
            parser.parse_args(["add", "--value", "ls -la"])

    def test_add_command_missing_value(self, parser):
        with pytest.raises(SystemExit):
            parser.parse_args(["add", "--name", "ll"])

    def test_remove_command(self, parser):
        args = parser.parse_args(["remove", "--name", "ll"])
        assert args.command == "remove"
        assert args.name == "ll"

    def test_sync_now_command(self, parser):
        args = parser.parse_args(["sync-now"])
        assert args.command == "sync-now"

    def test_init_command(self, parser):
        args = parser.parse_args(["init"])
        assert args.command == "init"

    def test_combined_flags(self, parser):
        args = parser.parse_args(["-v", "--dry-run", "add", "--name", "gs", "--value", "git status"])
        assert args.verbose is True
        assert args.dry_run is True
        assert args.command == "add"
        assert args.name == "gs"
        assert args.value == "git status"
