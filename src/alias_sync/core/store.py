"""Data model for aliases."""

from dataclasses import dataclass, field
import json
from pathlib import Path
import re
from typing import Any


@dataclass
class AliasEntry:
    """A single alias entry."""
    name: str
    value: str
    source_file: str = ""

    def to_shell_line(self, indent: str = "alias ") -> str:
        return f"{indent}{self.name}='{self.value}'"

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "value": self.value, "source_file": self.source_file}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AliasEntry":
        return cls(
            name=data["name"],
            value=data["value"],
            source_file=data.get("source_file", ""),
        )

    @classmethod
    def from_shell_line(cls, line: str, source_file: str = "") -> "AliasEntry":
        """Parse 'alias NAME=VALUE' or 'NAME=VALUE' from shell profile."""
        line = line.strip()
        # Strip leading 'alias '
        if line.startswith("alias "):
            line = line[6:]

        # Match name=value
        match = re.match(r"^([a-zA-Z_][a-zA-Z0-9_]*)='(.*?)'$", line)
        if not match:
            match = re.match(r"^([a-zA-Z_][a-zA-Z0-9_]*)=(.*?)$", line)

        if match:
            return cls(name=match.group(1), value=match.group(2), source_file=source_file)
        raise ValueError(f"Cannot parse alias line: {line}")


class Store:
    """Central alias store — source of truth in JSON."""

    def __init__(self, store_path: Path):
        self.store_path = store_path

    def load_all(self) -> list[AliasEntry]:
        if not self.store_path.exists():
            return []
        with open(self.store_path) as f:
            data = json.load(f)
        return [AliasEntry.from_dict(a) for a in data.get("aliases", [])]

    def save_all(self, aliases: list[AliasEntry]) -> None:
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        data = {"aliases": [a.to_dict() for a in aliases]}
        with open(self.store_path, "w") as f:
            json.dump(data, f, indent=2)

    def add(self, name: str, value: str) -> None:
        aliases = self.load_all()
        # Update if exists, else append
        for a in aliases:
            if a.name == name:
                a.value = value
                self.save_all(aliases)
                return
        aliases.append(AliasEntry(name=name, value=value))
        self.save_all(aliases)

    def remove(self, name: str) -> bool:
        aliases = self.load_all()
        before = len(aliases)
        aliases = [a for a in aliases if a.name != name]
        if len(aliases) == before:
            return False
        self.save_all(aliases)
        return True

    def sync_to_file(self, aliases: list[AliasEntry], target_file: Path) -> int:
        """Write all aliases to a shell profile file. Returns count written."""
        lines = [f"# <<< alias-sync managed aliases >>>"]
        for a in aliases:
            lines.append(a.to_shell_line())
        lines.append(f"# >>> alias-sync managed aliases >>>")

        target_file.parent.mkdir(parents=True, exist_ok=True)
        with open(target_file, "w") as f:
            f.write("\n".join(lines) + "\n")
        return len(aliases)

    def sync_from_file(self, source_file: Path) -> list[AliasEntry]:
        """Read aliases from a shell profile file."""
        if not source_file.exists():
            return []
        aliases = []
        in_block = False
        with open(source_file) as f:
            for line in f:
                stripped = line.strip()
                if "# <<< alias-sync managed aliases" in stripped:
                    in_block = True
                    continue
                if "# >>> alias-sync managed aliases" in stripped:
                    in_block = False
                    continue
                if in_block and stripped and not stripped.startswith("#"):
                    try:
                        aliases.append(AliasEntry.from_shell_line(stripped, str(source_file)))
                    except ValueError:
                        pass
        return aliases
