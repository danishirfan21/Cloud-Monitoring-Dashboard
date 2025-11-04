.PHONY: help start stop restart logs clean build test status

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

start: ## Start all services
	@echo "Starting Cloud Monitoring Dashboard..."
	@docker-compose up -d
	@echo "Waiting for services to be ready..."
	@sleep 10
	@echo "Services started successfully!"
	@echo ""
	@echo "Access URLs:"
	@echo "  • Grafana:      http://localhost:3000 (admin/admin)"
	@echo "  • Prometheus:   http://localhost:9090"
	@echo "  • Metrics API:  http://localhost:8000"
	@echo "  • Alertmanager: http://localhost:9093"

stop: ## Stop all services
	@echo "Stopping all services..."
	@docker-compose down

restart: ## Restart all services
	@echo "Restarting all services..."
	@docker-compose restart

logs: ## View logs from all services
	@docker-compose logs -f

logs-api: ## View logs from metrics API only
	@docker-compose logs -f metrics-api

logs-prometheus: ## View logs from Prometheus only
	@docker-compose logs -f prometheus

logs-grafana: ## View logs from Grafana only
	@docker-compose logs -f grafana

build: ## Rebuild all Docker images
	@echo "Rebuilding Docker images..."
	@docker-compose build --no-cache

status: ## Check status of all services
	@echo "Service Status:"
	@docker-compose ps
	@echo ""
	@echo "Health Checks:"
	@curl -sf http://localhost:8000/health && echo "✓ Metrics API: healthy" || echo "✗ Metrics API: down"
	@curl -sf http://localhost:9090/-/healthy && echo "✓ Prometheus: healthy" || echo "✗ Prometheus: down"
	@curl -sf http://localhost:3000/api/health && echo "✓ Grafana: healthy" || echo "✗ Grafana: down"

clean: ## Remove all containers, volumes, and data
	@echo "WARNING: This will remove all containers and volumes!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v; \
		echo "Cleaned successfully!"; \
	fi

test-alert: ## Trigger a test alert
	@echo "Triggering test alert..."
	@curl -s http://localhost:8000/simulate/alert | jq
	@echo ""
	@echo "Check Alertmanager at http://localhost:9093"

test-metrics: ## View current metrics
	@echo "Fetching current metrics..."
	@curl -s http://localhost:8000/metrics | grep -E "system_cpu|system_memory|aws_"

install-deps: ## Install Python dependencies locally
	@pip install -r backend/requirements.txt

dev: ## Run metrics API in development mode
	@cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000

terraform-init: ## Initialize Terraform
	@cd terraform && terraform init

terraform-plan: ## Plan Terraform deployment
	@cd terraform && terraform plan

terraform-apply: ## Apply Terraform configuration
	@cd terraform && terraform apply

terraform-destroy: ## Destroy Terraform infrastructure
	@cd terraform && terraform destroy

setup: ## Initial setup - create .env and start services
	@if [ ! -f .env ]; then \
		echo "Creating .env file from template..."; \
		cp .env.example .env; \
		echo "✓ Created .env file"; \
		echo "⚠ Please edit .env with your SMTP and Slack credentials"; \
	else \
		echo "✓ .env file already exists"; \
	fi
	@$(MAKE) start
