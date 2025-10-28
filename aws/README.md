# AWS Integration for Healthcare Interoperability POC

This directory contains the AWS cloud integration for the Healthcare Interoperability POC system, providing scalable, production-ready infrastructure.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        AWS Cloud Infrastructure                  │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐ │
│  │     ECS     │  │     RDS     │  │     SQS     │  │   ALB   │ │
│  │  Cluster    │  │ PostgreSQL  │  │   Queues    │  │Load Bal │ │
│  │             │  │             │  │             │  │         │ │
│  │ ┌─────────┐ │  │ ┌─────────┐ │  │ ┌─────────┐ │  │         │ │
│  │ │API Gate │ │  │ │Patient  │ │  │ │Main Q   │ │  │         │ │
│  │ │Patient  │ │  │ │Appt     │ │  │ │DLQ      │ │  │         │ │
│  │ │Appt Svc │ │  │ │Data     │ │  │ │         │ │  │         │ │
│  │ │Mirth    │ │  │ │         │ │  │ │         │ │  │         │ │
│  │ └─────────┘ │  │ └─────────┘ │  │ └─────────┘ │  │         │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Components

### 1. Amazon ECS (Elastic Container Service)
- **Purpose**: Container orchestration for microservices
- **Services**: API Gateway, Patient Service, Appointment Service, Mirth Simulator
- **Benefits**: Auto-scaling, load balancing, service discovery

### 2. Amazon RDS (Relational Database Service)
- **Engine**: PostgreSQL 15.4
- **Configuration**: Multi-AZ for high availability
- **Security**: VPC isolation, encrypted storage
- **Backup**: Automated backups with point-in-time recovery

### 3. Amazon SQS (Simple Queue Service)
- **Main Queue**: For asynchronous message processing
- **Dead Letter Queue (DLQ)**: For failed message handling
- **Benefits**: Reliable message delivery, automatic scaling

### 4. Application Load Balancer (ALB)
- **Purpose**: Distribute incoming traffic across ECS services
- **Features**: Health checks, SSL termination, path-based routing

### 5. VPC (Virtual Private Cloud)
- **Security**: Isolated network environment
- **Subnets**: Public and private subnets across multiple AZs
- **Security Groups**: Fine-grained access control

## Prerequisites

### 1. AWS Account Setup
```bash
# Install AWS CLI
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /

# Configure AWS credentials
aws configure
# Enter your AWS Access Key ID, Secret Access Key, Region, and Output format
```

### 2. Terraform Installation
```bash
# Install Terraform (macOS)
brew tap hashicorp/tap
brew install hashicorp/tap/terraform

# Verify installation
terraform --version
```

### 3. Docker Setup
```bash
# Ensure Docker is installed and running
docker --version
docker-compose --version
```

## Deployment Instructions

### Step 1: Infrastructure Deployment

```bash
# Navigate to Terraform directory
cd aws/terraform

# Initialize Terraform
terraform init

# Review the deployment plan
terraform plan

# Deploy infrastructure
terraform apply
# Type 'yes' when prompted
```

### Step 2: Build and Push Docker Images

```bash
# Build images for AWS deployment
docker build -t healthcare-api-gateway ./api-gateway
docker build -t healthcare-patient-service ./patient-service
docker build -t healthcare-appointment-service ./appointment-service
docker build -t healthcare-mirth-simulator ./mirth-simulator

# Tag images for ECR (replace with your ECR repository URLs)
docker tag healthcare-api-gateway:latest <account-id>.dkr.ecr.<region>.amazonaws.com/healthcare-api-gateway:latest
docker tag healthcare-patient-service:latest <account-id>.dkr.ecr.<region>.amazonaws.com/healthcare-patient-service:latest
docker tag healthcare-appointment-service:latest <account-id>.dkr.ecr.<region>.amazonaws.com/healthcare-appointment-service:latest
docker tag healthcare-mirth-simulator:latest <account-id>.dkr.ecr.<region>.amazonaws.com/healthcare-mirth-simulator:latest

# Push images to ECR
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/healthcare-api-gateway:latest
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/healthcare-patient-service:latest
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/healthcare-appointment-service:latest
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/healthcare-mirth-simulator:latest
```

