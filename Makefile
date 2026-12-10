#!/usr/bin/env make
# Festival BLIB site. Run `make` for the list of targets.
#
# Hugo runs in a container (Apple container first, then podman), with the same
# version as CI. On CI, or with Hugo installed locally: make test HUGO=hugo

-include /etc/environment

HUGO_VERSION := 0.128.0
CONTAINER_IMAGE := hugomods/hugo:$(HUGO_VERSION)
GIT_REPO = git@github.com:thomaslacour/blib.git
OUT := .test-public

ifeq ($(origin HUGO), undefined)
CONTAINER_ENGINE ?= $(shell command -v container 2>/dev/null || command -v podman 2>/dev/null)
RUN = $(CONTAINER_ENGINE) run --rm -v $(CURDIR):/src -w /src
HUGO = $(RUN) $(CONTAINER_IMAGE) hugo
endif

all: help

.PHONY: help
help:  ##Display this help
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage: make <command>\n\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

.PHONY: setup
setup:  ##Pull the Hugo image and set the git remote
	$(CONTAINER_ENGINE) image pull $(CONTAINER_IMAGE)
	git remote set-url origin $(GIT_REPO)

.PHONY: site
site:  ##Serve the site on http://localhost:1313
	$(RUN) -p 1313:1313 $(CONTAINER_IMAGE) hugo server --renderToMemory --watch --bind 0.0.0.0 --poll 500ms

.PHONY: build
build:  ##Build the site into public/
	$(HUGO) --gc --minify

.PHONY: test
test:  ##Build every scenario of tests/scenarios/ and check the output
	$(HUGO) --quiet -d $(OUT)/real
	python3 tests/check_site.py $(OUT)/real real
	$(HUGO) --quiet --config hugo.toml,tests/scenarios/sample/hugo.toml -d $(OUT)/sample
	python3 tests/check_site.py $(OUT)/sample sample
	$(HUGO) --quiet --config hugo.toml,tests/scenarios/one-day/hugo.toml -d $(OUT)/one-day
	python3 tests/check_site.py $(OUT)/one-day one-day
	@# Wrong data must stop the build with a message naming the file to fix
	@out=$$($(HUGO) --config hugo.toml,tests/scenarios/invalid/hugo.toml -d $(OUT)/invalid 2>&1); \
	if [ $$? -eq 0 ]; then echo "invalid: FAIL, the build should have failed"; exit 1; fi; \
	echo "$$out" | grep -q 'unknown type "concert"' && echo "$$out" | grep -q 'outside the festival' \
	  && echo "invalid: OK" || { echo "invalid: FAIL, unexpected errors:"; echo "$$out"; exit 1; }

.PHONY: favicons
favicons:  ##Make the favicons from static/images/bliby_rond.png (needs Pillow)
	python3 scripts/favicons.py static/images/bliby_rond.png static

.PHONY: clean
clean:  ##Remove build outputs
	rm -rf public $(OUT) resources
