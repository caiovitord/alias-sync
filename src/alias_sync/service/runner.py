"""Background service runner with periodic sync."""

import time
import os
import signal
import json
from pathlib import Path
from typing import Optional

from alias_sync.core.config import Config
from alias_sync.core.store import Store, AliasEntry


class Runner:
    """Runs the sync loop and manages the service."""

    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self._pid_file = config.pid_dir / "alias-sync.pid"

    def start(self, daemon: bool = False):
        """Start the sync service."""
        if self.is_running():
            print("alias-sync is already running.", file=__import__("sys").stderr)
            return

        self.running = True
        self._ensure_pid_dir()
        pid = os.fork()
        if pid > 0:
            # Parent: write PID
            self._pid_file.write_text(str(pid))
            print(f"alias-sync started (PID {pid})")
            return

        # Child: daemonize
        os.setsid()
        self._install_signal_handlers()
        self._run_loop()

    def stop(self):
        """Stop the running service."""
        pid = self._read_pid()
        if pid is None:
            print("alias-sync is not running.", file=__import__("sys").stderr)
            return
        try:
            os.kill(pid, signal.SIGTERM)
            self._remove_pid()
            print(f"alias-sync stopped (PID {pid})")
        except ProcessLookupError:
            self._remove_pid()
            print("alias-sync was not running (stale PID removed).", file=__import__("sys").stderr)

    def status(self) -> bool:
        """Check if the service is running."""
        pid = self._read_pid()
        if pid is None:
            return False
        try:
            os.kill(pid, 0)
            return True
        except ProcessLookupError:
            self._remove_pid()
            return False

    def sync_once(self):
        """Perform one sync cycle between bash and zsh."""
        store = Store(self.config.store_path)

        # Read from both profiles
        bash_aliases = store.sync_from_file(self.config.bash_aliases)
        zsh_aliases = store.sync_from_file(self.config.zsh_aliases)

        # Merge: store is source of truth — rebuild from stored aliases
        all_aliases = store.load_all()

        # Write to bash profile
        store.sync_to_file(all_aliases, self.config.bash_aliases)

        # Write to zsh profile
        store.sync_to_file(all_aliases, self.config.zsh_aliases)

    def _run_loop(self):
        """Main sync loop."""
        self.running = True
        while self.running:
            try:
                self.sync_once()
            except Exception as e:
                print(f"Sync error: {e}", file=__import__("sys").stderr)
            time.sleep(self.config.interval_seconds)

    def is_running(self) -> bool:
        return self.status()

    def _install_signal_handlers(self):
        import sys
        def _stop(signum, frame):
            self.running = False
        signal.signal(signal.SIGTERM, _stop)
        signal.signal(signal.SIGINT, _stop)

    def _ensure_pid_dir(self):
        self.config.pid_dir.mkdir(parents=True, exist_ok=True)

    def _read_pid(self) -> Optional[int]:
        if not self._pid_file.exists():
            return None
        try:
            return int(self._pid_file.read_text().strip())
        except (ValueError, IOError):
            return None

    def _remove_pid(self):
        if self._pid_file.exists():
            self._pid_file.unlink()
