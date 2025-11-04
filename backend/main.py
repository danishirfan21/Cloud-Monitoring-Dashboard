"""
Cloud Monitoring Dashboard - FastAPI Metrics Collector
Exposes system metrics in Prometheus format
"""

import time
import random
import psutil
import asyncio
from fastapi import FastAPI, Response, Request
from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST
from contextlib import asynccontextmanager
from typing import Dict, List
import logging

# Import alerting module
from alerting import alert_notifier

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus Metrics
cpu_usage = Gauge('system_cpu_usage_percent', 'CPU usage percentage')
memory_usage = Gauge('system_memory_usage_percent', 'Memory usage percentage')
memory_available = Gauge('system_memory_available_bytes', 'Available memory in bytes')
disk_usage = Gauge('system_disk_usage_percent', 'Disk usage percentage', ['mount_point'])

# API Metrics
api_requests_total = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint', 'status'])
api_request_duration = Histogram('api_request_duration_seconds', 'API request duration', ['method', 'endpoint'])
api_error_rate = Counter('api_errors_total', 'Total API errors', ['endpoint', 'error_type'])

# Application Metrics
active_connections = Gauge('active_connections', 'Number of active connections')
request_latency = Histogram('request_latency_seconds', 'Request latency in seconds', ['service'])

# Simulated AWS CloudWatch Metrics
aws_ec2_cpu = Gauge('aws_ec2_cpu_utilization', 'Simulated AWS EC2 CPU utilization', ['instance_id'])
aws_rds_connections = Gauge('aws_rds_database_connections', 'Simulated AWS RDS connections', ['db_instance'])
aws_lambda_duration = Histogram('aws_lambda_duration_milliseconds', 'Simulated AWS Lambda duration', ['function_name'])

# Background task flag
metrics_collection_active = False


