# Healthcare Interoperability POC - Setup Guide

## 🚀 First-Time Setup Instructions

This guide will help you run the Healthcare Interoperability POC system from scratch without any issues.

### Prerequisites

Before starting, ensure you have the following installed:

1. **Docker Desktop** (latest version)
   - Download from: https://www.docker.com/products/docker-desktop/
   - Ensure Docker is running before proceeding

2. **Postman** (for API testing)
   - Download from: https://www.postman.com/downloads/

### Step 1: Clone and Navigate to Project

```bash
# If you haven't cloned the project yet
git clone <your-repository-url>
cd Interoperability_POC
```

### Step 2: Environment Setup

The project includes a `.env` file with all necessary configurations. No changes needed for local development.

### Step 3: Start the System

```bash
# Start all services with Docker Compose
docker compose up -d

# Wait for all services to be healthy (this may take 2-3 minutes)
docker compose ps
```

**Expected Output:**
```
NAME                          STATUS
healthcare-api-gateway        Up (healthy)
healthcare-appointment-service Up (healthy)  
healthcare-mirth-simulator    Up (healthy)
healthcare-patient-service    Up (healthy)
rabbitmq                      Up (healthy)
postgres                      Up (healthy)
```

### Step 4: Verify Services

Test each service to ensure they're running correctly:

```bash
# Test API Gateway (main entry point)
curl http://localhost:8000/

# Test Patient Service
curl http://localhost:8001/health

# Test Appointment Service  
curl http://localhost:8002/health

# Test Mirth Simulator
curl http://localhost:8003/health
```

### Step 5: Import Postman Collections

1. Open Postman
2. Click **Import** button
3. Import these two files:
   - `Healthcare_Interoperability_POC.postman_collection.json`
   - `Healthcare_POC_Environment.postman_environment.json`
4. Select the **"Healthcare POC Environment"** in the top-right corner

### Step 6: Test the System

Start with these basic tests in Postman:

1. **Get API Documentation**: `GET {{api_gateway_url}}/`
2. **Health Check**: `GET {{api_gateway_url}}/health`
3. **Create Patient**: `POST {{api_gateway_url}}/patients` (use the example data)
4. **Get All Patients**: `GET {{patient_service_url}}/patients`

## 🔄 Understanding Async vs Sync Processing

### Current Mode Check

```bash
# Check current integration mode
curl http://localhost:8000/config
```

### Synchronous Mode (Default)
- **How it works**: API Gateway → Direct service call → Immediate response
- **Use case**: Real-time operations, immediate feedback needed
- **Response**: Instant with patient/appointment data

### Asynchronous Mode
- **How it works**: API Gateway → RabbitMQ Queue → Background processing
- **Use case**: High-volume operations, batch processing
- **Response**: Immediate acknowledgment, actual processing happens in background

### Switching Between Modes

The integration mode is controlled by the `INTEGRATION_MODE` environment variable in `.env`:

```bash
# Edit .env file
INTEGRATION_MODE=sync    # For synchronous processing
# OR
INTEGRATION_MODE=async   # For asynchronous processing
```

After changing the mode:
```bash
# Restart the API Gateway to apply changes
docker compose restart api-gateway
```

### Testing Async Mode

1. Change `INTEGRATION_MODE=async` in `.env`
2. Restart: `docker compose restart api-gateway`
3. Create a patient via API Gateway
4. Check RabbitMQ Management UI: http://localhost:15672 (guest/guest)
5. Monitor message queues and processing

## 🌐 Platform Integration Options

### Current Setup: Local Development
- **What you have**: Fully functional local microservices
- **Components**: Docker containers running on your machine
- **Data**: Local PostgreSQL database
- **Message Queue**: Local RabbitMQ instance

### Cloud Platform Integration Options

#### Option 1: AWS Integration
```bash
# Add to .env for AWS services
AWS_REGION=us-east-1
AWS_SQS_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/your-account/healthcare-queue
AWS_RDS_ENDPOINT=your-rds-instance.amazonaws.com
```

