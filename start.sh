#!/bin/bash
# Quick start script for Cloud Monitoring Dashboard

set -e

echo "========================================="
echo "Cloud Monitoring Dashboard - Quick Start"
echo "========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ Created .env file (configure email/Slack settings later)"
else
    echo "✓ .env file already exists"
fi

echo ""
echo "Starting services..."
echo ""

# Start Docker Compose
docker-compose up -d

echo ""
echo "Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "Checking service health..."

# Check Metrics API
if curl -f http://localhost:8000/health &> /dev/null; then
    echo "✓ Metrics API is healthy"
else
    echo "✗ Metrics API is not responding"
fi

# Check Prometheus
if curl -f http://localhost:9090/-/healthy &> /dev/null; then
    echo "✓ Prometheus is healthy"
else
    echo "✗ Prometheus is not responding"
fi

# Check Grafana
if curl -f http://localhost:3000/api/health &> /dev/null; then
    echo "✓ Grafana is healthy"
else
    echo "✗ Grafana is not responding"
fi

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Access the dashboards:"
echo "  • Grafana:       http://localhost:3000"
echo "    Username: admin"
echo "    Password: admin"
echo ""
echo "  • Prometheus:    http://localhost:9090"
echo "  • Metrics API:   http://localhost:8000"
echo "  • Alertmanager:  http://localhost:9093"
echo ""
echo "Useful commands:"
echo "  • View logs:        docker-compose logs -f"
echo "  • Stop services:    docker-compose down"
echo "  • Restart:          docker-compose restart"
echo "  • Test alerts:      curl http://localhost:8000/simulate/alert"
echo ""
echo "For more information, see README.md"
echo "========================================="
