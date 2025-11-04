# Cloud Monitoring Dashboard - Setup Guide

This guide provides detailed step-by-step instructions to get the Cloud Monitoring Dashboard up and running.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Setup with Docker](#local-setup-with-docker)
3. [Configuring Alerts](#configuring-alerts)
4. [Accessing Dashboards](#accessing-dashboards)
5. [AWS Deployment](#aws-deployment)
6. [Customization](#customization)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

1. **Docker Desktop** (Windows/Mac) or **Docker Engine** (Linux)
   - Download from: https://www.docker.com/products/docker-desktop
   - Minimum version: 20.10+
   - Verify installation:
     ```bash
     docker --version
     docker-compose --version
     ```

2. **Git**
   - Download from: https://git-scm.com/downloads
   - Verify installation:
     ```bash
     git --version
     ```

### Optional (for AWS deployment)

3. **Terraform**
   - Download from: https://www.terraform.io/downloads
   - Minimum version: 1.0+

4. **AWS CLI**
   - Installation guide: https://aws.amazon.com/cli/
   - Configure with: `aws configure`

## Local Setup with Docker

### Step 1: Clone the Repository

```bash
# Clone the repository
git clone <repository-url>
cd cloud-monitoring-dashboard

# Verify directory structure
ls -la
```

You should see:
```
backend/
grafana/
prometheus/
terraform/
docker-compose.yml
README.md
...
```

### Step 2: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit the file with your preferred editor
nano .env   # or vim, code, notepad++, etc.
```

**Minimal configuration (for testing):**
```bash
# Leave email/Slack settings empty for now
SMTP_USER=
SMTP_PASSWORD=
SLACK_WEBHOOK_URL=
```

**Full configuration (for production):**
```bash
# Email settings (Gmail example)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ALERT_EMAIL_FROM=alerts@yourdomain.com
ALERT_EMAIL_TO=admin@yourdomain.com

# Slack settings
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

**Getting Gmail App Password:**
1. Go to https://myaccount.google.com/security
2. Enable 2-Factor Authentication
3. Go to "App passwords"
4. Create a new app password for "Mail"
5. Copy the 16-character password to `.env`

**Getting Slack Webhook:**
1. Go to https://api.slack.com/messaging/webhooks
2. Click "Create your Slack app"
3. Choose "From scratch"
4. Enable "Incoming Webhooks"
5. Click "Add New Webhook to Workspace"
6. Choose a channel
7. Copy the webhook URL to `.env`

### Step 3: Start the Services

**Option A: Using the start script (Recommended)**

For Linux/Mac:
```bash
chmod +x start.sh
./start.sh
```

For Windows PowerShell:
```powershell
.\start.ps1
```

**Option B: Using Docker Compose directly**

```bash
docker-compose up -d
```

**Option C: Using Makefile**

```bash
make setup
```

### Step 4: Verify Services are Running

```bash
# Check container status
docker-compose ps

# You should see 4 services running:
# - metrics-api
# - prometheus
# - grafana
# - alertmanager
```

Check health:
```bash
# Metrics API
curl http://localhost:8000/health

# Prometheus
curl http://localhost:9090/-/healthy

# Grafana
curl http://localhost:3000/api/health
```

## Accessing Dashboards

### Grafana

1. **Open browser**: http://localhost:3000

2. **Login**:
   - Username: `admin`
   - Password: `admin`
   - You'll be prompted to change the password (recommended)

3. **Explore Dashboards**:
   - Click on the menu icon (☰) in the top-left
   - Select "Dashboards" → "Browse"
   - You should see 3 dashboards:
     - System Metrics Dashboard
     - API Performance Dashboard
     - AWS CloudWatch Dashboard

4. **Open a Dashboard**:
   - Click on "System Metrics Dashboard"
   - You should see live metrics updating every 5 seconds

**Screenshot placeholders:**
```
[Grafana Login Screen]
[Grafana Dashboards List]
[System Metrics Dashboard]
```

### Prometheus

1. **Open browser**: http://localhost:9090

2. **Explore Metrics**:
   - Go to "Status" → "Targets"
   - Verify `metrics-api` is UP
   - Go to "Graph" tab
   - Try queries:
     ```promql
     system_cpu_usage_percent
     rate(api_requests_total[5m])
     ```

3. **View Alerts**:
   - Go to "Alerts" tab
   - You should see configured alert rules

**Screenshot placeholders:**
```
[Prometheus Targets Page]
[Prometheus Graph Query]
```

### Alertmanager

1. **Open browser**: http://localhost:9093

2. **View Alerts**:
   - You should see any firing alerts here
   - Initially, it should be empty

### Metrics API

1. **Open browser**: http://localhost:8000

2. **API Documentation**:
   - Interactive docs at: http://localhost:8000/docs
   - Explore available endpoints

3. **Test Endpoints**:
   ```bash
   # Health check
   curl http://localhost:8000/health

   # Prometheus metrics
   curl http://localhost:8000/metrics

   # AWS metrics (JSON)
   curl http://localhost:8000/aws/cloudwatch | jq
   ```

## Configuring Alerts

### Test Alert System

1. **Trigger a test alert**:
   ```bash
   curl http://localhost:8000/simulate/alert
   ```

2. **Verify alert in Prometheus**:
   - Go to http://localhost:9090/alerts
   - Look for "HighCPUUsage" or "HighAPIErrorRate"
   - Status should change to "FIRING" (may take 1-2 minutes)

3. **Check Alertmanager**:
   - Go to http://localhost:9093
   - You should see the firing alert

4. **Verify notifications** (if configured):
   - Check your email inbox
   - Check your Slack channel

### Customize Alert Thresholds

Edit `prometheus/alert.rules.yml`:

```yaml
# Example: Change CPU threshold from 80% to 90%
- alert: HighCPUUsage
  expr: system_cpu_usage_percent > 90  # Changed from 80
  for: 2m
```

Reload Prometheus:
```bash
docker-compose restart prometheus
```

### Add Custom Alert Rules

1. Edit `prometheus/alert.rules.yml`

2. Add new rule:
   ```yaml
   - alert: MyCustomAlert
     expr: my_metric > 100
     for: 5m
     labels:
       severity: warning
     annotations:
       summary: "My custom alert"
       description: "Metric is too high"
   ```

3. Restart Prometheus:
   ```bash
   docker-compose restart prometheus
   ```

## AWS Deployment

### Prerequisites

1. AWS account
2. AWS CLI configured
3. Terraform installed

### Step-by-Step Deployment

1. **Navigate to Terraform directory**:
   ```bash
   cd terraform
   ```

2. **Generate SSH key** (optional):
   ```bash
   ssh-keygen -t rsa -b 4096 -f monitoring-key -N ""
   ```

3. **Create `terraform.tfvars`**:
   ```hcl
   aws_region         = "us-east-1"
   environment        = "production"
   ec2_instance_count = 2
   alarm_email        = "your-email@example.com"
   ```

4. **Initialize Terraform**:
   ```bash
   terraform init
   ```

5. **Review plan**:
   ```bash
   terraform plan
   ```

6. **Apply configuration**:
   ```bash
   terraform apply
   ```
   Type `yes` to confirm.

7. **Get outputs**:
   ```bash
   terraform output
   ```
   Save the EC2 instance IPs.

8. **Confirm SNS subscription**:
   - Check your email
   - Click the confirmation link from AWS

### Connect Prometheus to AWS Instances

1. Add EC2 instances to `prometheus/prometheus.yml`:
   ```yaml
   - job_name: 'aws-ec2-nodes'
     static_configs:
       - targets:
           - '<instance-1-ip>:9100'
           - '<instance-2-ip>:9100'
   ```

2. Restart Prometheus:
   ```bash
   docker-compose restart prometheus
   ```

## Customization

### Add New Metrics

1. Edit `backend/main.py`

2. Define metric:
   ```python
   my_metric = Gauge('my_custom_metric', 'My custom metric description')
   ```

3. Collect metric in `collect_system_metrics()`:
   ```python
   my_metric.set(get_my_value())
   ```

4. Rebuild and restart:
   ```bash
   docker-compose up -d --build metrics-api
   ```

### Create Custom Dashboard

1. Open Grafana at http://localhost:3000

2. Click "+" → "Dashboard"

3. Add panels with your queries

4. Click "Save" (disk icon)

5. Export JSON:
   - Dashboard Settings → "JSON Model"
   - Copy JSON

6. Save to file:
   ```bash
   cat > grafana/dashboards/my-dashboard.json
   # Paste JSON, then Ctrl+D
   ```

7. Restart Grafana:
   ```bash
   docker-compose restart grafana
   ```

## Troubleshooting

### Services Not Starting

**Check Docker status:**
```bash
docker-compose ps
docker-compose logs
```

**Common issues:**
- Port 3000/8000/9090/9093 already in use
  - Solution: Stop conflicting services or change ports in `docker-compose.yml`
- Docker daemon not running
  - Solution: Start Docker Desktop/Engine

### Grafana Shows "No Data"

**Check Prometheus datasource:**
1. Grafana → Configuration → Data Sources
2. Click "Prometheus"
3. Scroll down and click "Test"
4. Should show "Data source is working"

**If test fails:**
```bash
# From Grafana container
docker-compose exec grafana ping prometheus

# Should successfully ping
```

### Alerts Not Firing

**Check Prometheus rules:**
```bash
docker-compose exec prometheus promtool check rules /etc/prometheus/alert.rules.yml
```

**Check Alertmanager config:**
```bash
docker-compose exec alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
```

### Email Alerts Not Sending

**Check logs:**
```bash
docker-compose logs metrics-api | grep -i email
```

**Common issues:**
- Invalid SMTP credentials
  - Solution: Verify username/password in `.env`
- Gmail blocking access
  - Solution: Use App Password instead of regular password
- Firewall blocking port 587
  - Solution: Check network/firewall settings

### Metrics Not Updating

**Check metrics endpoint:**
```bash
curl http://localhost:8000/metrics | head -20
```

**Check Prometheus scraping:**
```bash
# Go to Prometheus → Status → Targets
# metrics-api should be "UP"
```

## Next Steps

- Configure email and Slack notifications
- Customize alert thresholds
- Create custom dashboards
- Deploy to AWS
- Set up SSL/TLS with reverse proxy
- Implement authentication (OAuth, LDAP)
- Add more data sources

## Support

For issues:
- Check logs: `docker-compose logs -f`
- Review README.md
- Open GitHub issue
- Check Prometheus/Grafana documentation

---

**Happy Monitoring! 🎉**