#### Option 2: Azure Integration  
```bash
# Add to .env for Azure services
AZURE_SERVICE_BUS_CONNECTION_STRING=your-connection-string
AZURE_SQL_CONNECTION_STRING=your-azure-sql-connection
```

#### Option 3: Google Cloud Integration
```bash
# Add to .env for GCP services
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_PUBSUB_TOPIC=healthcare-topic
GOOGLE_CLOUD_SQL_CONNECTION=your-cloud-sql-connection
```

### Enabling Platform Integration

To connect with real cloud platforms, you would need to:

1. **Update service configurations** in each microservice
2. **Replace local databases** with cloud database connections
3. **Replace RabbitMQ** with cloud message queues (SQS, Service Bus, Pub/Sub)
4. **Add authentication** and security configurations
5. **Update Docker configurations** for cloud deployment

Would you like me to implement any specific cloud platform integration?

## 🛠️ Troubleshooting

### Common Issues

**Services not starting:**
```bash
# Check logs
docker compose logs api-gateway
docker compose logs patient-service
```

**Port conflicts:**
```bash
# Check what's using the ports
lsof -i :8000
lsof -i :8001
```

**Database connection issues:**
```bash
# Restart database
docker compose restart postgres
```

**RabbitMQ issues:**
```bash
# Restart message queue
docker compose restart rabbitmq
```

### Reset Everything
```bash
# Stop all services
docker compose down

# Remove all data (fresh start)
docker compose down -v

# Rebuild and start
docker compose up --build -d
```

## 📊 Monitoring and Management

### Service URLs
- **API Gateway**: http://localhost:8000
- **Patient Service**: http://localhost:8001  
- **Appointment Service**: http://localhost:8002
- **Mirth Simulator**: http://localhost:8003
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)

### Default Test Data
The system includes these default patients:
1. **Kesava Senapathi** - kesava.senapathi@bupa.com.sa
2. **Haya Bohassan** - Haya.Bohassan@bupa.com.sa

### Log Monitoring
```bash
# Follow logs in real-time
docker compose logs -f api-gateway
docker compose logs -f patient-service
```

## Advanced Deployment Options

### AWS Cloud Integration

For production-ready cloud deployment, we've included a complete AWS integration:

```bash
# Switch to AWS integration branch
git checkout aws-integration

# Deploy to AWS (requires AWS CLI and Terraform)
cd aws/terraform
terraform init
terraform apply

# See aws/README.md for detailed instructions
```

**AWS Components:**
- **ECS**: Container orchestration for microservices
- **RDS**: Managed PostgreSQL database
- **SQS**: Message queuing for async processing
- **ALB**: Load balancing and SSL termination
- **VPC**: Secure network isolation

### Middleware Platform Integration

Connect to external healthcare platforms for enhanced interoperability:

#### Metriport Integration (Recommended)
- **Free open-source healthcare API**
- **FHIR R4 compliant**
- **Access to EHR networks**
- **Real-time data synchronization**

```bash
# Configure Metriport
export METRIPORT_API_KEY=your_api_key
export METRIPORT_FACILITY_ID=your_facility_id

# See middleware-integration/README.md for setup
```

#### Other Options:
- **OpenFDA API**: Free FDA drug and device data
- **FHIR Test Servers**: For development and testing
- **HL7 Connectathon Resources**: Interoperability testing

## 🎯 Next Steps

1. **Local Development**: Start with Docker Compose setup above
2. **Cloud Deployment**: Use AWS integration for production
3. **Middleware Integration**: Connect to Metriport or other platforms
4. **Security Hardening**: Implement authentication and encryption
5. **Monitoring**: Add comprehensive logging and alerting
6. **Compliance**: Ensure HIPAA compliance for production data
7. **Scalability**: Configure auto-scaling and performance optimization

Need help? Check the logs or reach out for support!