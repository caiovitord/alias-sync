.PHONY: help install install-dev test test-verbose lint clean dev bootstrap

# ─── help ───────────────────────────────────────────────────
help:
	@echo "alias-sync — Setup & development"
	@echo ""
	@echo "  setup         Bootstrap: create venv, install deps, bootstrap config"
	@echo "  install       Install the package (editable)"
	@echo "  install-dev   Install + dev deps (pytest)"
	@echo "  test          Run test suite"
	@echo "  test-verbose  Run tests with -v"
	@echo "  lint          Check code style (flake8)"
	@echo "  clean         Remove build/cache artifacts"
	@echo "  dev           Run CLI: make dev ARGS=\"list\""

# ─── bootstrap (one-command setup) ──────────────────────────
setup:
	@echo "🦜 Bootstrapping alias-sync..."
	@# Create virtual environment if not exists
	@if [ ! -d ".venv" ]; then echo "→ Creating venv..."; uv venv; fi
	@source .venv/bin/activate && uv pip install -e .
	@source .venv/bin/activate && uv pip install pytest
	@# Bootstrap config if not exists
	@if [ ! -f "$$HOME/.config/alias-sync/config.json" ]; then \
		echo "→ Bootstrapping config..."; \
		source .venv/bin/activate && python -m alias_sync init; \
	fi
	@# Create bash_aliases if doesn't exist
	@if [ ! -f "$$HOME/.bash_aliases" ]; then \
		touch $$HOME/.bash_aliases && echo "→ Created $$HOME/.bash_aliases"; \
	fi
	@# Create zsh_aliases if doesn't exist
	@if [ ! -f "$$HOME/.zsh_aliases" ]; then \
		touch $$HOME/.zsh_aliases && echo "→ Created $$HOME/.zsh_aliases"; \
	fi
	@echo "✅ alias-sync ready! Try: make dev ARGS=\"list\""

# ─── install ────────────────────────────────────────────────
install:
	@source .venv/bin/activate && uv pip install -e .

install-dev:
	@source .venv/bin/activate && uv pip install -e .
	@source .venv/bin/activate && uv pip install pytest

# ─── test ───────────────────────────────────────────────────
test:
	@.venv/bin/python -m pytest tests/

test-verbose:
	@.venv/bin/python -m pytest tests/ -v

# ─── lint ───────────────────────────────────────────────────
lint:
	@source .venv/bin/activate && uv pip install flake8 black >/dev/null 2>&1 || true
	@source .venv/bin/activate && flake8 src/ tests/ --max-line-length 120 --ignore E203,W503 || true

# ─── clean ──────────────────────────────────────────────────
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf build/ dist/ *.egg-info/ .pytest_cache/ htmlcov/ .coverage
	@echo "Cleaned build artifacts"

# ─── dev ────────────────────────────────────────────────────
dev:
	@.venv/bin/python -m alias_sync $(ARGS)
