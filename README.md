# Healthcare Interoperability PoC

A comprehensive healthcare interoperability system demonstrating seamless data exchange between healthcare systems using HL7 FHIR standards, microservices architecture, and both synchronous and asynchronous processing modes.

**Repository**: https://github.com/OTF-7/Interoperability_POC

## 🌟 Branch Information

- **`main`**: Complete development setup with comprehensive documentation and example data
- **`aws-integration`**: AWS cloud deployment ready version with production configurations

## 🏗 Architecture

This PoC implements a microservices architecture with configurable integration modes:

### Synchronous Mode (INTEGRATION_MODE=sync)
```
┌─────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│             │    │                 │    │                 │    │                 │
│   Client    │───▶│   API Gateway   │───▶│ Mirth Simulator │───▶│ Patient/Appt    │
│             │    │                 │    │  (Middleware)   │    │   Services      │
│             │    │                 │    │                 │    │                 │
└─────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘
                            │                        │
                            │                        ▼
                            │               ┌─────────────────┐
                            │               │ FHIR Transform  │
                            │               │ & Routing Logic │
                            │               └─────────────────┘
                            ▼
                   ┌─────────────────┐
                   │ Direct Response │
                   └─────────────────┘
```

### Asynchronous Mode (INTEGRATION_MODE=async)
```
┌─────────────┐    ┌─────────────────┐    ┌─────────────────┐
│             │    │                 │    │                 │
│   Client    │───▶│   API Gateway   │───▶│    RabbitMQ     │
│             │    │                 │    │  Message Broker │
│             │    │                 │    │                 │
└─────────────┘    └─────────────────┘    └─────────────────┘
                            │                        │
                            │                        ▼
                            ▼               ┌─────────────────┐
                   ┌─────────────────┐    │ Mirth Simulator │
                   │ Async Response  │    │  (Consumer)     │
                   └─────────────────┘    └─────────────────┘
                                                   │
                                                   ▼
                                          ┌─────────────────┐
                                          │ FHIR Transform  │
                                          │ & Route to      │
                                          │ Services        │
                                          └─────────────────┘
                                                   │
                                                   ▼
                                          ┌─────────────────┐
                                          │ Patient/Appt    │
                                          │   Services      │
                                          └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

Before starting, ensure you have the following installed:

1. **Docker Desktop** (latest version)
   - Download from: https://www.docker.com/products/docker-desktop/
   - Ensure Docker is running before proceeding

2. **Postman** (for API testing)
   - Download from: https://www.postman.com/downloads/

3. **curl** (for command-line testing)

### 1. Clone and Start Services
```bash
# Clone the repository
git clone https://github.com/OTF-7/Interoperability_POC.git
cd Interoperability_POC

# Start all services in sync mode (default)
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

### 2. Verify Services
```bash
# Test API Gateway (main entry point)
curl http://localhost:8000/

# Test individual services
curl http://localhost:8001/health  # Patient Service
curl http://localhost:8002/health  # Appointment Service
curl http://localhost:8003/health  # Mirth Simulator

# Check RabbitMQ Management UI (optional)
open http://localhost:15672  # guest/guest
```

### 3. Import Postman Collections

1. Open Postman
2. Click **Import** button
3. Import these two files:
   - `Healthcare_Interoperability_POC.postman_collection.json`
   - `Healthcare_POC_Environment.postman_environment.json`
4. Select the **"Healthcare POC Environment"** in the top-right corner

### 4. Test the System

Start with these basic tests in Postman:

1. **Get API Documentation**: `GET {{api_gateway_url}}/`
2. **Health Check**: `GET {{api_gateway_url}}/health`
3. **Create Patient**: `POST {{api_gateway_url}}/patients` (use the example data)
4. **Get All Patients**: `GET {{patient_service_url}}/patients`

## 📦 Services

| Service | Port | Description |
|---------|------|-------------|
| **API Gateway** | 8000 | External API endpoint with sync/async routing |
| **Patient Service** | 8001 | Patient records management with SQLite |
| **Appointment Service** | 8002 | Appointment scheduling with SQLite |
| **Mirth Simulator** | 8003 | Middleware for transformation and routing |
| **RabbitMQ** | 5672 | Message broker for async communication |
| **RabbitMQ Management** | 15672 | Web UI for RabbitMQ (guest/guest) |

