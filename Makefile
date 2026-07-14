.PHONY: setup audit reset check

setup:
	./scripts/setup.sh

audit: setup
	python3 scripts/run_audit.py

reset:
	docker compose down -v

check:
	PYTHONPYCACHEPREFIX=.pycache python3 -m py_compile scripts/generate_data.py scripts/run_audit.py scripts/buffer_pool_delta.py
	docker compose config --quiet
