.DEFAULT_GOAL := help
CLASS := logi/faza13_report_full.xml
REPORT ?= $(or $(lastword $(sort $(filter-out out/nmap.xml,$(wildcard out/*.xml)))),$(CLASS))

.PHONY: help up view scanner inventory scan report wordpress lock logs down check test pictures

help: ## this list
	@awk -F ':.*## ' '/^[a-z]+:.*## /{printf "make %-10s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

up: ## targets and the probe in an isolated network, see the warning in the README
	lab/lab.sh up
view: ## the same, with DVWA and Juice Shop on 127.0.0.1
	lab/lab.sh view
scanner: ## Greenbone, joined to the network of the targets (19 images, many gigabytes)
	lab/lab.sh scanner
inventory: ## nmap on all 65535 ports of Metasploitable2, result in out/nmap.xml
	lab/lab.sh inventory
scan: ## Greenbone scan of Metasploitable2, result in out/
	lab/lab.sh scan
report: ## tables and charts of the newest report in out/, without one: of the report of 4 December
	gvmreport summary $(REPORT)
	gvmreport plan $(REPORT) --steps
	gvmreport charts $(REPORT) --out out/charts
wordpress: ## WordPress and MySQL after the review
	lab/lab.sh wordpress
lock: ## writes the present digests of the Greenbone images to lab/greenbone.lock.yaml
	lab/lab.sh lock
logs: ## last lines of gvmd and of the scanner
	lab/lab.sh logs
down: ## stops everything, volumes stay
	lab/lab.sh down

check: ## what can be checked without starting a container
	lab/lab.sh config
	shellcheck lab/lab.sh
	hadolint lab/images/probe/Dockerfile
	hadolint --failure-threshold error docker/*/Dockerfile
test: ## linter and tests of gvmreport
	ruff check .
	pytest -q
pictures: ## all pictures of the README and results.json
	python tools/results.py
	python tools/pictures.py
	python tools/films.py
