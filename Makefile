.PHONY: test unit_test perf_test coverage lint doc

test:
	python -m pytest -q

unit_test:
	python -m pytest -m "not perf" -q

perf_test:
	python -m pytest -m perf -q -s

coverage:
	coverage run -m pytest
	coverage report -m

lint:
	ruff check .

doc:
	pdoc3 --html --output-dir docs --force triangulator