## 🔧 Configuration

### Environment Variables
Edit `.env` file to configure the system:

```bash
# Integration Mode: sync | async
INTEGRATION_MODE=sync

# Service Ports
API_GATEWAY_PORT=8000
PATIENT_SERVICE_PORT=8001
APPOINTMENT_SERVICE_PORT=8002
MIRTH_SIMULATOR_PORT=8003
```

### Switching Integration Modes

**Sync Mode:**
```bash
# Update .env file
echo "INTEGRATION_MODE=sync" > .env

# Restart services
docker compose down
docker compose up -d
```

**Async Mode:**
```bash
# Update .env file
echo "INTEGRATION_MODE=async" > .env

# Restart services
docker compose down
docker compose up -d
```

## 🧪 Testing Examples

### Patient Management

#### Create Patient (Sync Mode)
```bash
curl -X POST http://localhost:8000/patients \
  -H 'Content-Type: application/json' \
  -d '{
    "first_name": "Omar",
    "last_name": "Taha",
    "date_of_birth": "1999-08-26",
    "gender": "male",
    "email": "omartaha.tech7@gmail.com",
    "phone": "+1-555-0123"
  }'
```

#### Create Patient (Async Mode)
```bash
# Same request, but response indicates async processing```bash
curl -X POST http://localhost:8000/patients \
  -H 'Content-Type: application/json' \
  -d '{
    "first_name": "Sarah",
    "last_name": "Johnson",
    "date_of_birth": "1985-03-12",
    "gender": "female",
    "email": "sarah.johnson@example.com",
    "phone": "+1-555-0456"
  }'
```

#### Get All Patients
```bash
curl http://localhost:8001/patients
```

#### Get Specific Patient
```bash
curl http://localhost:8001/patients/1
```

### Appointment Management

#### Create Appointment (Sync Mode)
```bash
curl -X POST http://localhost:8000/appointments \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "appointment_date": "2024-02-15T10:00:00Z",
    "service_type": "General Consultation",
    "status": "scheduled"
  }'
```

#### Create Appointment (Async Mode)
```bash
# Same request, async processing
curl -X POST http://localhost:8000/appointments \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "appointment_date": "2024-02-20T14:30:00Z",
    "service_type": "Follow-up",
    "status": "scheduled"
  }'
```

#### Get Patient Appointments
```bash
curl http://localhost:8002/appointments/patient/1
```

### Middleware Testing

#### Test FHIR Transformation
```bash
# Transform patient data to FHIR format
curl -X POST http://localhost:8003/transform/patient \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Test",
    "last_name": "Patient",
    "date_of_birth": "1980-05-10",
    "gender": "female",
    "email": "test@example.com"
  }'
```

#### Check Mirth Status
```bash
curl http://localhost:8003/status
```

### System Health Checks
```bash
# Check all service health
curl http://localhost:8000/health  # API Gateway
curl http://localhost:8001/health  # Patient Service
curl http://localhost:8002/health  # Appointment Service
curl http://localhost:8003/health  # Mirth Simulator

# Check current configuration
curl http://localhost:8000/config
```

## 🔍 Monitoring and Debugging

### View Logs
```bash
# View all service logs
docker compose logs -f

# View specific service logs
docker compose logs -f api-gateway
docker compose logs -f mirth-simulator
docker compose logs -f rabbitmq
```

### RabbitMQ Management
- URL: http://localhost:15672
- Username: `guest`
- Password: `guest`

Monitor queues, exchanges, and message flow in the web interface.

### Database Access
```bash
# Access patient database
docker exec -it healthcare-patient-service sqlite3 /app/data/patients.db

# Access appointment database
docker exec -it healthcare-appointment-service sqlite3 /app/data/appointments.db
```

## 🏥 FHIR Transformation Examples

The Mirth Simulator transforms standard JSON to FHIR-like format:

### Patient Transformation
**Input:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "date_of_birth": "1990-01-15",
  "gender": "male",
  "email": "john.doe@example.com"
}
```

