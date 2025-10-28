"""
API Gateway Service for Healthcare Interoperability PoC
Handles external requests and routes them based on integration mode (sync/async)
"""
import asyncio
import json
import logging
import sys
import os
from typing import Dict, Any
from datetime import datetime

import aio_pika
import httpx
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from shared.config import Config, IntegrationMode, MessageType
from shared.aws_config import aws_config, aws_message_processor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Healthcare API Gateway", version="1.0.0")

# Pydantic models for request validation
class PatientRequest(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: str
    gender: str
    email: str = None
    phone: str = None

class AppointmentRequest(BaseModel):
    patient_id: int
    appointment_date: str
    service_type: str = "General Consultation"
    status: str = "scheduled"

# Global variables for connections
rabbitmq_connection = None
rabbitmq_channel = None

async def get_rabbitmq_connection():
    """Get or create RabbitMQ connection"""
    global rabbitmq_connection, rabbitmq_channel
    
    if rabbitmq_connection is None or rabbitmq_connection.is_closed:
        try:
            rabbitmq_connection = await aio_pika.connect_robust(Config.RABBITMQ_URL)
            rabbitmq_channel = await rabbitmq_connection.channel()
            
            # Declare exchange and queues
            exchange = await rabbitmq_channel.declare_exchange(
                Config.RABBITMQ_EXCHANGE, aio_pika.ExchangeType.DIRECT
            )
            
            patient_queue = await rabbitmq_channel.declare_queue(Config.RABBITMQ_PATIENT_QUEUE)
            appointment_queue = await rabbitmq_channel.declare_queue(Config.RABBITMQ_APPOINTMENT_QUEUE)
            
            await patient_queue.bind(exchange, MessageType.PATIENT)
            await appointment_queue.bind(exchange, MessageType.APPOINTMENT)
            
            logger.info("RabbitMQ connection established")
        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            raise HTTPException(status_code=503, detail="Message broker unavailable")
    
    return rabbitmq_connection, rabbitmq_channel

async def publish_message(message_type: MessageType, payload: Dict[str, Any]):
    """Publish message to RabbitMQ or AWS SQS"""
    try:
        # Check if AWS is configured and use SQS
        if aws_config.is_aws_configured():
            logger.info(f"Sending message to AWS SQS: {message_type}")
            message_body = {
                "type": message_type,
                "data": payload,
                "timestamp": datetime.utcnow().isoformat()
            }
            success = await aws_message_processor.send_async_message(message_type, message_body)
            if success:
                logger.info(f"Message sent to SQS successfully: {message_type}")
            else:
                logger.error(f"Failed to send message to SQS: {message_type}")
                raise HTTPException(status_code=503, detail="Failed to publish message to SQS")
            return
        
        # Fallback to RabbitMQ
        logger.info(f"Sending message to RabbitMQ: {message_type}")
        connection, channel = await get_rabbitmq_connection()
        exchange = await channel.get_exchange(Config.RABBITMQ_EXCHANGE)
        
        message = aio_pika.Message(
            json.dumps(payload).encode(),
            content_type="application/json"
        )
        
        await exchange.publish(message, routing_key=message_type)
        logger.info(f"Published {message_type} message to RabbitMQ")
        
    except Exception as e:
        logger.error(f"Failed to publish message: {e}")
        raise HTTPException(status_code=503, detail="Failed to publish message")

async def call_mirth_sync(endpoint: str, payload: Dict[str, Any]):
    """Make synchronous call to Mirth simulator"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{Config.MIRTH_SIMULATOR_URL}/{endpoint}",
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
    except httpx.RequestError as e:
        logger.error(f"Request error calling Mirth: {e}")
        raise HTTPException(status_code=503, detail="Mirth simulator unavailable")
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error calling Mirth: {e}")
        raise HTTPException(status_code=e.response.status_code, detail="Mirth simulator error")

@app.get("/")
async def root():
    """Root endpoint with API documentation"""
    return {
        "service": "Healthcare Interoperability API Gateway",
        "version": "1.0.0",
        "integration_mode": Config.INTEGRATION_MODE.value,
        "available_endpoints": {
            "health": "GET /health - Service health check",
            "patients": "POST /patients - Create a new patient",
            "appointments": "POST /appointments - Create a new appointment",
            "config": "GET /config - Get current configuration",
            "docs": "GET /docs - Interactive API documentation"
        },
        "example_usage": {
            "create_patient": {
                "method": "POST",
                "url": "/patients",
                "body": {
                    "first_name": "Omar",
                    "last_name": "Taha", 
                    "date_of_birth": "1999-08-26",
                    "gender": "male",
                    "email": "omartaha.tech7@gmail.com"
                }
            }
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "integration_mode": Config.INTEGRATION_MODE.value,
        "service": "api-gateway"
    }

@app.post("/patients")
async def create_patient(patient: PatientRequest, background_tasks: BackgroundTasks):
    """Create a new patient record"""
    payload = patient.dict()
    
    if Config.INTEGRATION_MODE == IntegrationMode.ASYNC:
        # Async mode: publish to message broker
        await publish_message(MessageType.PATIENT, payload)
        return {
            "message": "Patient creation request submitted",
            "mode": "async",
            "payload": payload
        }
    else:
        # Sync mode: call Mirth simulator directly
        result = await call_mirth_sync("process/patient", payload)
        return {
            "message": "Patient created successfully",
            "mode": "sync",
            "result": result
        }

@app.post("/appointments")
async def create_appointment(appointment: AppointmentRequest, background_tasks: BackgroundTasks):
    """Create a new appointment"""
    payload = appointment.dict()
    
    if Config.INTEGRATION_MODE == IntegrationMode.ASYNC:
        # Async mode: publish to message broker
        await publish_message(MessageType.APPOINTMENT, payload)
        return {
            "message": "Appointment creation request submitted",
            "mode": "async",
            "payload": payload
        }
    else:
        # Sync mode: call Mirth simulator directly
        result = await call_mirth_sync("process/appointment", payload)
        return {
            "message": "Appointment created successfully",
            "mode": "sync",
            "result": result
        }

@app.get("/config")
async def get_config():
    """Get current configuration"""
    return {
        "integration_mode": Config.INTEGRATION_MODE,
        "patient_service_url": Config.PATIENT_SERVICE_URL,
        "appointment_service_url": Config.APPOINTMENT_SERVICE_URL,
        "mirth_simulator_url": Config.MIRTH_SIMULATOR_URL
    }

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up connections on shutdown"""
    global rabbitmq_connection
    if rabbitmq_connection and not rabbitmq_connection.is_closed:
        await rabbitmq_connection.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=Config.API_GATEWAY_PORT)