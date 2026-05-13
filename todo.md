# alias-sync — Todo

## Phase 1 — Project Setup

- [ ] Create project structure and config
- [ ] Set up Python project with pyproject.toml, venv
- [ ] Define alias store schema (store.json under ~/.config/alias-sync/)
- [ ] Add logging setup
- [ ] Create config loader (path overrides, interval)

## Phase 2 — Core Engine

- [ ] Implement alias data model (name, value, source file, platform)
- [ ] Build parser for bash (~/.bash_aliases)
- [ ] Build parser for zsh (~/.zsh_aliases)
- [ ] Build writer (serialize back to shell file format)
- [ ] Implement central alias store (JSON under ~/.config/alias-sync/store.json)
- [ ] Implement merge strategy (bidirectional sync between bash/zsh)

## Phase 3 — Sync Engine

- [ ] Implement sync loop with 5-minute interval
- [ ] Implement file change detection (stat-based)
- [ ] Implement bidirectional sync logic (bash → zsh, zsh → bash)
- [ ] Handle special characters and escaping in aliases

## Phase 4 — Service Layer

- [ ] Create service runner (run as background process)
- [ ] Implement `alias-sync start`, `stop`, `status`, `restart` commands
- [ ] Add PID file management
- [ ] Implement graceful shutdown (signal handlers)

## Phase 5 — CLI Interface

- [ ] Implement `alias-sync list` — show all current aliases
- [ ] Implement `alias-sync add <name> <value>` — add an alias
- [ ] Implement `alias-sync remove <name>` — remove an alias
- [ ] Implement `alias-sync sync-now` — force immediate sync
- [ ] Implement `alias-sync init` — bootstrap config file
- [ ] Add help text and usage examples

## Phase 6 — Cross-Platform

- [ ] Detect OS platform (Linux vs macOS)
- [ ] Detect shell profile path (check $SHELL)
- [ ] Add fallback shell discovery
- [ ] Test on both platforms

## Phase 7 — Polish

- [ ] Write unit tests (parsing, syncing)
- [ ] Write integration tests (full sync cycle)
- [ ] Write README with setup instructions
- [ ] Handle edge cases (empty files, permissions, missing dirs)
- [ ] Add verbose/quiet mode flag
- [ ] Add --dry-run for testing sync behavior