### Step 3: Deploy ECS Services

```bash
# Deploy ECS services
terraform apply -target=aws_ecs_service.api_gateway
```

### Step 4: Configure Environment Variables

```bash
# Copy AWS environment template
cp .env.aws .env

# Update with your actual AWS resource values
# Get values from Terraform outputs:
terraform output
```

## Configuration Files

### 1. `.env.aws` - AWS Environment Configuration

```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_id
AWS_SECRET_ACCESS_KEY=your_secret_access_key

# SQS Configuration
SQS_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/123456789012/healthcare-queue
SQS_DLQ_URL=https://sqs.us-east-1.amazonaws.com/123456789012/healthcare-dlq

# RDS Configuration
RDS_ENDPOINT=healthcare-db.cluster-xyz.us-east-1.rds.amazonaws.com
RDS_PORT=5432
RDS_DB_NAME=healthcare_db
RDS_USERNAME=healthcare_user
RDS_PASSWORD=your_secure_password

# Application Configuration
PROCESSING_MODE=async
API_GATEWAY_PORT=8000
PATIENT_SERVICE_PORT=8001
APPOINTMENT_SERVICE_PORT=8002
MIRTH_SIMULATOR_PORT=8080

# Logging
LOG_LEVEL=INFO
```

### 2. `terraform/main.tf` - Core Infrastructure

Key resources defined:
- VPC with public/private subnets
- Internet Gateway and Route Tables
- Security Groups for ECS and RDS
- RDS PostgreSQL instance
- SQS queues (main and DLQ)

### 3. `terraform/ecs.tf` - Container Services

Key resources defined:
- ECS Cluster
- IAM roles and policies
- Application Load Balancer
- ECS Task Definitions
- ECS Services
- Service Discovery

## Local Development with AWS Services

For local development that connects to AWS services:

```bash
# Use the AWS Docker Compose configuration
docker-compose -f aws/docker-compose.aws.yml up -d

# Or use LocalStack for local AWS simulation
docker-compose -f aws/docker-compose.aws.yml up localstack -d
```

## Monitoring and Logging

### CloudWatch Integration

```bash
# View ECS service logs
aws logs describe-log-groups --log-group-name-prefix /ecs/healthcare

# Stream logs in real-time
aws logs tail /ecs/healthcare-api-gateway --follow
```

### Health Check Endpoints

- **API Gateway**: `http://<alb-dns>/health`
- **Patient Service**: `http://<alb-dns>/patients/health`
- **Appointment Service**: `http://<alb-dns>/appointments/health`

### SQS Monitoring

```bash
# Check queue attributes
aws sqs get-queue-attributes --queue-url <queue-url> --attribute-names All

# Monitor message count
aws sqs get-queue-attributes --queue-url <queue-url> --attribute-names ApproximateNumberOfMessages
```

## Security Best Practices

### 1. IAM Roles and Policies
- Least privilege access
- Service-specific roles
- No hardcoded credentials

### 2. VPC Security
- Private subnets for databases
- Security groups with minimal required access
- NACLs for additional network security

### 3. Data Encryption
- RDS encryption at rest
- SQS message encryption
- ALB SSL/TLS termination

### 4. Secrets Management
```bash
# Store sensitive data in AWS Secrets Manager
aws secretsmanager create-secret --name healthcare/db/password --secret-string "your_secure_password"

# Update ECS task definition to use secrets
# (See ecs.tf for secrets configuration)
```

## Scaling Configuration

### Auto Scaling Policies

```bash
# ECS Service Auto Scaling
aws application-autoscaling register-scalable-target \
    --service-namespace ecs \
    --scalable-dimension ecs:service:DesiredCount \
    --resource-id service/healthcare-cluster/api-gateway \
    --min-capacity 1 \
    --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
    --policy-name healthcare-api-scaling-policy \
    --service-namespace ecs \
    --scalable-dimension ecs:service:DesiredCount \
    --resource-id service/healthcare-cluster/api-gateway \
    --policy-type TargetTrackingScaling \
    --target-tracking-scaling-policy-configuration file://scaling-policy.json
```

