.PHONY: help build up down restart logs ps clean backup restore test health migrate

# Default target
.DEFAULT_GOAL := help

# Docker compose command
DOCKER_COMPOSE := docker-compose
ENV_FILE := .env

help: ## Show this help message
	@echo "Visa Assistant Bot - Docker Commands"
	@echo ""
	@echo "Usage: make [target]"
	@echo ""
	@echo "Available targets:"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## Build all Docker images
	$(DOCKER_COMPOSE) build --no-cache

up: ## Start all services
	$(DOCKER_COMPOSE) up -d

down: ## Stop all services
	$(DOCKER_COMPOSE) down

restart: ## Restart all services
	$(DOCKER_COMPOSE) restart

logs: ## View logs from all services
	$(DOCKER_COMPOSE) logs -f

logs-bot: ## View Telegram bot logs
	$(DOCKER_COMPOSE) logs -f telegram-bot

logs-api: ## View eVisa API logs
	$(DOCKER_COMPOSE) logs -f evisa-api

logs-scheduler: ## View scheduler logs
	$(DOCKER_COMPOSE) logs -f scheduler

ps: ## Show running containers
	$(DOCKER_COMPOSE) ps

clean: ## Stop and remove containers, networks, volumes
	$(DOCKER_COMPOSE) down -v --remove-orphans

clean-all: ## Clean everything including images
	$(DOCKER_COMPOSE) down -v --rmi all --remove-orphans

health: ## Check health of all services
	@echo "Checking service health..."
	@$(DOCKER_COMPOSE) ps
	@echo ""
	@echo "PostgreSQL:"
	@$(DOCKER_COMPOSE) exec -T postgres pg_isready -U visabot || echo "❌ PostgreSQL not ready"
	@echo ""
	@echo "Redis:"
	@$(DOCKER_COMPOSE) exec -T redis redis-cli ping || echo "❌ Redis not ready"
	@echo ""
	@echo "eVisa API:"
	@curl -s http://localhost:8000/health/ready || echo "❌ API not ready"

backup: ## Backup PostgreSQL database
	@mkdir -p backups
	@echo "Creating backup..."
	@$(DOCKER_COMPOSE) exec -T postgres pg_dump -U visabot visabot > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Backup created in backups/"

restore: ## Restore PostgreSQL database (usage: make restore FILE=backup.sql)
	@if [ -z "$(FILE)" ]; then echo "Error: FILE not specified. Usage: make restore FILE=backup.sql"; exit 1; fi
	@echo "Restoring from $(FILE)..."
	@cat $(FILE) | $(DOCKER_COMPOSE) exec -T postgres psql -U visabot visabot
	@echo "Restore complete"

migrate: ## Run database migrations
	$(DOCKER_COMPOSE) exec telegram-bot alembic upgrade head

migrate-rollback: ## Rollback last database migration
	$(DOCKER_COMPOSE) exec telegram-bot alembic downgrade -1

migrate-history: ## Show migration history
	$(DOCKER_COMPOSE) exec telegram-bot alembic history

test: ## Run tests
	$(DOCKER_COMPOSE) exec telegram-bot python -m pytest tests/

shell-bot: ## Open shell in telegram-bot container
	$(DOCKER_COMPOSE) exec telegram-bot /bin/bash

shell-db: ## Open PostgreSQL shell
	$(DOCKER_COMPOSE) exec postgres psql -U visabot visabot

shell-redis: ## Open Redis shell
	$(DOCKER_COMPOSE) exec redis redis-cli

stats: ## Show container resource usage
	docker stats --no-stream

prune: ## Remove unused Docker resources
	docker system prune -f

dev: ## Start in development mode with logs
	$(DOCKER_COMPOSE) up --build

prod: ## Start in production mode (detached)
	$(DOCKER_COMPOSE) up -d --build

stop-bot: ## Stop only the Telegram bot
	$(DOCKER_COMPOSE) stop telegram-bot

start-bot: ## Start only the Telegram bot
	$(DOCKER_COMPOSE) start telegram-bot

restart-bot: ## Restart only the Telegram bot
	$(DOCKER_COMPOSE) restart telegram-bot

update: ## Pull latest code and restart services
	git pull
	$(DOCKER_COMPOSE) build --no-cache
	$(DOCKER_COMPOSE) up -d
	$(DOCKER_COMPOSE) exec telegram-bot alembic upgrade head
	@echo "Update complete!"
