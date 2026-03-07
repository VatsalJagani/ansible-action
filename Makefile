PYTHON ?= $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)
COVERAGE_MIN ?= 80

.PHONY: install lint type test coverage verify update-snapshots verify-snapshots

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e '.[dev]'

lint:
	$(PYTHON) -m ruff check .

type:
	$(PYTHON) -m mypy src

test:
	$(PYTHON) -m pytest -q

coverage:
	mkdir -p junit
	$(PYTHON) -m pytest --cov=src/ansible_action --cov-report=term-missing --cov-report=xml:junit/coverage.xml --cov-fail-under=$(COVERAGE_MIN) --junitxml=junit/test-results.xml -q

verify: lint type coverage

update-snapshots:
	PYTHONPATH=src $(PYTHON) scripts/update_contract_snapshots.py

verify-snapshots:
	PYTHONPATH=src $(PYTHON) scripts/update_contract_snapshots.py
	git diff --exit-code -- tests/contract/action_inputs_snapshot.json tests/contract/action_outputs_snapshot.json