## Cost Optimization

### 1. Resource Sizing
- Use appropriate instance types for ECS tasks
- Configure RDS instance class based on workload
- Implement SQS message batching

### 2. Reserved Instances
- Consider Reserved Instances for predictable workloads
- Use Spot Instances for non-critical tasks

### 3. Monitoring Costs
```bash
# Enable AWS Cost Explorer
# Set up billing alerts
aws budgets create-budget --account-id <account-id> --budget file://budget.json
```

## Disaster Recovery

### 1. Multi-AZ Deployment
- RDS Multi-AZ for database failover
- ECS services across multiple AZs
- ALB health checks and failover

### 2. Backup Strategy
- Automated RDS backups
- ECS task definition versioning
- Infrastructure as Code (Terraform state)

### 3. Recovery Procedures
```bash
# Database point-in-time recovery
aws rds restore-db-cluster-to-point-in-time \
    --db-cluster-identifier healthcare-db-restored \
    --source-db-cluster-identifier healthcare-db \
    --restore-to-time 2024-01-15T10:30:00Z
```

## Troubleshooting

### Common Issues

1. **ECS Service Won't Start**
   ```bash
   # Check service events
   aws ecs describe-services --cluster healthcare-cluster --services api-gateway
   
   # Check task definition
   aws ecs describe-task-definition --task-definition healthcare-api-gateway
   ```

2. **Database Connection Issues**
   ```bash
   # Test RDS connectivity
   aws rds describe-db-clusters --db-cluster-identifier healthcare-db
   
   # Check security groups
   aws ec2 describe-security-groups --group-ids sg-xxxxxxxxx
   ```

3. **SQS Message Processing Issues**
   ```bash
   # Check queue metrics
   aws sqs get-queue-attributes --queue-url <queue-url> --attribute-names All
   
   # Purge queue if needed
   aws sqs purge-queue --queue-url <queue-url>
   ```

### Debugging Commands

```bash
# ECS Task Logs
aws logs get-log-events --log-group-name /ecs/healthcare-api-gateway --log-stream-name <stream-name>

# RDS Performance Insights
aws pi get-resource-metrics --service-type RDS --identifier <resource-id>

# ALB Access Logs (if enabled)
aws s3 ls s3://your-alb-logs-bucket/
```

## Performance Tuning

### 1. ECS Optimization
- Adjust CPU and memory allocations
- Use placement strategies for optimal distribution
- Configure service discovery for efficient communication

### 2. RDS Optimization
- Monitor Performance Insights
- Adjust parameter groups
- Implement read replicas for read-heavy workloads

### 3. SQS Optimization
- Use message batching
- Adjust visibility timeout
- Implement exponential backoff for retries

## Compliance and Governance

### 1. HIPAA Compliance
- Enable CloudTrail for audit logging
- Use AWS Config for compliance monitoring
- Implement data encryption at rest and in transit

### 2. Governance
- Use AWS Organizations for account management
- Implement resource tagging strategy
- Set up AWS Config rules for compliance

## Next Steps

1. **Production Readiness**
   - Implement comprehensive monitoring
   - Set up alerting and notifications
   - Configure backup and disaster recovery

2. **Security Hardening**
   - Enable AWS GuardDuty
   - Implement AWS WAF for ALB
   - Regular security assessments

3. **Performance Optimization**
   - Load testing and performance tuning
   - Implement caching strategies
   - Optimize database queries

4. **Cost Management**
   - Set up cost monitoring and alerts
   - Implement resource scheduling
   - Regular cost optimization reviews

## Support and Resources

- **AWS Documentation**: https://docs.aws.amazon.com/
- **Terraform AWS Provider**: https://registry.terraform.io/providers/hashicorp/aws/
- **ECS Best Practices**: https://docs.aws.amazon.com/AmazonECS/latest/bestpracticesguide/
- **RDS Best Practices**: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_BestPractices.html