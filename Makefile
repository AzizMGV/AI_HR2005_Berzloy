.PHONY: help setup install run test clean docker-build docker-up docker-down evaluate lint format

PYTHON := python3.12
PIP := pip3
DOCKER_COMPOSE := docker-compose
APP_NAME := resume-matcher

help:
	@echo "Resume Matcher - Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

setup:
	@echo "Setting up project..."
	mkdir -p data/uploads data/processed data/cache logs models_cache
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@echo "Setup complete"

install:
	@echo "Installing dependencies..."
	$(PIP) install -r requirements.txt

install-dev:
	@echo "Installing dev dependencies..."
	$(PIP) install -r requirements-dev.txt

run:
	@echo "Starting Gradio app on http://localhost:7860"
	$(PYTHON) -m src.api.gradio_app

run-api:
	@echo "Starting FastAPI on http://localhost:8000"
	uvicorn src.api.fastapi_app:app --reload --host 0.0.0.0 --port 8000

test:
	@echo "Running tests..."
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term

test-quick:
	@echo "Running quick tests..."
	pytest tests/ -v

lint:
	@echo "Running linters..."
	pylint src/
	flake8 src/

format:
	@echo "Formatting code..."
	black src/ tests/
	isort src/ tests/

check: lint test

evaluate:
	@echo "Evaluating model..."
	$(PYTHON) scripts/evaluate_model.py

batch-process:
	@echo "Running batch processing..."
	$(PYTHON) scripts/batch_process.py

docker-build:
	@echo "Building Docker image..."
	$(DOCKER_COMPOSE) build

docker-up:
	@echo "Starting Docker containers..."
	$(DOCKER_COMPOSE) up -d
	@echo "Application running at http://localhost:7860"

docker-down:
	@echo "Stopping Docker containers..."
	$(DOCKER_COMPOSE) down

docker-logs:
	$(DOCKER_COMPOSE) logs -f

clean:
	@echo "Cleaning up..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -rf data/uploads/*
	rm -rf data/cache/*
	@echo "Cleanup complete"

clean-all: clean
	rm -rf models_cache/*
	@echo "Full cleanup complete"
