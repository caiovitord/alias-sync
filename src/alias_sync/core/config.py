"""Configuration loader."""

from pathlib import Path
import json
import os


DEFAULT_STORE_DIR = Path.home() / ".config" / "alias-sync"


class Config:
    """Runtime configuration for alias-sync."""

    def __init__(
        self,
        store_path: Path = DEFAULT_STORE_DIR / "store.json",
        interval_seconds: int = 300,
        pid_dir: Path = Path.home() / ".config" / "alias-sync" / "run",
        bash_aliases: Path | None = None,
        zsh_aliases: Path | None = None,
    ):
        self.store_path = store_path
        self.interval_seconds = interval_seconds
        self.pid_dir = pid_dir
        # Auto-detect shell profiles if not provided
        self.bash_aliases = bash_aliases or Path.home() / ".bash_aliases"
        self.zsh_aliases = zsh_aliases or Path.home() / ".zsh_aliases"
        # Fallbacks if dedicated files don't exist
        if not self.bash_aliases.exists():
            self.bash_aliases = Path.home() / ".bashrc"
        if not self.zsh_aliases.exists():
            self.zsh_aliases = Path.home() / ".zshrc"

    @classmethod
    def load(cls) -> "Config":
        config_file = DEFAULT_STORE_DIR / "config.json"
        if config_file.exists():
            with open(config_file) as f:
                data = json.load(f)
            return cls(
                store_path=Path(data.get("store_path", DEFAULT_STORE_DIR / "store.json")),
                interval_seconds=int(data.get("interval_seconds", 300)),
                pid_dir=Path(data.get("pid_dir", DEFAULT_STORE_DIR.parent / "run")),
                bash_aliases=Path(data.get("bash_aliases")) if data.get("bash_aliases") else None,
                zsh_aliases=Path(data.get("zsh_aliases")) if data.get("zsh_aliases") else None,
            )
        return cls()

    def to_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "store_path": str(self.store_path),
            "interval_seconds": self.interval_seconds,
            "pid_dir": str(self.pid_dir),
            "bash_aliases": str(self.bash_aliases),
            "zsh_aliases": str(self.zsh_aliases),
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
