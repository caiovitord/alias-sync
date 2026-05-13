#!/usr/bin/env python3
"""alias-sync: CLI entry point."""

import sys
import logging

from alias_sync.core.config import Config
from alias_sync.core.errors import AliasSyncError
from alias_sync.cli.parser import build_parser
from alias_sync.service.runner import Runner
from alias_sync.core.store import Store


logger = logging.getLogger("alias_sync")


def main():
    parser = build_parser()
    args = parser.parse_args()

    # Configure logging
    log_level = logging.DEBUG if args.verbose else logging.WARNING
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )

    try:
        config = Config.load()
    except Exception as e:
        print(f"Error loading config: {e}", file=sys.stderr)
        sys.exit(1)

    store = Store(config.store_path)

    # Dispatch to commands
    if args.command == "list":
        aliases = store.load_all()
        if not aliases:
            print("No aliases found.")
            return
        for alias in sorted(aliases, key=lambda a: a.name):
            print(f"alias {alias.name}='{alias.value}'")

    elif args.command == "add":
        if not args.name or not args.value:
            print("Error: --name and --value are required", file=sys.stderr)
            sys.exit(1)
        store.add(args.name, args.value)
        if not args.dry_run:
            sync = Runner(config)
            sync.sync_once()
            print(f"Added alias '{args.name}' synced to profiles.")
        else:
            print(f"[dry-run] Would add alias '{args.name}={args.value}'", file=sys.stderr)

    elif args.command == "remove":
        if not args.name:
            print("Error: --name is required", file=sys.stderr)
            sys.exit(1)
        if store.remove(args.name):
            if not args.dry_run:
                sync = Runner(config)
                sync.sync_once()
                print(f"Removed alias '{args.name}' synced to profiles.")
            else:
                print(f"[dry-run] Would remove alias '{args.name}'", file=sys.stderr)
        else:
            print(f"Alias '{args.name}' not found.", file=sys.stderr)

    elif args.command == "sync-now":
        sync = Runner(config)
        sync.sync_once()
        print("Sync complete.")

    elif args.command == "init":
        config_path = config.store_path.parent / "config.json"
        config.to_json(config_path)
        print(f"Config written to {config_path}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
