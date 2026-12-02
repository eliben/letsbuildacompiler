.PHONY: check test

check:
	uvx ty@1.0.0 check
	uvx ruff check
	uvx ruff format

test:
	uv run python -m unittest discover -s tests/
