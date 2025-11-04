# CloudWatch Log Group
resource "aws_cloudwatch_log_group" "monitoring" {
  name              = "/aws/ec2/${var.project_name}"
  retention_in_days = 7

  tags = {
    Name = "${var.project_name}-logs"
  }
}

# CPU Utilization Alarms
resource "aws_cloudwatch_metric_alarm" "cpu_high" {
  count = var.ec2_instance_count

  alarm_name          = "${var.project_name}-cpu-high-${count.index + 1}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "CPUUtilization"
  namespace           = "AWS/EC2"
  period              = 300
  statistic           = "Average"
  threshold           = var.cpu_alarm_threshold
  alarm_description   = "Triggers when CPU exceeds ${var.cpu_alarm_threshold}%"
  alarm_actions       = [aws_sns_topic.alarms.arn]

  dimensions = {
    InstanceId = aws_instance.monitoring_target[count.index].id
  }

  tags = {
    Name     = "${var.project_name}-cpu-alarm-${count.index + 1}"
    Severity = "warning"
  }
}

# Status Check Failed Alarms
resource "aws_cloudwatch_metric_alarm" "status_check_failed" {
  count = var.ec2_instance_count

  alarm_name          = "${var.project_name}-status-check-failed-${count.index + 1}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "StatusCheckFailed"
  namespace           = "AWS/EC2"
  period              = 60
  statistic           = "Maximum"
  threshold           = 0
  alarm_description   = "Triggers when instance status check fails"
  alarm_actions       = [aws_sns_topic.alarms.arn]

  dimensions = {
    InstanceId = aws_instance.monitoring_target[count.index].id
  }

  tags = {
    Name     = "${var.project_name}-status-alarm-${count.index + 1}"
    Severity = "critical"
  }
}

# Network In Alarm
resource "aws_cloudwatch_metric_alarm" "network_in" {
  count = var.ec2_instance_count

  alarm_name          = "${var.project_name}-network-in-${count.index + 1}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "NetworkIn"
  namespace           = "AWS/EC2"
  period              = 300
  statistic           = "Average"
  threshold           = 10000000 # 10 MB
  alarm_description   = "Triggers when network in exceeds threshold"
  alarm_actions       = [aws_sns_topic.alarms.arn]

  dimensions = {
    InstanceId = aws_instance.monitoring_target[count.index].id
  }

  tags = {
    Name     = "${var.project_name}-network-in-alarm-${count.index + 1}"
    Severity = "info"
  }
}

# Disk Read/Write Alarms
resource "aws_cloudwatch_metric_alarm" "disk_reads" {
  count = var.ec2_instance_count

  alarm_name          = "${var.project_name}-disk-reads-${count.index + 1}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "DiskReadOps"
  namespace           = "AWS/EC2"
  period              = 300
  statistic           = "Average"
  threshold           = 1000
  alarm_description   = "Triggers when disk read operations are high"
  alarm_actions       = [aws_sns_topic.alarms.arn]

  dimensions = {
    InstanceId = aws_instance.monitoring_target[count.index].id
  }

  tags = {
    Name     = "${var.project_name}-disk-reads-alarm-${count.index + 1}"
    Severity = "warning"
  }
}

# Custom CloudWatch Dashboard
resource "aws_cloudwatch_dashboard" "main" {
  dashboard_name = "${var.project_name}-dashboard"

  dashboard_body = jsonencode({
    widgets = [
      {
        type = "metric"
        properties = {
          metrics = [
            for i in range(var.ec2_instance_count) : [
              "AWS/EC2",
              "CPUUtilization",
              { InstanceId = aws_instance.monitoring_target[i].id }
            ]
          ]
          period = 300
          stat   = "Average"
          region = var.aws_region
          title  = "EC2 CPU Utilization"
        }
      },
      {
        type = "metric"
        properties = {
          metrics = [
            for i in range(var.ec2_instance_count) : [
              "AWS/EC2",
              "NetworkIn",
              { InstanceId = aws_instance.monitoring_target[i].id }
            ]
          ]
          period = 300
          stat   = "Average"
          region = var.aws_region
          title  = "Network In"
        }
      },
      {
        type = "metric"
        properties = {
          metrics = [
            for i in range(var.ec2_instance_count) : [
              "AWS/EC2",
              "DiskReadOps",
              { InstanceId = aws_instance.monitoring_target[i].id }
            ]
          ]
          period = 300
          stat   = "Average"
          region = var.aws_region
          title  = "Disk Read Operations"
        }
      }
    ]
  })
}
