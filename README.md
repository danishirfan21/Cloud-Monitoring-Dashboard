# Cloud Monitoring and Alerting Dashboard

A comprehensive monitoring solution that visualizes system metrics using **Grafana**, **Prometheus**, and **AWS CloudWatch** (with simulated data). The system includes real-time metrics collection, customizable dashboards, and intelligent alerting with multi-channel notifications.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                           │
│                                                                 │
│  ┌─────────────────┐          ┌────────────────────┐          │
│  │  Grafana         │          │  Prometheus UI     │          │
│  │  Dashboards      │◄─────────┤  (Port 9090)       │          │
│  │  (Port 3000)     │          └────────────────────┘          │
│  └─────────────────┘                                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Monitoring Backend                           │
│                                                                 │
│  ┌──────────────┐      ┌────────────────┐    ┌──────────────┐ │
│  │ Prometheus   │◄─────┤  Alertmanager  │───►│ Notification │ │
│  │   Server     │      │  (Port 9093)   │    │   Channels   │ │
│  └──────────────┘      └────────────────┘    └──────────────┘ │
│         │                                            │          │
│         │ scrapes                                    │          │
│         ▼                                            ▼          │
│  ┌──────────────────────────────────────┐   ┌───────────────┐ │
│  │  FastAPI Metrics Collector           │   │  Slack        │ │
│  │  - System metrics (CPU, Memory)      │   │  Email        │ │
│  │  - API performance metrics           │   │  Webhooks     │ │
│  │  - AWS CloudWatch simulation         │   └───────────────┘ │
│  │  - Prometheus exporter (/metrics)    │                     │
│  │  (Port 8000)                         │                     │
│  └──────────────────────────────────────┘                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AWS Infrastructure (Optional)                │
│                                                                 │
│  ┌──────────┐    ┌─────────────┐    ┌──────────────┐          │
│  │ EC2      │    │ CloudWatch  │    │ RDS          │          │
│  │ Instances│    │ Alarms      │    │ Databases    │          │
│  └──────────┘    └─────────────┘    └──────────────┘          │
│                                                                 │
│  Provisioned via Terraform                                     │
└─────────────────────────────────────────────────────────────────┘
```

## Features

### Metrics Collection
- **System Metrics**: CPU usage, memory utilization, disk usage
- **API Performance**: Request rates, response times, error rates
- **AWS CloudWatch Simulation**: EC2 CPU, RDS connections, Lambda duration
- **Custom Metrics**: Active connections, request latency by service

### Visualization
- **System Metrics Dashboard**: Real-time CPU, memory, and disk monitoring
- **API Performance Dashboard**: Request rates, latency percentiles, error tracking
- **AWS CloudWatch Dashboard**: Simulated AWS resource monitoring
- Auto-refreshing dashboards with customizable time ranges

### Alerting
- **Multi-level Alerts**: Critical, Warning, and Info severity levels
- **Comprehensive Rules**: CPU, memory, disk, API errors, AWS resources
- **Notification Channels**:
  - Email notifications (SMTP)
  - Slack webhooks
  - Custom webhook integrations
- **Alert History**: Track and query past alerts via API

### Infrastructure as Code
- **Terraform**: Provision AWS VPC, EC2, IAM, CloudWatch, SNS
- **Docker Compose**: Local development and testing environment
- **Automated Setup**: One-command deployment

## Quick Start

### Prerequisites

- **Docker** and **Docker Compose** (v3.8+)
- **Python** 3.11+ (for local development)
- **Terraform** 1.0+ (for AWS deployment)
- **Git**

### Local Setup (Docker)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd cloud-monitoring-dashboard
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your SMTP and Slack credentials (optional)
   ```

3. **Start all services**
   ```bash
   docker-compose up -d
   ```

4. **Access the dashboards**
   - **Grafana**: http://localhost:3000 (admin/admin)
   - **Prometheus**: http://localhost:9090
   - **Metrics API**: http://localhost:8000
   - **Alertmanager**: http://localhost:9093

5. **View pre-configured dashboards**
   - System Metrics Dashboard
   - API Performance Dashboard
   - AWS CloudWatch Dashboard

### First-Time Setup

After starting the services:

