from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
import os
import logging
from typing import Dict, Any, Optional
from metriport_integration import metriport_integration, metriport_webhook_handler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('middleware_service')

app = FastAPI(
    title="Healthcare Middleware Integration Service",
    description="Integration service for external healthcare platforms and APIs",
    version="1.0.0"
)

class PatientData(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: str
    gender: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[Dict[str, Any]] = None

class WebhookData(BaseModel):
    type: str
    data: Dict[str, Any]

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "middleware-integration",
        "version": "1.0.0",
        "integrations": {
            "metriport": bool(os.getenv("METRIPORT_API_KEY")),
            "openfda": True  # Always available, no API key required
        }
    }

@app.post("/metriport/patients")
async def create_metriport_patient(patient_data: PatientData):
    """Create a patient in Metriport"""
    try:
        if not os.getenv("METRIPORT_API_KEY"):
            raise HTTPException(status_code=400, detail="Metriport API key not configured")
        
        result = await metriport_integration.create_patient(patient_data.dict())
        logger.info(f"Created Metriport patient: {result.get('id')}")
        return result
    except Exception as e:
        logger.error(f"Error creating Metriport patient: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metriport/patients/{patient_id}")
async def get_metriport_patient(patient_id: str):
    """Get patient data from Metriport"""
    try:
        if not os.getenv("METRIPORT_API_KEY"):
            raise HTTPException(status_code=400, detail="Metriport API key not configured")
        
        result = await metriport_integration.get_patient(patient_id)
        return result
    except Exception as e:
        logger.error(f"Error getting Metriport patient {patient_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/metriport/patients/{patient_id}/documents/query")
async def start_document_query(patient_id: str, background_tasks: BackgroundTasks):
    """Start document query for a patient"""
    try:
        if not os.getenv("METRIPORT_API_KEY"):
            raise HTTPException(status_code=400, detail="Metriport API key not configured")
        
        # Start the query in the background
        background_tasks.add_task(metriport_integration.start_document_query, patient_id)
        
        return {
            "status": "started",
            "patient_id": patient_id,
            "message": "Document query initiated. Check webhooks for updates."
        }
    except Exception as e:
        logger.error(f"Error starting document query for patient {patient_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metriport/patients/{patient_id}/fhir")
async def get_patient_fhir_data(patient_id: str):
    """Get FHIR data for a patient"""
    try:
        if not os.getenv("METRIPORT_API_KEY"):
            raise HTTPException(status_code=400, detail="Metriport API key not configured")
        
        result = await metriport_integration.get_patient_fhir_data(patient_id)
        return result
    except Exception as e:
        logger.error(f"Error getting FHIR data for patient {patient_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/webhooks/metriport")
async def handle_metriport_webhook(webhook_data: WebhookData):
    """Handle Metriport webhook notifications"""
    try:
        logger.info(f"Received Metriport webhook: {webhook_data.type}")
        
        success = metriport_webhook_handler.handle_document_webhook(webhook_data.dict())
        
        if success:
            return {"status": "processed", "type": webhook_data.type}
        else:
            raise HTTPException(status_code=400, detail="Failed to process webhook")
            
    except Exception as e:
        logger.error(f"Error processing Metriport webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/openfda/drugs/{drug_name}")
async def get_drug_info(drug_name: str):
    """Get drug information from OpenFDA API"""
    try:
        import httpx
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.fda.gov/drug/label.json?search=openfda.brand_name:{drug_name}&limit=1"
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "drug_name": drug_name,
                    "data": data,
                    "source": "OpenFDA"
                }
            else:
                raise HTTPException(status_code=404, detail=f"Drug '{drug_name}' not found")
                
    except Exception as e:
        logger.error(f"Error getting drug info for {drug_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "service": "Healthcare Middleware Integration",
        "version": "1.0.0",
        "description": "Integration service for external healthcare platforms",
        "endpoints": {
            "health": "/health",
            "metriport_patients": "/metriport/patients",
            "metriport_webhooks": "/webhooks/metriport",
            "openfda_drugs": "/openfda/drugs/{drug_name}",
            "docs": "/docs"
        },
        "integrations": [
            "Metriport (Healthcare API)",
            "OpenFDA (Drug Information)",
            "FHIR R4 Support"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)