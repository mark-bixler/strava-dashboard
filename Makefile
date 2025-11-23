.PHONY: help build run stop restart logs shell clean test

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: ## Build the Docker image
	docker-compose build

run: ## Run the container (detached)
	docker-compose up -d

stop: ## Stop the container
	docker-compose down

restart: ## Restart the container
	docker-compose restart

logs: ## View container logs (follow)
	docker-compose logs -f

shell: ## Open a shell in the container
	docker exec -it strava-running-analytics /bin/bash

clean: ## Remove containers, images, and volumes
	docker-compose down -v
	docker rmi strava-dashboard_strava-webapp 2>/dev/null || true

rebuild: ## Rebuild and restart the container
	docker-compose up -d --build

status: ## Show container status
	docker-compose ps

test: ## Test if the app is responding
	@curl -f http://localhost:5000 >/dev/null 2>&1 && echo "✅ App is running!" || echo "❌ App is not responding"

dev: ## Run locally without Docker
	python webapp.py

install: ## Install Python dependencies locally
	pip install -r requirements.txt

backup: ## Backup tokens file
	cp strava_tokens.json strava_tokens.backup.json 2>/dev/null || echo "No tokens file to backup"

restore: ## Restore tokens from backup
	cp strava_tokens.backup.json strava_tokens.json && echo "✅ Tokens restored"

