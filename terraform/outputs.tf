output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "public_subnet_ids" {
  description = "IDs of public subnets"
  value       = aws_subnet.public[*].id
}

output "ec2_instance_ids" {
  description = "IDs of EC2 instances"
  value       = aws_instance.monitoring_target[*].id
}

output "ec2_public_ips" {
  description = "Public IP addresses of EC2 instances"
  value       = aws_eip.monitoring[*].public_ip
}

output "security_group_id" {
  description = "ID of the monitoring security group"
  value       = aws_security_group.monitoring.id
}

output "sns_topic_arn" {
  description = "ARN of SNS topic for alarms"
  value       = aws_sns_topic.alarms.arn
}

output "cloudwatch_dashboard_name" {
  description = "Name of CloudWatch dashboard"
  value       = aws_cloudwatch_dashboard.main.dashboard_name
}

output "cloudwatch_log_group" {
  description = "CloudWatch log group name"
  value       = aws_cloudwatch_log_group.monitoring.name
}

output "iam_role_arn" {
  description = "ARN of IAM role for EC2 instances"
  value       = aws_iam_role.monitoring.arn
}

output "instance_details" {
  description = "Detailed information about EC2 instances"
  value = [
    for i in range(var.ec2_instance_count) : {
      instance_id = aws_instance.monitoring_target[i].id
      public_ip   = aws_eip.monitoring[i].public_ip
      private_ip  = aws_instance.monitoring_target[i].private_ip
      name        = "${var.project_name}-instance-${i + 1}"
    }
  ]
}
