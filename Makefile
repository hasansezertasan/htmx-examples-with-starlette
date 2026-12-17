# Makefile for project management
# The tools come from .config/mise.toml: run `mise install` once and keep mise activated.
.DEFAULT_GOAL:=help
SOURCE_BASE_PATH = node_modules
TARGET_BASE_PATH = src/app/static/vendor
TEMPLATES_PATH = src/app/templates

.PHONY: help
help:
	@echo "Usage: make [command]"
	@echo ""
	@echo "Commands:"
	@echo "  help                Show this help message"
	@echo "  install             Install dependencies and the Git hooks"
	@echo "  copy-vendor         Copy vendor files from node_modules (run install first)"
	@echo "  delete-vendor       Delete vendor files"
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
	@echo "Installing Node dependencies..."
	npm install
	@echo "Installing the Git hooks..."
	prek install

.PHONY: copy-vendor
copy-vendor:
	@echo "Copying PicoCSS..."
	mkdir -p $(TARGET_BASE_PATH)/picocss
	cp -a $(SOURCE_BASE_PATH)/@picocss/pico/css/. $(TARGET_BASE_PATH)/picocss
	@echo "Copying HTMX..."
	mkdir -p $(TARGET_BASE_PATH)/htmx
	cp -a $(SOURCE_BASE_PATH)/htmx.org/dist/. $(TARGET_BASE_PATH)/htmx
	@echo "Copying hx-take..."
	mkdir -p $(TARGET_BASE_PATH)/hx-take
	cp -a $(SOURCE_BASE_PATH)/hx-take/dist/. $(TARGET_BASE_PATH)/hx-take
	@echo "Copying hyperscript..."
	mkdir -p $(TARGET_BASE_PATH)/hyperscript
	cp -a $(SOURCE_BASE_PATH)/hyperscript.org/dist/. $(TARGET_BASE_PATH)/hyperscript
	@echo "Copying sortablejs..."
	mkdir -p $(TARGET_BASE_PATH)/sortablejs
	cp -a $(SOURCE_BASE_PATH)/sortablejs/. $(TARGET_BASE_PATH)/sortablejs
	@echo "Copying sweetalert2..."
	mkdir -p $(TARGET_BASE_PATH)/sweetalert2
	cp -a $(SOURCE_BASE_PATH)/sweetalert2/dist/. $(TARGET_BASE_PATH)/sweetalert2
	@echo "Copying uikit..."
	mkdir -p $(TARGET_BASE_PATH)/uikit
	cp -a $(SOURCE_BASE_PATH)/uikit/dist/. $(TARGET_BASE_PATH)/uikit

.PHONY: delete-vendor
delete-vendor:
	rm -rf $(TARGET_BASE_PATH)

.PHONY: delete-node-modules
delete-node-modules:
	rm -rf node_modules

.PHONY: lint
lint:
	typos
	markdownlint-cli2 --config .config/.markdownlint-cli2.yaml "**/*.md"
	ruff check --no-fix .
	djlint --lint $(TEMPLATES_PATH)
	vulture src
	yamllint -c .config/.yamllint.yaml .
	taplo lint

.PHONY: format
format:
	ruff format .
	djlint --reformat $(TEMPLATES_PATH)
	taplo format
	markdown-toc -i README.md --bullets "-"

.PHONY: hooks
hooks:
	prek run --all-files

.PHONY: test
test: copy-vendor
	uv run --group test pytest

.PHONY: build
build: copy-vendor
	uv build

.PHONY: line-count
line-count:
	uvx pygount --format=summary --folders-to-skip=vendor,node_modules .

.PHONY: clean-cache-files
clean-cache-files:
	uvx frenchmaid clean

.PHONY: run
run: copy-vendor
	uv run uvicorn app.main:app --port 8000 --reload
