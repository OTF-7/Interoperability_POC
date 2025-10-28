# Middleware Platform Integration

This directory contains integrations with various middleware platforms for healthcare data exchange and processing.

## Available Integrations

### 1. Metriport Integration

**Metriport** is an open-source API for healthcare data that provides comprehensive patient medical data access. <mcreference link="https://www.metriport.com" index="4">4</mcreference>

#### Features:
- **Free Open-Source**: Complete transparency with public GitHub repository
- **FHIR R4 Support**: Industry-standard healthcare data format
- **Comprehensive Data**: EHR data, lab results, medications, imaging, and more
- **Real-time Access**: Get patient data in seconds, not weeks
- **HIPAA Compliant**: SOC 2 Type II certified with enterprise-grade security
- **Provider Dashboard**: No-code solution for medical record access

#### Setup Instructions:

1. **Sign up for Metriport**:
   ```bash
   # Visit https://www.metriport.com to create an account
   # Get your API key and facility ID from the dashboard
   ```

2. **Configure Environment Variables**:
   ```bash
   # Add to your .env file
   METRIPORT_API_KEY=your_api_key_here
   METRIPORT_FACILITY_ID=your_facility_id_here
   METRIPORT_SANDBOX=true  # Set to false for production
   METRIPORT_BASE_URL=https://api.sandbox.metriport.com  # Sandbox URL
   ```

3. **Install Dependencies**:
   ```bash
   pip install httpx pydantic
   ```

4. **Integration Usage**:
   ```python
   from middleware_integration.metriport_integration import metriport_integration
   
   # Create a patient
   patient_data = {
       "first_name": "Omar",
       "last_name": "Taha",
       "date_of_birth": "1990-05-15",
       "gender": "M",
       "email": "omartaha.tech7@gmail.com"
   }
   
   result = await metriport_integration.create_patient(patient_data)
   ```

#### Benefits:
- **Cost-Effective**: Free for qualifying healthcare organizations
- **Rapid Integration**: Get up and running in hours, not months
- **Comprehensive Coverage**: Access to largest health information networks
- **Developer-Friendly**: Extensive documentation and SDK support

### 2. Other Free Middleware Options

#### A. OpenFDA API
- **Purpose**: Access FDA drug, device, and food data
- **Cost**: Completely free
- **Use Case**: Drug information, adverse events, recalls
- **Documentation**: https://open.fda.gov/apis/

#### B. FHIR Test Servers
- **Purpose**: Testing FHIR implementations
- **Cost**: Free for development/testing
- **Providers**: 
  - Hapi FHIR Test Server
  - Microsoft FHIR Server
  - Google Cloud Healthcare API (free tier)

#### C. HL7 FHIR Connectathon Resources
- **Purpose**: Interoperability testing
- **Cost**: Free community resources
- **Use Case**: Testing FHIR implementations

## Integration Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Healthcare    │    │    Middleware    │    │   External      │
│   POC System    │◄──►│   Integration    │◄──►│   Platforms     │
│                 │    │                  │    │                 │
│ • API Gateway   │    │ • Metriport      │    │ • EHR Systems   │
│ • Patient Svc   │    │ • OpenFDA        │    │ • HIE Networks  │
│ • Appointment   │    │ • FHIR Servers   │    │ • Lab Systems   │
│ • Mirth Sim     │    │ • Custom APIs    │    │ • Imaging       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Configuration

### Environment Variables

```bash
# Metriport Configuration
METRIPORT_API_KEY=your_metriport_api_key
METRIPORT_FACILITY_ID=your_facility_id
METRIPORT_SANDBOX=true
METRIPORT_BASE_URL=https://api.sandbox.metriport.com

# OpenFDA Configuration (no API key required)
OPENFDA_BASE_URL=https://api.fda.gov

# Custom Middleware Settings
MIDDLEWARE_ENABLED=true
MIDDLEWARE_TIMEOUT=30
MIDDLEWARE_RETRY_COUNT=3
```

### Docker Integration

Add middleware services to your Docker Compose:

```yaml
# Add to docker-compose.yml
services:
  middleware-processor:
    build: 
      context: ./middleware-integration
      dockerfile: Dockerfile
    environment:
      - METRIPORT_API_KEY=${METRIPORT_API_KEY}
      - METRIPORT_FACILITY_ID=${METRIPORT_FACILITY_ID}
      - METRIPORT_SANDBOX=${METRIPORT_SANDBOX}
    networks:
      - healthcare-network
```

## Usage Examples

### 1. Patient Data Synchronization

```python
# Sync patient data with external EHR via Metriport
async def sync_patient_data(patient_id: str):
    # Get patient from our system
    local_patient = await get_local_patient(patient_id)
    
    # Create/update in Metriport
    metriport_patient = await metriport_integration.create_patient(local_patient)
    
    # Query for external documents
    await metriport_integration.start_document_query(metriport_patient['id'])
    
    # Get FHIR data
    fhir_data = await metriport_integration.get_patient_fhir_data(metriport_patient['id'])
    
    return fhir_data
```

### 2. Real-time Data Updates

```python
# Handle webhook notifications from Metriport
@app.post("/webhooks/metriport")
async def handle_metriport_webhook(webhook_data: dict):
    success = metriport_webhook_handler.handle_document_webhook(webhook_data)
    
    if success:
        # Process the updated data
        patient_id = webhook_data.get('patientId')
        await process_updated_patient_data(patient_id)
    
    return {"status": "processed"}
```

### 3. Drug Information Lookup

```python
# Use OpenFDA API for drug information
async def get_drug_info(drug_name: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.fda.gov/drug/label.json?search=openfda.brand_name:{drug_name}"
        )
        return response.json()
```

## Security Considerations

1. **API Key Management**: Store API keys securely in environment variables
2. **Data Encryption**: All data transmission is encrypted via HTTPS
3. **Access Control**: Implement proper authentication and authorization
4. **Audit Logging**: Log all middleware interactions for compliance
5. **Rate Limiting**: Respect API rate limits to avoid service disruption

## Monitoring and Logging

```python
# Add comprehensive logging
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger('middleware_integration')
```

## Troubleshooting

### Common Issues:

1. **API Key Invalid**: Verify your Metriport API key and facility ID
2. **Rate Limiting**: Implement exponential backoff for API calls
3. **Data Format Issues**: Ensure data conforms to FHIR R4 standards
4. **Network Timeouts**: Increase timeout values for large data transfers

### Support Resources:

- **Metriport Documentation**: https://docs.metriport.com
- **Metriport GitHub**: https://github.com/metriport/metriport
- **FHIR Specification**: https://hl7.org/fhir/
- **OpenFDA Documentation**: https://open.fda.gov/apis/

## Next Steps

1. **Production Setup**: Configure production API keys and endpoints
2. **Data Mapping**: Create mappings between your data model and FHIR
3. **Webhook Implementation**: Set up webhook endpoints for real-time updates
4. **Monitoring**: Implement comprehensive monitoring and alerting
5. **Compliance**: Ensure all integrations meet healthcare compliance requirements