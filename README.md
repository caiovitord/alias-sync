# alias-sync

**Sync aliases between bash and zsh on Linux and macOS.**

A lightweight CLI tool that maintains a single source of truth for your shell aliases and syncs them across your shell profiles automatically.

---

## Problem

Most developers maintain aliases in shell config files (`.bashrc`, `.bash_aliases`, `.zshrc`), but managing them across multiple files, shells, or machines is painful. Aliases get duplicated, forgotten, or out of sync.

## Solution

`alias-sync` stores all aliases in a single JSON file (`~/.config/alias-sync/store.json`) and automatically syncs them to your active shell profiles (`.bashrc` / `.zshrc`) every 5 minutes as a background service.

---

## Features

- ✅ **Single source of truth** — All aliases stored in one JSON file
- ✅ **Bidirectional sync** — Bash and zsh always stay in sync
- ✅ **Background service** — Runs automatically, syncs every 5 minutes
- ✅ **CLI management** — Add, remove, list aliases from the terminal
- ✅ **Cross-platform** — Works on Linux and macOS
- ✅ **Zero dependencies** — Pure Python, no external libraries needed
- ✅ **Safe** — Aliases managed by alias-sync are clearly marked with comment blocks

---

## Installation

### Quick Setup (recommended)

```bash
git clone git@github.com:caiovitord/alias-sync.git
cd alias-sync
make setup
```

This one command: creates the venv, installs the package + dev deps, bootstraps `~/.config/alias-sync/config.json`, and creates `~/.bash_aliases` / `~/.zsh_aliases` if they don't exist.

### Manual Install

```bash
cd projects/alias-sync   # or your clone path
uv venv
source .venv/bin/activate
uv pip install -e .
uv pip install pytest
alias-sync init
```

### Bootstrap

After install, bootstrap your config:

```bash
alias-sync init
```

Creates `~/.config/alias-sync/config.json` with default settings.

---

## Usage

### CLI Commands

| Command | Description |
|---|---|
| `alias-sync list` | List all current aliases |
| `alias-sync add --name <name> --value <value>` | Add an alias |
| `alias-sync remove --name <name>` | Remove an alias |
| `alias-sync sync-now` | Force an immediate sync |
| `alias-sync init` | Bootstrap the config file |
| `alias-sync start` | Start the background service |
| `alias-sync stop` | Stop the background service |
| `alias-sync status` | Check if the service is running |
| `alias-sync restart` | Restart the service |

### Examples

```bash
# Add an alias
alias-sync add --name gs --value "git status"
alias-sync add --name ll --value "ls -la"

# List all aliases
alias-sync list

# Remove an alias
alias-sync remove --name gs

# Force sync (writes to both .bashrc and .zshrc)
alias-sync sync-now

# Start the background service
alias-sync start
```

### Service Management

```bash
# Start the sync service
alias-sync start
# → alias-sync started (PID 12345)

# Check status
alias-sync status
# → alias-sync is running (PID 12345)

# Stop the service
alias-sync stop
# → alias-sync stopped (PID 12345)

# Restart
alias-sync restart
```

### Flags

| Flag | Description |
|---|---|
| `-v` / `--verbose` | Enable verbose logging |
| `--dry-run` | Show what would happen without making changes |

---

## Architecture

```
~/.config/alias-sync/
├── config.json        ← Configuration (interval, paths, etc.)
├── store.json         ← Source of truth: all aliases
└── run/
    └── alias-sync.pid ← Service PID file

~/.bashrc          ← Managed by alias-sync (writes alias block)
~/.zshrc           ← Managed by alias-sync (writes alias block)
```

### Data Flow

```
add / remove / list
        ↓
   store.json (source of truth)
        ↓
   Runner syncs to ~/.bashrc + ~/.zshrc
```

Aliases managed by alias-sync are wrapped in a comment block:

```bash
# <<< alias-sync managed aliases >>>
alias ll='ls -la'
alias gs='git status'
# >>> alias-sync managed aliases >>>
```

This ensures other tools don't interfere with your managed aliases.

---

## Configuration

`~/.config/alias-sync/config.json`:

```json
{
  "store_path": "~/.config/alias-sync/store.json",
  "interval_seconds": 300,
  "pid_dir": "~/.config/alias-sync/run",
  "bash_aliases": "~/.bash_aliases",
  "zsh_aliases": "~/.zsh_aliases"
}
```

