# Get latest Amazon Linux 2023 AMI
data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-*-x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# Key Pair for EC2 instances (you should create this beforehand or use an existing one)
resource "aws_key_pair" "monitoring" {
  key_name   = "${var.project_name}-key"
  public_key = file("${path.module}/monitoring-key.pub") # You'll need to generate this

  tags = {
    Name = "${var.project_name}-key"
  }

  # If you don't have a key pair, comment out this resource and use an existing key_name
  lifecycle {
    ignore_changes = [public_key]
  }
}

# EC2 Instances for Monitoring
resource "aws_instance" "monitoring_target" {
  count = var.ec2_instance_count

  ami           = data.aws_ami.amazon_linux.id
  instance_type = var.ec2_instance_type

  subnet_id                   = aws_subnet.public[count.index % length(aws_subnet.public)].id
  vpc_security_group_ids      = [aws_security_group.monitoring.id]
  associate_public_ip_address = true

  iam_instance_profile = aws_iam_instance_profile.monitoring.name
  monitoring           = var.enable_monitoring

  user_data = templatefile("${path.module}/user-data.sh", {
    instance_name = "${var.project_name}-instance-${count.index + 1}"
  })

  tags = {
    Name        = "${var.project_name}-instance-${count.index + 1}"
    MonitoredBy = "CloudWatch"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Elastic IP for instances (optional)
resource "aws_eip" "monitoring" {
  count    = var.ec2_instance_count
  instance = aws_instance.monitoring_target[count.index].id
  domain   = "vpc"

  tags = {
    Name = "${var.project_name}-eip-${count.index + 1}"
  }

  depends_on = [aws_internet_gateway.main]
}
