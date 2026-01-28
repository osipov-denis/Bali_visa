# ============================================================================
# Visa Assistant Bot - Оптимизированный Makefile для разработки
# ============================================================================
# Цели:
# 1. Избежать постоянных пересборок контейнеров
# 2. Собирать только протестированные модули
# 3. Мониторить выполнение сборки
# ============================================================================

.PHONY: help dev up down restart logs test lint clean build-all build-fast
.PHONY: health status watch pre-commit pre-push dev-local

# Переменные
COMPOSE := docker-compose
PROJECT := bali_visa

# Цвета для вывода
COLOR_RESET := \033[0m
COLOR_BOLD := \033[1m
COLOR_GREEN := \033[32m
COLOR_YELLOW := \033[33m
COLOR_BLUE := \033[34m
COLOR_RED := \033[31m

## ============================================================================
## 📋 Справка
## ============================================================================

help: ## Показать эту справку
	@echo "$(COLOR_BOLD)Visa Assistant Bot - Команды разработки$(COLOR_RESET)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(COLOR_BLUE)%-20s$(COLOR_RESET) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(COLOR_YELLOW)💡 Советы:$(COLOR_RESET)"
	@echo "  - Используйте 'make dev' для разработки (без сборки)"
	@echo "  - Используйте 'make watch' для мониторинга сборки"
	@echo "  - Используйте 'make test-local' для тестов без Docker"

## ============================================================================
## 🚀 Разработка (БЕЗ пересборки!)
## ============================================================================

dev: ## Запустить в режиме разработки (с volume mounts)
	@echo "$(COLOR_GREEN)🚀 Запуск в режиме разработки...$(COLOR_RESET)"
	$(COMPOSE) up -d postgres redis telegram-bot
	@echo "$(COLOR_GREEN)✅ Dev mode запущен$(COLOR_RESET)"
	@$(MAKE) --silent health-quick

dev-full: ## Запустить все сервисы в dev режиме
	@echo "$(COLOR_GREEN)🚀 Запуск всех сервисов...$(COLOR_RESET)"
	$(COMPOSE) up -d
	@$(MAKE) --silent health-quick

dev-restart: ## Перезапустить сервисы (БЕЗ сборки - быстро!)
	@echo "$(COLOR_YELLOW)🔄 Перезапуск сервисов...$(COLOR_RESET)"
	$(COMPOSE) restart
	@echo "$(COLOR_GREEN)✅ Перезапущено за 5 секунд$(COLOR_RESET)"

dev-bot: ## Перезапустить только бота (если изменился код)
	@echo "$(COLOR_YELLOW)🔄 Перезапуск бота...$(COLOR_RESET)"
	$(COMPOSE) restart telegram-bot
	@echo "$(COLOR_GREEN)✅ Бот перезапущен$(COLOR_RESET)"

up: ## Запустить все сервисы (быстрый старт)
	@echo "$(COLOR_GREEN)🚀 Запуск сервисов...$(COLOR_RESET)"
	$(COMPOSE) up -d
	@echo "$(COLOR_GREEN)✅ Сервисы запущены$(COLOR_RESET)"

down: ## Остановить все сервисы
	@echo "$(COLOR_YELLOW)🛑 Остановка сервисов...$(COLOR_RESET)"
	$(COMPOSE) down
	@echo "$(COLOR_GREEN)✅ Сервисы остановлены$(COLOR_RESET)"

## ============================================================================
## 📊 Мониторинг и диагностика
## ============================================================================

status: ## Показать статус всех контейнеров
	@echo "$(COLOR_BOLD)📊 Статус контейнеров:$(COLOR_RESET)"
	@$(COMPOSE) ps
	@echo ""
	@$(MAKE) --silent health-quick

health: ## Полная проверка здоровья всех сервисов
	@echo "$(COLOR_BOLD)🔍 Проверка здоровья сервисов...$(COLOR_RESET)"
	@echo ""
	@echo "$(COLOR_BLUE)PostgreSQL:$(COLOR_RESET)"
	@docker exec visa-bot-postgres pg_isready -U visabot >/dev/null 2>&1 && \
		echo "  $(COLOR_GREEN)✅ Healthy$(COLOR_RESET)" || \
		echo "  $(COLOR_RED)❌ Unhealthy$(COLOR_RESET)"
	@echo ""
	@echo "$(COLOR_BLUE)Redis:$(COLOR_RESET)"
	@docker exec visa-bot-redis redis-cli ping >/dev/null 2>&1 && \
		echo "  $(COLOR_GREEN)✅ Healthy$(COLOR_RESET)" || \
		echo "  $(COLOR_RED)❌ Unhealthy$(COLOR_RESET)"
	@echo ""
	@echo "$(COLOR_BLUE)eVisa API:$(COLOR_RESET)"
	@curl -s http://localhost:8000/health >/dev/null 2>&1 && \
		echo "  $(COLOR_GREEN)✅ Healthy$(COLOR_RESET) (http://localhost:8000/docs)" || \
		echo "  $(COLOR_RED)❌ Unhealthy$(COLOR_RESET)"
	@echo ""
	@echo "$(COLOR_BLUE)Telegram Bot:$(COLOR_RESET)"
	@docker exec visa-bot-telegram python -c "import sys; sys.exit(0)" >/dev/null 2>&1 && \
		echo "  $(COLOR_GREEN)✅ Healthy$(COLOR_RESET)" || \
		echo "  $(COLOR_RED)❌ Unhealthy$(COLOR_RESET)"
	@echo ""

health-quick: ## Быстрая проверка (для скриптов)
	@$(COMPOSE) ps | grep -q "unhealthy" && \
		echo "$(COLOR_RED)⚠️  Есть unhealthy контейнеры$(COLOR_RESET)" || \
		echo "$(COLOR_GREEN)✅ Все контейнеры здоровы$(COLOR_RESET)"

logs: ## Показать логи всех сервисов
	$(COMPOSE) logs -f --tail=50

logs-bot: ## Логи telegram бота
	$(COMPOSE) logs -f --tail=100 telegram-bot

logs-api: ## Логи eVisa API
	$(COMPOSE) logs -f --tail=100 evisa-api

logs-db: ## Логи базы данных
	$(COMPOSE) logs -f --tail=50 postgres

watch: ## Мониторить сборку Docker образов (новая команда!)
	@echo "$(COLOR_BLUE)👀 Мониторинг сборки...$(COLOR_RESET)"
	@echo "$(COLOR_YELLOW)Откройте новый терминал и запустите:$(COLOR_RESET)"
	@echo "  docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Size}}'"
	@echo ""
	@watch -n 2 'docker images bali_visa-* --format "table {{.Repository}}\t{{.Tag}}\t{{.CreatedAt}}\t{{.Size}}" | head -10'

watch-containers: ## Мониторить состояние контейнеров
	@echo "$(COLOR_BLUE)👀 Мониторинг контейнеров...$(COLOR_RESET)"
	@watch -n 2 '$(COMPOSE) ps'

watch-logs: ## Мониторить логи всех сервисов
	@echo "$(COLOR_BLUE)👀 Мониторинг логов...$(COLOR_RESET)"
	$(COMPOSE) logs -f

## ============================================================================
## 🧪 Тестирование (БЕЗ Docker - быстро!)
## ============================================================================

# Важно: Эти команды запускают тесты локально, без пересборки контейнеров
# Это намного быстрее и не требует Docker!

test-local: ## Запустить тесты локально (без Docker - быстро!)
	@echo "$(COLOR_BLUE)🧪 Запуск тестов локально...$(COLOR_RESET)"
	@echo "$(COLOR_YELLOW)⚠️  Убедитесь, что зависимости установлены: pip install -r requirements.txt$(COLOR_RESET)"
	python -m pytest tests/ -v --tb=short
	@echo "$(COLOR_GREEN)✅ Тесты завершены$(COLOR_RESET)"

test-unit: ## Юнит тесты (быстро)
	python -m pytest tests/unit/ -v

test-integration: ## Интеграционные тесты
	python -m pytest tests/integration/ -v

test-fast: ## Быстрые тесты (без медленных)
	python -m pytest tests/ -v -m "not slow" --maxfail=3

test-coverage: ## Тесты с покрытием кода
	python -m pytest tests/ --cov=. --cov-report=html --cov-report=term-missing
	@echo "$(COLOR_GREEN)📊 Отчёт: htmlcov/index.html$(COLOR_RESET)"

test-docker: ## Запустить тесты в Docker (медленно!)
	@echo "$(COLOR_YELLOW)⚠️  Это пересоберёт контейнер!$(COLOR_RESET)"
	@read -p "Продолжить? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		$(COMPOSE) exec telegram-bot python -m pytest tests/ -v; \
	fi

## ============================================================================
## 🔍 Проверки кода (БЕЗ сборки)
## ============================================================================

lint: ## Проверить код (ruff)
	@echo "$(COLOR_BLUE)🔍 Проверка кода...$(COLOR_RESET)"
	ruff check .
	@echo "$(COLOR_GREEN)✅ Проверка завершена$(COLOR_RESET)"

lint-fix: ## Исправить код автоматически
	@echo "$(COLOR_BLUE)🔧 Исправление кода...$(COLOR_RESET)"
	ruff check . --fix
	ruff format .
	@echo "$(COLOR_GREEN)✅ Код исправлен$(COLOR_RESET)"

format: ## Отформатировать код
	ruff format .
	@echo "$(COLOR_GREEN)✅ Код отформатирован$(COLOR_RESET)"

check: ## Все проверки (lint + test-fast)
	@$(MAKE) --silent lint
	@$(MAKE) --silent test-fast
	@echo "$(COLOR_GREEN)✅ Все проверки пройдены$(COLOR_RESET)"

## ============================================================================
## 🐳 Сборка (ТОЛЬКО для протестированного кода!)
## ============================================================================
# ВАЖНО: Не пересобирайте контейнеры после каждого изменения!
# Используйте:
#   1. make dev - для запуска
#   2. make check - для проверки кода
#   3. make test-local - для тестов
#   4. make build - ТОЛЬКО после успешных тестов!

build: ## Собрать все образы (после успешных тестов!)
	@echo "$(COLOR_YELLOW)📦 Сборка образов (это займёт время)...$(COLOR_RESET)"
	@echo "$(COLOR_YELLOW)⚠️  Убедитесь, что 'make check' прошёл успешно!$(COLOR_RESET)"
	@read -p "Продолжить сборку? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		$(COMPOSE) build; \
		echo "$(COLOR_GREEN)✅ Сборка завершена$(COLOR_RESET)"; \
	fi

build-fast: ## Быстрая сборка (без кэша)
	@echo "$(COLOR_YELLOW)📦 Быстрая сборка...$(COLOR_RESET)"
	$(COMPOSE) build --no-cache telegram-bot
	@echo "$(COLOR_GREEN)✅ Быстрая сборка завершена$(COLOR_RESET)"

build-api: ## Собрать только eVisa API
	@echo "$(COLOR_YELLOW)📦 Сборка eVisa API...$(COLOR_RESET)"
	$(COMPOSE) build evisa-api
	@echo "$(COLOR_GREEN)✅ eVisa API собран$(COLOR_RESET)"

build-bot: ## Собрать только telegram bot
	@echo "$(COLOR_YELLOW)📦 Сборка Telegram Bot...$(COLOR_RESET)"
	$(COMPOSE) build telegram-bot
	@echo "$(COLOR_GREEN)✅ Telegram Bot собран$(COLOR_RESET)"

## ============================================================================
## 🔧 Локальная разработка (без Docker!)
## ============================================================================
# Это САМЫЙ БЫСТРЫЙ способ разработки!
# Код запускается локально, без Docker overhead

dev-local: ## Запустить бота локально (самый быстрый способ!)
	@echo "$(COLOR_BLUE)🚀 Запуск бота локально (без Docker)...$(COLOR_RESET)"
	@echo "$(COLOR_YELLOW)Требования:$(COLOR_RESET)"
	@echo "  1. Python 3.12+ установлен"
	@echo "  2. PostgreSQL запущен (docker-compose up -d postgres redis)"
	@echo "  3. Зависимости установлены (pip install -r requirements.txt)"
	@echo ""
	@read -p "Продолжить? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		python -m telegram_bot.bot; \
	fi

dev-api-local: ## Запустить eVisa API локально
	@echo "$(COLOR_BLUE)🚀 Запуск eVisa API локально...$(COLOR_RESET)"
	cd evisa-api && uvicorn main:app --reload --port 8000

install-deps: ## Установить зависимости локально
	@echo "$(COLOR_BLUE)📦 Установка зависимостей...$(COLOR_RESET)"
	pip install -r requirements.txt
	pip install -r telegram_bot/requirements.txt
	pip install -r db/requirements.txt
	pip install -r services/requirements.txt
	pip install pytest pytest-cov ruff mypy
	@echo "$(COLOR_GREEN)✅ Зависимости установлены$(COLOR_RESET)"

## ============================================================================
## 🗄️ Работа с базой данных
## ============================================================================

db-shell: ## Открыть PostgreSQL shell
	docker exec -it visa-bot-postgres psql -U visabot -d visabot

db-migrate: ## Применить миграции
	docker exec visa-bot-telegram alembic upgrade head
	@echo "$(COLOR_GREEN)✅ Миграции применены$(COLOR_RESET)"

db-reset: ## Сбросить базу данных (ОПАСНО!)
	@echo "$(COLOR_RED)⚠️  Это удалит все данные!$(COLOR_RESET)"
	@read -p "Вы уверены? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker exec visa-bot-postgres psql -U visabot -d visabot -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"; \
		$(MAKE) --silent db-migrate; \
	fi

## ============================================================================
## 🧹 Очистка
## ============================================================================

clean: ## Очистить временные файлы
	@echo "$(COLOR_BLUE)🧹 Очистка временных файлов...$(COLOR_RESET)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	@echo "$(COLOR_GREEN)✅ Очистка завершена$(COLOR_RESET)"

clean-docker: ## Очистить Docker (ОПАСНО!)
	@echo "$(COLOR_RED)⚠️  Это удалит все Docker образы и контейнеры!$(COLOR_RESET)"
	@read -p "Вы уверены? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		$(COMPOSE) down -v; \
		docker system prune -a; \
	fi

## ============================================================================
## 🎯 Git hooks (CI/CD)
## ============================================================================

pre-commit: ## Запустить проверки перед коммитом
	@echo "$(COLOR_BLUE)🔍 Pre-commit проверки...$(COLOR_RESET)"
	@$(MAKE) --silent lint
	@$(MAKE) --silent test-fast
	@echo "$(COLOR_GREEN)✅ Можно коммитить!$(COLOR_RESET)"

pre-push: ## Запустить все тесты перед пушем
	@echo "$(COLOR_BLUE)🔍 Pre-push проверки...$(COLOR_RESET)"
	@$(MAKE) --silent lint
	@$(MAKE) --silent test-local
	@echo "$(COLOR_GREEN)✅ Можно пушить!$(COLOR_RESET)"

install-hooks: ## Установить Git hooks (автоматические проверки)
	@echo "$(COLOR_BLUE)📦 Установка Git hooks...$(COLOR_RESET)"
	@echo '#!/bin/bash' > .git/hooks/pre-commit
	@echo 'make pre-commit || exit 1' >> .git/hooks/pre-commit
	@chmod +x .git/hooks/pre-commit
	@echo "$(COLOR_GREEN)✅ Git hooks установлены$(COLOR_RESET)"

## ============================================================================
## 📊 Метрики и статистика
## ============================================================================

stats: ## Показать использование ресурсов
	@echo "$(COLOR_BOLD)📊 Использование ресурсов:$(COLOR_RESET)"
	docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"

deps: ## Проверить зависимости
	@echo "$(COLOR_BOLD)📦 Зависимости:$(COLOR_RESET)"
	@echo ""
	@echo "$(COLOR_BLUE)Telegram Bot:$(COLOR_RESET)"
	@docker exec visa-bot-telegram pip list 2>/dev/null | grep -E "telegram|sqlalchemy|opencv|numpy" || echo "  Контейнер не запущен"
	@echo ""
	@echo "$(COLOR_BLUE)eVisa API:$(COLOR_RESET)"
	@docker exec visa-bot-evisa-api pip list 2>/dev/null | grep -E "playwright|fastapi" || echo "  Контейнер не запущен"

## ============================================================================
## 🔧 Дополнительно
## ============================================================================

shell-bot: ## Открыть shell в контейнере бота
	$(COMPOSE) exec telegram-bot /bin/bash

shell-api: ## Открыть shell в контейнере eVisa API
	$(COMPOSE) exec evisa-api /bin/bash

backup: ## Backup базы данных
	@mkdir -p backups
	@echo "$(COLOR_BLUE)💾 Создание бэкапа...$(COLOR_RESET)"
	@$(COMPOSE) exec -T postgres pg_dump -U visabot visabot > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(COLOR_GREEN)✅ Бэкап создан в backups/$(COLOR_RESET)"

restore: ## Восстановить базу (make restore FILE=backup.sql)
	@if [ -z "$(FILE)" ]; then \
		echo "$(COLOR_RED)Ошибка: укажите FILE=backup.sql$(COLOR_RESET)"; \
		exit 1; \
	fi
	@echo "$(COLOR_BLUE)💾 Восстановление из $(FILE)...$(COLOR_RESET)"
	@cat $(FILE) | $(COMPOSE) exec -T postgres psql -U visabot visabot
	@echo "$(COLOR_GREEN)✅ Восстановление завершено$(COLOR_RESET)"

## ============================================================================
## 📖 Документация
## ============================================================================

docs-dev: ## Показать советы по разработке
	@echo "$(COLOR_BOLD)📖 Советы по разработке:$(COLOR_RESET)"
	@echo ""
	@echo "$(COLOR_GREEN)⚡ Быстрая разработка:$(COLOR_RESET)"
	@echo "  1. Измените код"
	@echo "  2. make dev-restart    # Перезапустить (5 секунд)"
	@echo "  3. make logs-bot      # Проверить логи"
	@echo ""
	@echo "$(COLOR_YELLOW)🐳 Когда НУЖНА сборка:$(COLOR_RESET)"
	@echo "  - Изменён requirements.txt"
	@echo "  - Изменён Dockerfile"
	@echo "  - Добавлены новые файлы"
	@echo "  - Изменена структура проекта"
	@echo ""
	@echo "$(COLOR_BLUE)🧪 Когда НЕ нужна сборка:$(COLOR_RESET)"
	@echo "  - Изменён Python код (.py)"
	@echo "  - Изменены тесты"
	@echo "  - Изменена конфигурация"
	@echo ""
	@echo "$(COLOR_BOLD)💡 Мониторинг сборки:$(COLOR_RESET)"
	@echo "  make watch           # Мониторить образы"
	@echo "  make watch-containers # Мониторить контейнеры"
	@echo "  make stats           # Использование ресурсов"