**FHIR Output:**
```json
{
  "resourceType": "Patient",
  "name": [{
    "family": "Taha",
    "given": ["Omar"]
  }],
  "birthDate": "1999-08-26",
  "gender": "male",
  "telecom": [{
    "system": "email",
    "value": "omartaha.tech7@gmail.com"
  }],
  "meta": {
    "source": "mirth-simulator",
    "transformedAt": "2024-01-01T00:00:00Z"
  }
}
```

## 🛠 Development

### Project Structure
```
Interoperability_POC/
├── api-gateway/          # API Gateway service
├── patient-service/      # Patient management service
├── appointment-service/  # Appointment management service
├── mirth-simulator/      # Middleware transformation service
├── shared/              # Shared configuration and models
├── docker-compose.yml   # Docker orchestration
├── .env                # Environment configuration
└── README.md           # This file
```

### Adding New Services
1. Create service directory with `main.py`, `requirements.txt`, and `Dockerfile`
2. Add service to `docker-compose.yml`
3. Update shared configuration if needed
4. Add health checks and logging

### Extending Transformations
1. Add new transformation methods to `mirth-simulator/main.py`
2. Update FHIR models in `shared/config.py`
3. Add routing logic for new message types

## 🚨 Troubleshooting

### Common Issues

**Services not starting:**
```bash
# Check Docker resources
docker system df
docker system prune

# Rebuild images
docker compose build --no-cache
```

**RabbitMQ connection issues:**
```bash
# Check RabbitMQ status
docker compose logs rabbitmq

# Restart RabbitMQ
docker compose restart rabbitmq
```

**Database issues:**
```bash
# Check database logs
docker compose logs postgres

# Reset database
docker compose down -v
docker compose up -d
```

**Port conflicts:**
```bash
# Check what's using the ports
lsof -i :8000
lsof -i :5672

# Stop conflicting services or change ports in .env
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

## 📊 Default Test Data

**Main Branch**: Uses example.com domain for privacy compliance
1. **Kesava Senapathi** - kesava@example.com
2. **Haya Bohassan** - haya@example.com

**AWS Integration Branch**: Uses original test data
- **Kesava Senapathi**: kesava.senapathi@bupa.com.sa
- **Haya Bohassan**: Haya.Bohassan@bupa.com.sa

## 🎯 Next Steps

### For Main Branch Users
1. **Explore the Postman collection** - Test all endpoints
2. **Try both sync and async modes** - See the difference in processing
3. **Monitor RabbitMQ** - Watch message processing in real-time
4. **Check the logs** - Understand the data flow
5. **Customize the data** - Add your own test cases
6. **Deploy to cloud** - Switch to `aws-integration` branch

### For AWS Integration Branch Users
1. Test all Postman endpoints
2. Try sync/async modes  
3. Deploy to AWS using the deployment guide
4. Implement authentication & monitoring

### Common Resources
- **AWS Deployment**: For detailed AWS deployment instructions, see the [AWS Deployment Guide](AWS_DEPLOYMENT_GUIDE.md)
- **Support**: Check the service logs using `docker compose logs <service-name>` or reach out for support!

## 📈 Performance Considerations

- **Sync Mode**: Lower latency, direct response, but limited scalability
- **Async Mode**: Higher throughput, better scalability, eventual consistency
- **Database**: SQLite for development, consider PostgreSQL for production
- **Message Broker**: RabbitMQ for reliability, consider Redis Streams for speed

## 🔒 Security Notes

- Default credentials are for development only
- Implement proper authentication in production
- Use TLS/SSL for external communications
- Secure database connections and API endpoints
- Validate and sanitize all input data

## 📚 Additional Resources

- [FHIR Specification](https://www.hl7.org/fhir/)
- [Mirth Connect Documentation](https://www.nextgen.com/products-and-services/mirth-connect)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [RabbitMQ Tutorials](https://www.rabbitmq.com/tutorials.html)

---

**Built with ❤️ for Healthcare Interoperability**