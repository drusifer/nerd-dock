# Thin forwarding shim to Taskfile.yml (go-task) for `make` and `bobp make` muscle memory.
# All tasks, dependencies, and caching live in Taskfile.yml.
# First-time setup (OS packages, mise, task, gitleaks): make bootstrap

# Pick up mise-installed tools even if the caller's shell has not run `mise activate`.
export PATH := $(HOME)/.local/share/mise/shims:$(HOME)/.local/bin:/snap/bin:$(PATH)

TASK := $(shell command -v task 2>/dev/null || command -v go-task 2>/dev/null)

MISE := $(shell command -v mise 2>/dev/null || echo $(HOME)/.local/bin/mise)

.PHONY: all help _check-task bootstrap install-tools install-system-deps

all: help

# The bootstrap targets live here because they must work before `task` is installed.
bootstrap: install-system-deps install-tools ## One-time setup: OS packages, mise, task, gitleaks

install-tools: ## Install mise (user-level, no sudo) and the tools pinned in mise.toml
	@test -x "$(MISE)" || curl -fsSL https://mise.run | sh
	$(MISE) trust mise.toml
	$(MISE) install
	$(MISE) reshim

# The only target that uses sudo: OS packages cannot come from mise (see docs/SDLC.md).
install-system-deps: ## Install Fedora system packages via dnf (requires sudo)
	sudo dnf install -y python3-gobject gtk4 libadwaita ibus-libs \
		pulseaudio-utils git curl pipx

help: _check-task
	@$(TASK) --list

_check-task:
	@if [ -z "$(TASK)" ]; then \
		echo "Error: 'task' (go-task) is not installed."; \
		echo "Run 'make bootstrap' (or 'make install-tools') or install Task directly (https://taskfile.dev/installation/)."; \
		exit 1; \
	fi

# Prevent the catch-all rule from matching build files themselves.
Makefile Taskfile.yml mise.toml: ;

%: _check-task
	@$(TASK) $@ $(if $(ARGS),-- $(ARGS))