1. **Login to Grafana** at http://localhost:3000
   - Username: `admin`
   - Password: `admin` (you'll be prompted to change this)

2. **Verify datasource**
   - Go to Configuration → Data Sources
   - Prometheus should already be configured

3. **Open dashboards**
   - Navigate to Dashboards → Browse
   - You should see 3 pre-configured dashboards

4. **Test alerting**
   ```bash
   curl http://localhost:8000/simulate/alert
   ```
   This will spike metrics to trigger alerts

## Project Structure

```
cloud-monitoring-dashboard/
├── backend/                      # FastAPI metrics collector
│   ├── main.py                   # Main application
│   ├── alerting.py               # Alert notification logic
│   ├── requirements.txt          # Python dependencies
│   └── Dockerfile                # Container image
├── grafana/                      # Grafana configuration
│   ├── provisioning/
│   │   ├── datasources/          # Prometheus datasource config
│   │   └── dashboards/           # Dashboard provisioning
│   └── dashboards/               # Dashboard JSON files
│       ├── system-metrics.json
│       ├── api-performance.json
│       └── aws-cloudwatch.json
├── prometheus/                   # Prometheus configuration
│   ├── prometheus.yml            # Main config with scrape targets
│   ├── alert.rules.yml           # Alerting rules
│   └── alertmanager.yml          # Alertmanager config
├── terraform/                    # AWS infrastructure
│   ├── provider.tf
│   ├── variables.tf
│   ├── main.tf                   # VPC, networking
│   ├── ec2.tf                    # EC2 instances
│   ├── iam.tf                    # IAM roles
│   ├── cloudwatch.tf             # CloudWatch alarms
│   ├── outputs.tf
│   ├── user-data.sh              # EC2 initialization
│   └── README.md
├── docker-compose.yml            # Local development stack
├── .env.example                  # Environment variables template
└── README.md                     # This file
```

## Configuration

### Environment Variables

Create a `.env` file from `.env.example`:

```bash
# Email alerts
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ALERT_EMAIL_FROM=alerts@yourdomain.com
ALERT_EMAIL_TO=admin@yourdomain.com

# Slack alerts
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK
```

### Prometheus Configuration

Edit `prometheus/prometheus.yml` to add custom scrape targets:

```yaml
scrape_configs:
  - job_name: 'my-app'
    static_configs:
      - targets: ['my-app:9090']
```

### Alert Rules

Customize alert thresholds in `prometheus/alert.rules.yml`:

```yaml
- alert: HighCPUUsage
  expr: system_cpu_usage_percent > 80
  for: 2m
```

### Grafana Dashboards

Dashboards are automatically provisioned from `grafana/dashboards/`.
To create new dashboards:
1. Design in Grafana UI
2. Export JSON
3. Save to `grafana/dashboards/`
4. Restart Grafana

## API Endpoints

The FastAPI metrics collector exposes several endpoints:

### Metrics
- `GET /` - Service information
- `GET /metrics` - Prometheus metrics (scraped by Prometheus)
- `GET /health` - Health check

### Monitoring
- `GET /aws/cloudwatch` - AWS metrics in JSON format
- `GET /simulate/alert` - Trigger test alert

### Alerting
- `POST /webhook/alerts` - Alertmanager webhook
- `POST /webhook/system-alerts` - System alerts webhook
- `POST /webhook/aws-alerts` - AWS alerts webhook
- `GET /alerts/history?limit=100` - Get alert history
- `GET /alerts/active` - Get firing alerts
- `GET /alerts/severity/{severity}` - Filter by severity

## AWS Deployment

### Prerequisites

1. AWS account with appropriate permissions
2. AWS CLI configured
3. Terraform installed
4. SSH key pair (optional)

### Deployment Steps

```bash
# Navigate to Terraform directory
cd terraform

# Initialize Terraform
terraform init

# Review planned changes
terraform plan

# Apply configuration
terraform apply

# Get outputs (EC2 IPs, etc.)
terraform output
```

See `terraform/README.md` for detailed instructions.

### Cost Estimate

With default configuration:
- 2 × t3.micro instances: ~$15/month
- CloudWatch alarms: ~$1/month
- CloudWatch Logs: minimal
- **Total**: ~$20-30/month

## Monitoring Dashboards

### 1. System Metrics Dashboard

Visualizes:
- CPU and memory usage (gauges and time series)
- Disk usage by mount point
- Available memory
- Active connections

### 2. API Performance Dashboard

Tracks:
- Request rates by endpoint
- Response time percentiles (p50, p95, p99)
- Error rates and types
- Total request counts

### 3. AWS CloudWatch Dashboard

Monitors:
- EC2 CPU utilization across instances
- RDS database connections
- Lambda function duration percentiles
- Service health status

## Alert Configuration

### Alert Severity Levels

- **Critical**: Immediate action required (CPU > 95%, service down)
- **Warning**: Attention needed (CPU > 80%, high error rate)
- **Info**: Informational (traffic spikes, config changes)

### Notification Channels

#### Email Setup
1. Configure SMTP settings in `.env`
2. For Gmail, create an [App Password](https://support.google.com/accounts/answer/185833)
3. Test with: `curl http://localhost:8000/simulate/alert`

#### Slack Setup
1. Create a [Slack webhook](https://api.slack.com/messaging/webhooks)
2. Add webhook URL to `.env`
3. Alerts will appear in configured channel

## Troubleshooting

### Grafana Can't Connect to Prometheus

```bash
# Check Prometheus is running
docker-compose ps prometheus

# Verify network connectivity
docker-compose exec grafana ping prometheus

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets
```

### Metrics Not Appearing

```bash
# Check metrics API logs
docker-compose logs metrics-api

# Verify metrics endpoint
curl http://localhost:8000/metrics

# Check Prometheus scrape config
docker-compose exec prometheus cat /etc/prometheus/prometheus.yml
```

### Alerts Not Firing

```bash
# Check Alertmanager status
curl http://localhost:9093/api/v1/status

# View current alerts
curl http://localhost:9090/api/v1/alerts

# Check alert rules
docker-compose exec prometheus promtool check rules /etc/prometheus/alert.rules.yml
```

### Email Alerts Not Sending

- Verify SMTP credentials in `.env`
- Check metrics-api logs: `docker-compose logs metrics-api`
- For Gmail, ensure "Less secure app access" is enabled or use App Password

## Development

### Running Locally (Without Docker)

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run the application
python main.py

# Access at http://localhost:8000
```

### Adding New Metrics

1. Define metric in `backend/main.py`:
   ```python
   my_metric = Gauge('my_custom_metric', 'Description')
   ```

2. Collect metric in `collect_system_metrics()`:
   ```python
   my_metric.set(some_value)
   ```

3. Metric automatically exposed at `/metrics`

### Creating Custom Dashboards

1. Open Grafana at http://localhost:3000
2. Create new dashboard
3. Add panels with Prometheus queries
4. Export JSON: Dashboard Settings → JSON Model
5. Save to `grafana/dashboards/my-dashboard.json`
6. Restart Grafana to load

## Testing

### Test Metrics Collection

```bash
# View current metrics
curl http://localhost:8000/metrics | grep system_cpu

# Check health
curl http://localhost:8000/health

# Trigger test alert
curl http://localhost:8000/simulate/alert
```

### Test Alerting

```bash
# Simulate high CPU
curl http://localhost:8000/simulate/alert

# Check active alerts
curl http://localhost:8000/alerts/active

# View alert history
curl http://localhost:8000/alerts/history
```

### Load Testing

```bash
# Install hey
go install github.com/rakyll/hey@latest

# Generate load
hey -z 30s -c 10 http://localhost:8000/metrics
```

## Best Practices

### Security
- Change default Grafana password immediately
- Use strong SMTP passwords
- Restrict EC2 security groups in production
- Use AWS Secrets Manager for sensitive data
- Enable HTTPS with reverse proxy (nginx, Traefik)

### Performance
- Adjust Prometheus retention: `--storage.tsdb.retention.time=15d`
- Optimize scrape intervals for your workload
- Use recording rules for complex queries
- Implement metric cardinality limits

### Monitoring
- Set up CloudWatch billing alerts
- Monitor Prometheus storage usage
- Track Grafana performance
- Review alert noise and adjust thresholds

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review Prometheus/Grafana official docs

## Roadmap

Future enhancements:
- [ ] Support for multiple cloud providers (Azure, GCP)
- [ ] Advanced anomaly detection with ML
- [ ] Custom dashboard templates
- [ ] Mobile app for alerts
- [ ] Integration with PagerDuty, Opsgenie
- [ ] Distributed tracing with Jaeger
- [ ] Log aggregation with Loki
- [ ] Service mesh monitoring (Istio, Linkerd)

## References

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [AWS CloudWatch](https://docs.aws.amazon.com/cloudwatch/)

---

**Built with ❤️ for cloud infrastructure monitoring**
