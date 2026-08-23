.PHONY: all install test clean run

all: install

install:
	python3 -m venv .venv
	.venv/bin/pip install -e .
	.venv/bin/pip install -e ".[dev]"

test:
	.venv/bin/pytest -v

run:
	.venv/bin/python -m ascii_cam

clean:
	rm -rf build/ dist/ *.egg-info .pytest_cache .venv __pycache__ ascii_cam/__pycache__ tests/__pycache__