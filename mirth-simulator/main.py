"""
Mirth Simulator - Healthcare Interoperability Middleware
Simulates an interoperability platform like Mirth Connect or MuleSoft
Handles message transformation and routing
"""
import asyncio
import json
import logging
import sys
import os
from typing import Dict, Any

import aio_pika
import httpx
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from shared.config import Config, MessageType, FHIRPatient, FHIRAppointment

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Mirth Simulator", version="1.0.0")

# Pydantic models for requests
class ProcessRequest(BaseModel):
    data: Dict[str, Any]
    message_type: str = None

# Global variables for RabbitMQ
rabbitmq_connection = None
rabbitmq_channel = None

class MessageTransformer:
    """Handles message transformation to FHIR-like format"""
    
    @staticmethod
    def transform_patient(patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Transform patient data to FHIR-like format"""
        try:
            fhir_patient = FHIRPatient(patient_data)
            transformed = {
                "resourceType": fhir_patient.resourceType,
                "id": fhir_patient.id,
                "name": fhir_patient.name,
                "birthDate": fhir_patient.birthDate,
                "gender": fhir_patient.gender,
                "telecom": fhir_patient.telecom,
                "meta": {
                    "source": "mirth-simulator",
                    "transformedAt": "2024-01-01T00:00:00Z"
                }
            }
            logger.info("Transformed patient data to FHIR format")
            return transformed
        except Exception as e:
            logger.error(f"Error transforming patient data: {e}")
            return patient_data
    
    @staticmethod
    def transform_appointment(appointment_data: Dict[str, Any]) -> Dict[str, Any]:
        """Transform appointment data to FHIR-like format"""
        try:
            fhir_appointment = FHIRAppointment(appointment_data)
            transformed = {
                "resourceType": fhir_appointment.resourceType,
                "id": fhir_appointment.id,
                "status": fhir_appointment.status,
                "start": fhir_appointment.start,
                "participant": fhir_appointment.participant,
                "serviceType": fhir_appointment.serviceType,
                "meta": {
                    "source": "mirth-simulator",
                    "transformedAt": "2024-01-01T00:00:00Z"
                }
            }
            logger.info("Transformed appointment data to FHIR format")
            return transformed
        except Exception as e:
            logger.error(f"Error transforming appointment data: {e}")
            return appointment_data

class MessageRouter:
    """Handles routing messages to appropriate downstream services"""
    
    @staticmethod
    async def route_to_patient_service(data: Dict[str, Any]) -> Dict[str, Any]:
        """Route message to patient service"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{Config.PATIENT_SERVICE_URL}/patients",
                    json=data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                logger.info(f"Successfully routed to patient service: {result.get('id')}")
                return result
        except Exception as e:
            logger.error(f"Error routing to patient service: {e}")
            raise HTTPException(status_code=503, detail="Patient service unavailable")
    
    @staticmethod
    async def route_to_appointment_service(data: Dict[str, Any]) -> Dict[str, Any]:
        """Route message to appointment service"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{Config.APPOINTMENT_SERVICE_URL}/appointments",
                    json=data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                logger.info(f"Successfully routed to appointment service: {result.get('id')}")
                return result
        except Exception as e:
            logger.error(f"Error routing to appointment service: {e}")
            raise HTTPException(status_code=503, detail="Appointment service unavailable")

async def get_rabbitmq_connection():
    """Get or create RabbitMQ connection"""
    global rabbitmq_connection, rabbitmq_channel
    
    if rabbitmq_connection is None or rabbitmq_connection.is_closed:
        try:
            rabbitmq_connection = await aio_pika.connect_robust(Config.RABBITMQ_URL)
            rabbitmq_channel = await rabbitmq_connection.channel()
            logger.info("RabbitMQ connection established in Mirth simulator")
        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            raise HTTPException(status_code=503, detail="Message broker unavailable")
    
    return rabbitmq_connection, rabbitmq_channel

async def process_message(message_type: MessageType, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Process and route message based on type"""
    try:
        if message_type == MessageType.PATIENT:
            # Transform patient data
            transformed_data = MessageTransformer.transform_patient(payload)
            # Route to patient service
            result = await MessageRouter.route_to_patient_service(payload)  # Use original for service
            return {
                "original": payload,
                "transformed": transformed_data,
                "routed_result": result,
                "message_type": message_type
            }
        
        elif message_type == MessageType.APPOINTMENT:
            # Transform appointment data
            transformed_data = MessageTransformer.transform_appointment(payload)
            # Route to appointment service
            result = await MessageRouter.route_to_appointment_service(payload)  # Use original for service
            return {
                "original": payload,
                "transformed": transformed_data,
                "routed_result": result,
                "message_type": message_type
            }
        
        else:
            raise HTTPException(status_code=400, detail=f"Unknown message type: {message_type}")
            
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise

async def consume_messages():
    """Consume messages from RabbitMQ queues"""
    try:
        connection, channel = await get_rabbitmq_connection()
        
        # Get queues
        patient_queue = await channel.get_queue(Config.RABBITMQ_PATIENT_QUEUE)
        appointment_queue = await channel.get_queue(Config.RABBITMQ_APPOINTMENT_QUEUE)
        
        async def process_patient_message(message: aio_pika.IncomingMessage):
            async with message.process():
                try:
                    payload = json.loads(message.body.decode())
                    logger.info(f"Processing patient message: {payload}")
                    await process_message(MessageType.PATIENT, payload)
                except Exception as e:
                    logger.error(f"Error processing patient message: {e}")
        
        async def process_appointment_message(message: aio_pika.IncomingMessage):
            async with message.process():
                try:
                    payload = json.loads(message.body.decode())
                    logger.info(f"Processing appointment message: {payload}")
                    await process_message(MessageType.APPOINTMENT, payload)
                except Exception as e:
                    logger.error(f"Error processing appointment message: {e}")
        
        # Start consuming
        await patient_queue.consume(process_patient_message)
        await appointment_queue.consume(process_appointment_message)
        
        logger.info("Started consuming messages from RabbitMQ")
        
    except Exception as e:
        logger.error(f"Error setting up message consumption: {e}")

@app.on_event("startup")
async def startup_event():
    """Initialize RabbitMQ consumers on startup"""
    asyncio.create_task(consume_messages())

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "mirth-simulator",
        "message_broker": "connected"
    }

