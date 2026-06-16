# Lệnh phát triển. Trên Windows: dùng `python -m` trực tiếp nếu không có make.
.PHONY: install dev test lint fmt type api clean

install:
	python -m pip install -e .

dev:
	python -m pip install -e ".[dev,api]"

test:
	python -m pytest

lint:
	python -m ruff check src tests

fmt:
	python -m ruff format src tests
	python -m ruff check --fix src tests

type:
	python -m mypy

api:
	python -m uvicorn solar_core.api.app:app --reload

clean:
	python -c "import shutil,glob,os; [shutil.rmtree(p,ignore_errors=True) for p in glob.glob('**/__pycache__',recursive=True)+['.pytest_cache','.mypy_cache','.ruff_cache']]"
