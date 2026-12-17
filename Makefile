# Makefile for project management
# The tools come from .config/mise.toml: run `mise install` once and keep mise activated.
.DEFAULT_GOAL:=help
# scripts/vendor.sh writes this marker after copying every file; its age
# tells make when to copy again.
VENDOR_FILE = src/app/static/vendor/.complete

.PHONY: help
help:
	@echo "Usage: make [command]"
	@echo ""
	@echo "Commands:"
	@echo "  help                Show this help message"
	@echo "  install             Install dependencies and the Git hooks"
	@echo "  vendor              Copy the pinned front-end files into src/app/static/vendor"
	@echo "  delete-node-modules Delete Node Modules"
	@echo "  lint                Lint the code"
	@echo "  format              Format the code"
	@echo "  hooks               Run all Git hooks on every file"
	@echo "  test                Run the tests"
	@echo "  build               Build the sdist and wheel"
	@echo "  line-count          Count lines of code"
	@echo "  clean-cache-files   Clean cache files"
	@echo "  run                 Run the application"


.PHONY: install
install:
	@echo "Installing Python dependencies..."
	uv sync --all-groups
	@echo "Installing the Git hooks..."
	prek install

.PHONY: vendor
vendor:
	npm ci --ignore-scripts
	sh scripts/vendor.sh

$(VENDOR_FILE): package-lock.json scripts/vendor.sh
	$(MAKE) vendor

.PHONY: delete-node-modules
delete-node-modules:
	rm -rf node_modules

.PHONY: lint
lint:
	prek run --all-files
	markdownlint-cli2 --config .config/.markdownlint-cli2.yaml "**/*.md"
	vulture src
	yamllint -c .config/.yamllint.yaml .
	taplo lint

.PHONY: format
# prek exits non-zero when a hook changes files, which is the point here,
# so `-` lets make run every formatter.
format:
	-prek run ruff-format --all-files
	-prek run djlint-reformat-jinja --all-files
	taplo format
	markdown-toc -i README.md --bullets "-"

.PHONY: hooks
hooks:
	prek run --all-files

.PHONY: test
test: $(VENDOR_FILE)
	uv run --group test pytest

.PHONY: build
build: $(VENDOR_FILE)
	uv build

.PHONY: line-count
line-count:
	uvx pygount --format=summary --folders-to-skip=vendor,node_modules .

.PHONY: clean-cache-files
clean-cache-files:
	uvx frenchmaid clean

.PHONY: run
run: $(VENDOR_FILE)
	uv run uvicorn app.main:app --port 8000 --reload
