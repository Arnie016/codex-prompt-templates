.PHONY: help audit ci templates validate install install-direct feedback refresh-discovery-radar public-readiness public-dry-run public-sync clean
.DEFAULT_GOAL := help

SUPERCHARGE_PLUGIN ?= .
SKILLS_DIR ?= $(SUPERCHARGE_PLUGIN)/skills
PUBLIC_REPO ?= ../codex-prompt-templates-public

help:
	@echo "Codex Agent Skills maintenance"
	@echo
	@echo "Targets:"
	@echo "  make audit      # skill_audit.sh on skills"
	@echo "  make ci         # CI-compatible audit + helper smoke checks"
	@echo "  make templates  # validate reusable Codex prompt templates"
	@echo "  make validate   # full maintenance pass (audit + helpers + quick_validate)"
	@echo "  make install    # validate + sync to $$HOME/.codex/skills"
	@echo "  make install-direct # sync skills without quick_validate.py"
	@echo "  make feedback   # grade pack artifacts and refresh local feedback status"
	@echo "  make refresh-discovery-radar # refresh exact GitHub visibility evidence"
	@echo "  make public-readiness # check publication metadata against dated GitHub evidence"
	@echo "  make public-dry-run # preview sync to ../codex-prompt-templates-public"
	@echo "  make public-sync # apply sync to ../codex-prompt-templates-public"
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

templates:
	@python3 $(SUPERCHARGE_PLUGIN)/scripts/prompt_template_catalog.py --templates-dir $(SUPERCHARGE_PLUGIN)/prompt-templates --validate

validate:
	@$(SUPERCHARGE_PLUGIN)/scripts/maintenance_pass.sh

install:
	@$(SUPERCHARGE_PLUGIN)/scripts/maintenance_pass.sh --install

install-direct:
	@$(SUPERCHARGE_PLUGIN)/scripts/install_to_codex_skills.sh

feedback:
	@python3 $(SUPERCHARGE_PLUGIN)/scripts/supercharge_feedback.py evaluate --plugin-root $(SUPERCHARGE_PLUGIN) --task "Codex Supercharge feedback sweep" --action evaluated --command "make feedback"

refresh-discovery-radar:
	@python3 $(SUPERCHARGE_PLUGIN)/scripts/refresh_github_discovery_radar.py --plugin-root $(SUPERCHARGE_PLUGIN) --write

public-readiness:
	@python3 $(SUPERCHARGE_PLUGIN)/scripts/plugin_discovery_audit.py --plugin-root $(SUPERCHARGE_PLUGIN) --public-readiness --strict

public-dry-run:
	@$(SUPERCHARGE_PLUGIN)/scripts/sync_public_repo.sh $(PUBLIC_REPO)

public-sync:
	@$(SUPERCHARGE_PLUGIN)/scripts/sync_public_repo.sh --apply $(PUBLIC_REPO)