@app.post("/process/patient")
async def process_patient_sync(payload: Dict[str, Any]):
    """Process patient message synchronously (for sync mode)"""
    try:
        result = await process_message(MessageType.PATIENT, payload)
        return {
            "message": "Patient processed successfully",
            "result": result
        }
    except Exception as e:
        logger.error(f"Error in sync patient processing: {e}")
        raise HTTPException(status_code=500, detail="Failed to process patient")

@app.post("/process/appointment")
async def process_appointment_sync(payload: Dict[str, Any]):
    """Process appointment message synchronously (for sync mode)"""
    try:
        result = await process_message(MessageType.APPOINTMENT, payload)
        return {
            "message": "Appointment processed successfully",
            "result": result
        }
    except Exception as e:
        logger.error(f"Error in sync appointment processing: {e}")
        raise HTTPException(status_code=500, detail="Failed to process appointment")

@app.post("/transform/patient")
async def transform_patient_data(payload: Dict[str, Any]):
    """Transform patient data to FHIR format (utility endpoint)"""
    try:
        transformed = MessageTransformer.transform_patient(payload)
        return {
            "original": payload,
            "transformed": transformed
        }
    except Exception as e:
        logger.error(f"Error transforming patient data: {e}")
        raise HTTPException(status_code=500, detail="Failed to transform patient data")

@app.post("/transform/appointment")
async def transform_appointment_data(payload: Dict[str, Any]):
    """Transform appointment data to FHIR format (utility endpoint)"""
    try:
        transformed = MessageTransformer.transform_appointment(payload)
        return {
            "original": payload,
            "transformed": transformed
        }
    except Exception as e:
        logger.error(f"Error transforming appointment data: {e}")
        raise HTTPException(status_code=500, detail="Failed to transform appointment data")

@app.get("/status")
async def get_status():
    """Get Mirth simulator status and statistics"""
    return {
        "service": "mirth-simulator",
        "status": "running",
        "supported_transformations": ["patient", "appointment"],
        "supported_formats": ["FHIR"],
        "routing_targets": [
            Config.PATIENT_SERVICE_URL,
            Config.APPOINTMENT_SERVICE_URL
        ]
    }

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up connections on shutdown"""
    global rabbitmq_connection
    if rabbitmq_connection and not rabbitmq_connection.is_closed:
        await rabbitmq_connection.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=Config.MIRTH_SIMULATOR_PORT)