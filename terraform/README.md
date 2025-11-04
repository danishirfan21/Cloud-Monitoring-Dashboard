# Terraform Infrastructure Configuration

This directory contains Terraform configuration for provisioning AWS infrastructure for the Cloud Monitoring Dashboard.

## Resources Created

- **VPC**: Custom VPC with public subnets
- **EC2 Instances**: Monitored instances with CloudWatch agent and Node Exporter
- **IAM Roles**: EC2 instance roles with CloudWatch permissions
- **CloudWatch**: Alarms, log groups, and dashboard
- **SNS**: Topic for alarm notifications
- **Security Groups**: Network security rules

## Prerequisites

1. AWS account with appropriate permissions
2. Terraform >= 1.0 installed
3. AWS CLI configured with credentials
4. SSH key pair (optional, for EC2 access)

## Setup Instructions

### 1. Generate SSH Key Pair (Optional)

```bash
ssh-keygen -t rsa -b 4096 -f monitoring-key -N ""
```

This creates `monitoring-key` and `monitoring-key.pub` files.

### 2. Initialize Terraform

```bash
cd terraform
terraform init
```

### 3. Review and Customize Variables

Edit `terraform.tfvars` (create if it doesn't exist):

```hcl
aws_region            = "us-east-1"
environment           = "production"
ec2_instance_count    = 2
alarm_email           = "your-email@example.com"
cpu_alarm_threshold   = 80
memory_alarm_threshold = 85
```

### 4. Plan Deployment

```bash
terraform plan
```

Review the resources that will be created.

### 5. Apply Configuration

```bash
terraform apply
```

Type `yes` when prompted to confirm.

### 6. Retrieve Outputs

```bash
terraform output
```

This shows important information like:
- EC2 instance IDs and IP addresses
- CloudWatch dashboard name
- SNS topic ARN

## Configuration Files

- `provider.tf` - AWS provider configuration
- `variables.tf` - Input variable definitions
- `main.tf` - VPC and networking resources
- `ec2.tf` - EC2 instance configuration
- `iam.tf` - IAM roles and policies
- `cloudwatch.tf` - CloudWatch alarms and dashboard
- `outputs.tf` - Output values
- `user-data.sh` - EC2 initialization script

## Monitoring Features

### CloudWatch Alarms

- **CPU Utilization**: Alerts when CPU > 80%
- **Status Checks**: Alerts on instance failure
- **Network Traffic**: Monitors network in/out
- **Disk Operations**: Tracks disk read/write ops

### CloudWatch Agent

Each EC2 instance runs CloudWatch Agent collecting:
- CPU metrics
- Memory usage
- Disk utilization
- Network connections
- System logs

### Node Exporter

Prometheus Node Exporter (port 9100) provides:
- System metrics
- Hardware metrics
- OS metrics

## Cost Considerations

Default configuration creates:
- 2 x t3.micro instances (~$15/month)
- CloudWatch alarms (~$1/month)
- CloudWatch Logs (minimal for testing)
- Data transfer (varies)

**Estimated monthly cost**: ~$20-30

## Clean Up

To destroy all resources:

```bash
terraform destroy
```

Type `yes` to confirm.

## Connecting to Instances

```bash
# Get instance IP
terraform output ec2_public_ips

# SSH to instance
ssh -i monitoring-key ec2-user@<instance-ip>
```

## Integrating with Prometheus

Add to your `prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'aws-ec2-nodes'
    static_configs:
      - targets:
          - '<instance-1-ip>:9100'
          - '<instance-2-ip>:9100'
```

## Troubleshooting

### CloudWatch Agent Not Starting

```bash
# Check agent status
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a query -m ec2 -c default -s

# View logs
sudo tail -f /opt/aws/amazon-cloudwatch-agent/logs/amazon-cloudwatch-agent.log
```

### Node Exporter Issues

```bash
# Check service status
sudo systemctl status node_exporter

# Test endpoint
curl localhost:9100/metrics
```

## Security Notes

- Security group allows SSH from anywhere (0.0.0.0/0) - restrict in production
- Update `monitoring-key.pub` with your own key
- Use AWS Systems Manager Session Manager instead of SSH for better security
- Enable VPC Flow Logs for network monitoring
- Use AWS Secrets Manager for sensitive data

## Further Configuration

- Add auto-scaling groups for scalability
- Implement backup strategies
- Configure cross-region replication
- Add AWS WAF for web application protection
- Implement AWS Config for compliance monitoring
