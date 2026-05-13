"""CLI argument parser."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alias-sync",
        description="Sync aliases between bash and zsh on Linux/macOS",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose logging")
    parser.add_argument("--dry-run", action="store_true", help="Show what would happen without making changes")

    sub = parser.add_subparsers(dest="command")

    # list
    sub.add_parser("list", help="List all current aliases")

    # add
    p = sub.add_parser("add", help="Add an alias")
    p.add_argument("--name", required=True, help="Alias name")
    p.add_argument("--value", required=True, help="Alias value")

    # remove
    p = sub.add_parser("remove", help="Remove an alias")
    p.add_argument("--name", required=True, help="Alias name")

    # sync-now
    sub.add_parser("sync-now", help="Force immediate sync")

    # init
    sub.add_parser("init", help="Bootstrap config file")

    return parser
