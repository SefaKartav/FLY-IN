PYTHON := python3
all: run

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install flake8 mypy build

debug:
	$(PYTHON) -m pdb

clean:
	rm -rf __pycache__
	rm -rf .mypy_cache
	rm -rf .pytest_cache

lint-strict:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --strict