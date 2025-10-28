# Healthcare Interoperability PoC

A comprehensive healthcare interoperability system demonstrating seamless data exchange between healthcare systems using HL7 FHIR standards, microservices architecture, and both synchronous and asynchronous processing modes.

**Repository**: https://github.com/OTF-7/Interoperability_POC

## 🌟 Branch Information

- **`main`**: Complete development setup with comprehensive documentation and example data
- **`aws-integration`**: AWS cloud deployment ready version with production configurations

## 🏗 Architecture

### Synchronous Mode (Default)
```
Client → API Gateway → Mirth Simulator → Patient/Appointment Services → PostgreSQL
```

### Asynchronous Mode  
```
Client → API Gateway → RabbitMQ → Mirth Simulator → Patient/Appointment Services → PostgreSQL
```

## 🚀 Quick Start

### Prerequisites
- Docker Desktop
- Postman (for testing)

### Setup & Run
```bash
# Clone project (if needed)
git clone https://github.com/OTF-7/Interoperability_POC.git
cd Interoperability_POC

# Start all services
docker compose up -d

# Verify services are healthy (wait 2-3 minutes)
docker compose ps

# Test API Gateway
curl http://localhost:8000/
```

### Import Postman Collection
1. Import `Healthcare_Interoperability_POC.postman_collection.json`
2. Import `Healthcare_POC_Environment.postman_environment.json`
3. Select "Healthcare POC Environment"

## 🔄 Processing Modes

### Switch Between Sync/Async
Edit `.env` file:
```bash
INTEGRATION_MODE=sync    # Immediate processing
INTEGRATION_MODE=async   # Queue-based processing
```

Then restart:
```bash
docker compose restart api-gateway
```

### Monitor Async Processing
- RabbitMQ Management: http://localhost:15672 (guest/guest)

## 🌐 Service URLs
- **API Gateway**: http://localhost:8000
- **Patient Service**: http://localhost:8001
- **Appointment Service**: http://localhost:8002
- **Mirth Simulator**: http://localhost:8003

## 🧪 Testing Features

### Core API Tests (Use Postman Collection)
1. **Health Checks**: Test all service endpoints
2. **Create Patient**: POST with example data
3. **Get All Patients**: Retrieve default data (Kesava & Haya)
4. **Create Appointment**: Schedule with patient reference
5. **FHIR Transformation**: Test HL7 to FHIR conversion
6. **Async Processing**: Switch mode and test queue processing

### Advanced Features
- **AWS Integration**: Current branch includes cloud deployment configurations
- **Event-Driven Architecture**: Message-based communication
- **FHIR R4 Compliance**: Standard healthcare data format

## 🛠️ Troubleshooting

```bash
# Check logs
docker compose logs api-gateway

# Reset everything
docker compose down -v && docker compose up -d

# Check port conflicts
lsof -i :8000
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