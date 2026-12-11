.PHONY: ingest run test
ingest:
	python -m a13.ingest
run:
	python -m a13.pipeline
test:
	python -m pytest -q tests