async def collect_system_metrics():
    """Background task to continuously collect system metrics"""
    global metrics_collection_active
    metrics_collection_active = True

    logger.info("Starting metrics collection background task")

    while metrics_collection_active:
        try:
            # Real system metrics
            cpu_usage.set(psutil.cpu_percent(interval=1))
            memory = psutil.virtual_memory()
            memory_usage.set(memory.percent)
            memory_available.set(memory.available)

            # Disk usage for all mount points
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_usage.labels(mount_point=partition.mountpoint).set(usage.percent)
                except (PermissionError, OSError):
                    pass

            # Simulate AWS CloudWatch metrics
            # EC2 instances
            for i in range(1, 4):
                instance_id = f"i-0abc123def{i}"
                # Simulate varying CPU loads
                simulated_cpu = random.uniform(20, 85)
                aws_ec2_cpu.labels(instance_id=instance_id).set(simulated_cpu)

            # RDS connections
            for db in ['production-db', 'staging-db']:
                connections = random.randint(10, 100)
                aws_rds_connections.labels(db_instance=db).set(connections)

            # Lambda functions
            for func in ['api-handler', 'data-processor', 'notification-service']:
                duration = random.uniform(100, 1500)
                aws_lambda_duration.labels(function_name=func).observe(duration)

            # Simulate active connections
            active_connections.set(random.randint(5, 50))

            # Simulate request latencies
            for service in ['auth', 'database', 'cache']:
                latency = random.uniform(0.001, 0.5)
                request_latency.labels(service=service).observe(latency)

            logger.debug("Metrics collected successfully")

        except Exception as e:
            logger.error(f"Error collecting metrics: {e}")
            api_error_rate.labels(endpoint='metrics_collector', error_type='collection_error').inc()

        await asyncio.sleep(5)  # Collect metrics every 5 seconds


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for FastAPI app"""
    # Startup
    task = asyncio.create_task(collect_system_metrics())
    logger.info("Application started, metrics collection initiated")

    yield

    # Shutdown
    global metrics_collection_active
    metrics_collection_active = False
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    logger.info("Application shutdown, metrics collection stopped")


# Initialize FastAPI app
app = FastAPI(
    title="Cloud Monitoring Dashboard API",
    description="Metrics collector service for cloud infrastructure monitoring",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Cloud Monitoring Dashboard",
        "status": "running",
        "metrics_endpoint": "/metrics",
        "health_endpoint": "/health"
    }


@app.get("/metrics")
async def metrics():
    """
    Prometheus metrics endpoint
    Exposes all collected metrics in Prometheus format
    """
    start_time = time.time()

    try:
        # Generate Prometheus formatted metrics
        metrics_data = generate_latest()

        # Track this request
        duration = time.time() - start_time
        api_request_duration.labels(method='GET', endpoint='/metrics').observe(duration)
        api_requests_total.labels(method='GET', endpoint='/metrics', status='200').inc()

        return Response(content=metrics_data, media_type=CONTENT_TYPE_LATEST)

    except Exception as e:
        logger.error(f"Error generating metrics: {e}")
        api_error_rate.labels(endpoint='/metrics', error_type='generation_error').inc()
        api_requests_total.labels(method='GET', endpoint='/metrics', status='500').inc()
        return Response(content=str(e), status_code=500)


@app.get("/health")
async def health():
    """Health check endpoint"""
    api_requests_total.labels(method='GET', endpoint='/health', status='200').inc()

    try:
        cpu = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()

        return {
            "status": "healthy",
            "cpu_percent": cpu,
            "memory_percent": memory.percent,
            "metrics_active": metrics_collection_active
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "error": str(e)}


@app.get("/simulate/alert")
async def simulate_alert():
    """
    Simulate an alert condition by temporarily spiking metrics
    Useful for testing alerting rules
    """
    api_requests_total.labels(method='GET', endpoint='/simulate/alert', status='200').inc()

    # Spike CPU metric temporarily
    cpu_usage.set(95.0)

    # Spike error rate
    for _ in range(10):
        api_error_rate.labels(endpoint='simulated', error_type='test_alert').inc()

    logger.warning("Alert simulation triggered - metrics spiked")

    return {
        "status": "alert_simulated",
        "message": "Metrics temporarily spiked to trigger alerts",
        "cpu_set_to": 95.0,
        "errors_generated": 10
    }


@app.get("/aws/cloudwatch")
async def get_aws_metrics():
    """
    Get current simulated AWS CloudWatch metrics
    This endpoint provides a JSON view of AWS metrics (in addition to Prometheus format)
    """
    api_requests_total.labels(method='GET', endpoint='/aws/cloudwatch', status='200').inc()

    return {
        "ec2_instances": [
            {"instance_id": f"i-0abc123def{i}", "cpu_utilization": random.uniform(20, 85)}
            for i in range(1, 4)
        ],
        "rds_databases": [
            {"db_instance": db, "connections": random.randint(10, 100)}
            for db in ['production-db', 'staging-db']
        ],
        "lambda_functions": [
            {"function_name": func, "avg_duration_ms": random.uniform(100, 1500)}
            for func in ['api-handler', 'data-processor', 'notification-service']
        ]
    }


# Webhook Endpoints for Alerting

@app.post("/webhook/alerts")
async def alertmanager_webhook(request: Request):
    """
    Webhook endpoint for Prometheus Alertmanager
    Receives alerts and processes them through notification channels
    """
    try:
        payload = await request.json()
        logger.info("Received webhook from Alertmanager")

        result = await alert_notifier.process_alertmanager_webhook(payload)

        api_requests_total.labels(method='POST', endpoint='/webhook/alerts', status='200').inc()
        return result

    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        api_requests_total.labels(method='POST', endpoint='/webhook/alerts', status='500').inc()
        return {"status": "error", "message": str(e)}


@app.post("/webhook/system-alerts")
async def system_alerts_webhook(request: Request):
    """
    Webhook endpoint for system-specific alerts
    """
    try:
        payload = await request.json()
        logger.info("Received system alert webhook")

        result = await alert_notifier.process_alertmanager_webhook(payload)

        api_requests_total.labels(method='POST', endpoint='/webhook/system-alerts', status='200').inc()
        return result

    except Exception as e:
        logger.error(f"Error processing system alert webhook: {e}")
        api_requests_total.labels(method='POST', endpoint='/webhook/system-alerts', status='500').inc()
        return {"status": "error", "message": str(e)}


@app.post("/webhook/aws-alerts")
async def aws_alerts_webhook(request: Request):
    """
    Webhook endpoint for AWS-specific alerts
    """
    try:
        payload = await request.json()
        logger.info("Received AWS alert webhook")

        result = await alert_notifier.process_alertmanager_webhook(payload)

        api_requests_total.labels(method='POST', endpoint='/webhook/aws-alerts', status='200').inc()
        return result

    except Exception as e:
        logger.error(f"Error processing AWS alert webhook: {e}")
        api_requests_total.labels(method='POST', endpoint='/webhook/aws-alerts', status='500').inc()
        return {"status": "error", "message": str(e)}


@app.get("/alerts/history")
async def get_alert_history(limit: int = 100):
    """
    Get alert history
    """
    api_requests_total.labels(method='GET', endpoint='/alerts/history', status='200').inc()

    return {
        "total": len(alert_notifier.get_alert_history(limit)),
        "alerts": alert_notifier.get_alert_history(limit)
    }


@app.get("/alerts/active")
async def get_active_alerts():
    """
    Get currently firing alerts
    """
    api_requests_total.labels(method='GET', endpoint='/alerts/active', status='200').inc()

    active = alert_notifier.get_active_alerts()
    return {
        "total": len(active),
        "alerts": active
    }


@app.get("/alerts/severity/{severity}")
async def get_alerts_by_severity(severity: str):
    """
    Get alerts filtered by severity (critical, warning, info)
    """
    api_requests_total.labels(method='GET', endpoint=f'/alerts/severity/{severity}', status='200').inc()

    alerts = alert_notifier.get_alerts_by_severity(severity)
    return {
        "severity": severity,
        "total": len(alerts),
        "alerts": alerts
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