### Settings

| Setting | Default | Description |
|---|---|---|
| `store_path` | `~/.config/alias-sync/store.json` | Where aliases are stored |
| `interval_seconds` | `300` | Sync loop interval |
| `pid_dir` | `~/.config/alias-sync/run` | Service PID directory |
| `bash_aliases` | `~/.bash_aliases` (fallback: `~/.bashrc`) | Bash aliases file |
| `zsh_aliases` | `~/.zsh_aliases` (fallback: `~/.zshrc`) | Zsh aliases file |

---

## Sync Behavior

- **Bidirectional** — Aliases in both bash and zsh profiles are merged into `store.json`
- **Store is truth** — When syncing, the store is written to both profiles
- **Merges** — If you add an alias directly in a profile, the next sync picks it up and normalizes
- **Escaping** — Single quotes in alias values are automatically escaped

---

## Cross-Platform Support

| Platform | Default bash file | Default zsh file |
|---|---|---|
| Linux | `~/.bash_aliases` (→ `~/.bashrc`) | `~/.zsh_aliases` (→ `~/.zshrc`) |
| macOS | `~/.bash_aliases` (→ `~/.bashrc`) | `~/.zsh_aliases` (→ `~/.zshrc`) |

The tool auto-detects `$SHELL` and falls back to the main config file if the dedicated aliases file doesn't exist.

---

## Sync Between Machines

In the MVP, sync between machines is handled by versioning `store.json` with Git:

```bash
# Push your aliases to the cloud
cp ~/.config/alias-sync/store.json ~/projects/alias-store/store.json
git -C ~/projects/alias-store add .
git -C ~/projects/alias-store commit -m "update aliases"
git -C ~/projects/alias-store push

# On another machine, pull and run sync
git -C ~/projects/alias-store pull
alias-sync sync-now
```

Multi-machine sync with automatic push/pull is planned for a future release.

---

## Development

### Makefile

```bash
make help          # Show available commands
make setup         # Full bootstrap (venv + install + config + files)
make install       # Install package in editable mode
make install-dev   # Install + dev deps
make test          # Run tests
make test-verbose  # Run tests with -v
make lint          # Flake8 check
make clean         # Remove build/cache artifacts
make dev ARGS="list"   # Run CLI command directly
```

### Project Structure

```
projects/alias-sync/
├── src/alias_sync/
│   ├── __init__.py
│   ├── __main__.py      ← CLI entry point
│   ├── cli/
│   │   └── parser.py    ← Argument parsing
│   ├── core/
│   │   ├── config.py    ← Configuration loader
│   │   ├── store.py     ← Alias data model + JSON store
│   │   └── errors.py    ← Custom exceptions
│   └── service/
│       └── runner.py    ← Background service runner
├── tests/
│   ├── test_cli.py      ← CLI end-to-end tests
│   ├── test_store.py    ← Store + AliasEntry tests
│   ├── test_parser.py   ← Parser tests
│   ├── test_config.py   ← Config tests
│   └── test_runner.py   ← Service runner tests
├── pyproject.toml       ← Package config
├── Makefile             ← Development commands
├── todo.md              ← Roadmap
└── README.md            ← This file
```

### Running Tests

```bash
make test        # Quick run
make test-verbose # Verbose
```

### Adding a New CLI Command

1. Add the subparser in `src/alias_sync/cli/parser.py`
2. Add the handler in `src/alias_sync/__main__.py`
3. Add tests in `tests/test_cli.py`
4. Run `make test` to verify

---

## MVP Scope

The current MVP focuses on:

- ✅ CLI for managing aliases (add, remove, list)
- ✅ JSON store as single source of truth
- ✅ Bidirectional sync between bash and zsh
- ✅ Background service with 5-min sync loop
- ✅ Cross-platform (Linux + macOS)
- ✅ Full test suite (65 tests, 65 passing)
- ✅ Makefile for easy setup

### Planned

- [ ] File change detection (watchdog-based, less CPU)
- [ ] Automatic multi-machine sync via SSH/Git
- [ ] Function support (not just `alias NAME='value'`)
- [ ] Multiple bash config file support (`.bash_profile`, `.bash_login`, etc.)
- [ ] systemd service file for production use
- [ ] Package publish to PyPI
- [ ] `--dry-run` improvements
- [ ] Full integration test coverage

---

## License

MIT
