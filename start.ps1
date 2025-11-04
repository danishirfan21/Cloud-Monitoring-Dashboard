# Quick start script for Cloud Monitoring Dashboard (PowerShell)

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Cloud Monitoring Dashboard - Quick Start" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
try {
    $dockerVersion = docker --version
    Write-Host "✓ Docker is installed: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Error: Docker is not installed. Please install Docker Desktop first." -ForegroundColor Red
    exit 1
}

# Check if Docker Compose is available
try {
    $composeVersion = docker-compose --version
    Write-Host "✓ Docker Compose is installed: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Error: Docker Compose is not installed." -ForegroundColor Red
    exit 1
}

# Create .env file if it doesn't exist
if (-Not (Test-Path .env)) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✓ Created .env file (configure email/Slack settings later)" -ForegroundColor Green
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "Starting services..." -ForegroundColor Yellow
Write-Host ""

# Start Docker Compose
docker-compose up -d

Write-Host ""
Write-Host "Waiting for services to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Check service health
Write-Host ""
Write-Host "Checking service health..." -ForegroundColor Yellow

# Check Metrics API
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 5
    Write-Host "✓ Metrics API is healthy" -ForegroundColor Green
} catch {
    Write-Host "✗ Metrics API is not responding" -ForegroundColor Red
}

# Check Prometheus
try {
    $response = Invoke-WebRequest -Uri "http://localhost:9090/-/healthy" -UseBasicParsing -TimeoutSec 5
    Write-Host "✓ Prometheus is healthy" -ForegroundColor Green
} catch {
    Write-Host "✗ Prometheus is not responding" -ForegroundColor Red
}

# Check Grafana
try {
    $response = Invoke-WebRequest -Uri "http://localhost:3000/api/health" -UseBasicParsing -TimeoutSec 5
    Write-Host "✓ Grafana is healthy" -ForegroundColor Green
} catch {
    Write-Host "✗ Grafana is not responding" -ForegroundColor Red
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access the dashboards:" -ForegroundColor Yellow
Write-Host "  • Grafana:       http://localhost:3000" -ForegroundColor White
Write-Host "    Username: admin" -ForegroundColor Gray
Write-Host "    Password: admin" -ForegroundColor Gray
Write-Host ""
Write-Host "  • Prometheus:    http://localhost:9090" -ForegroundColor White
Write-Host "  • Metrics API:   http://localhost:8000" -ForegroundColor White
Write-Host "  • Alertmanager:  http://localhost:9093" -ForegroundColor White
Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Yellow
Write-Host "  • View logs:        docker-compose logs -f" -ForegroundColor Gray
Write-Host "  • Stop services:    docker-compose down" -ForegroundColor Gray
Write-Host "  • Restart:          docker-compose restart" -ForegroundColor Gray
Write-Host "  • Test alerts:      curl http://localhost:8000/simulate/alert" -ForegroundColor Gray
Write-Host ""
Write-Host "For more information, see README.md" -ForegroundColor Yellow
Write-Host "=========================================" -ForegroundColor Cyan
