.PHONY: help install build up down test test-cov lint shell logs clean format coverage-report coverage-html

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies using Poetry
	docker compose run --rm mcp-server poetry install --with dev

build: ## Build Docker containers
	docker compose build

up: ## Start containers
	docker compose up -d

down: ## Stop containers
	docker compose down

test: ## Run tests
	docker compose run --rm mcp-server poetry run pytest

test-cov: ## Run tests with coverage
	docker compose run --rm mcp-server poetry run pytest --cov=src/mcp_server --cov-report=term-missing --cov-report=xml:coverage.xml

coverage-report: ## Run tests and show coverage report (fails if below 80%)
	docker compose run --rm mcp-server poetry run pytest --cov=src/mcp_server --cov-report=term-missing --cov-fail-under=80

coverage-html: ## Generate HTML coverage report
	docker compose run --rm mcp-server poetry run pytest --cov=src/mcp_server --cov-report=html:htmlcov
	@echo "HTML coverage report generated in htmlcov/"

lint: ## Run linting (black and isort checks)
	docker compose run --rm mcp-server poetry run black --check .
	docker compose run --rm mcp-server poetry run isort --check-only .

format: ## Format code (black and isort)
	docker compose run --rm mcp-server poetry run black .
	docker compose run --rm mcp-server poetry run isort .

shell: ## Open shell in container
	docker compose run --rm mcp-server /bin/bash

logs: ## View container logs
	docker compose logs -f mcp-server

clean: ## Clean up containers, volumes, and images
	docker compose down -v --rmi local

fetch-openapi-spec: ## Fetch latest OpenAPI spec from KanoParty
	docker compose run --rm mcp-server ./scripts/fetch-openapi-spec.sh

generate-client: ## Generate Python client from OpenAPI spec
	docker compose run --rm mcp-server ./scripts/generate-client.sh

update-openapi: fetch-openapi-spec generate-client ## Fetch spec and generate client

