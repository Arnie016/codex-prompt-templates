.PHONY: help audit ci validate install install-direct clean
.DEFAULT_GOAL := help

SUPERCHARGE_PLUGIN ?= .
SKILLS_DIR ?= $(SUPERCHARGE_PLUGIN)/skills

help:
	@echo "Codex Agent Skills maintenance"
	@echo
	@echo "Targets:"
	@echo "  make audit      # skill_audit.sh on skills"
	@echo "  make ci         # CI-compatible audit + helper smoke checks"
	@echo "  make validate   # full maintenance pass (audit + helpers + quick_validate)"
	@echo "  make install    # validate + sync to $$HOME/.codex/skills"
	@echo "  make install-direct # sync skills without quick_validate.py"
	@echo
	@echo "Notes:"
	@echo "  - Runs scripts under $(SUPERCHARGE_PLUGIN)/scripts/"
	@echo "  - Requires python3 + quick_validate.py (from system skill-creator)"

audit:
	@$(SUPERCHARGE_PLUGIN)/scripts/skill_audit.sh $(SKILLS_DIR)

ci:
	@$(SUPERCHARGE_PLUGIN)/scripts/skill_audit.sh --strict $(SKILLS_DIR)
	@python3 $(SUPERCHARGE_PLUGIN)/scripts/plugin_discovery_audit.py --plugin-root $(SUPERCHARGE_PLUGIN) --strict
	@$(SUPERCHARGE_PLUGIN)/scripts/validate_helpers.sh

validate:
	@$(SUPERCHARGE_PLUGIN)/scripts/maintenance_pass.sh

install:
	@$(SUPERCHARGE_PLUGIN)/scripts/maintenance_pass.sh --install

install-direct:
	@$(SUPERCHARGE_PLUGIN)/scripts/install_to_codex_skills.sh
