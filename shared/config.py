"""
Shared configuration for the Healthcare Interoperability PoC
"""
import os
from enum import Enum
from typing import Optional


class IntegrationMode(str, Enum):
    SYNC = "sync"
    ASYNC = "async"


class Config:
    # Integration mode configuration
    INTEGRATION_MODE: IntegrationMode = IntegrationMode(
        os.getenv("INTEGRATION_MODE", "sync")
    )
    
    # Service URLs
    PATIENT_SERVICE_URL = os.getenv("PATIENT_SERVICE_URL", "http://patient-service:8001")
    APPOINTMENT_SERVICE_URL = os.getenv("APPOINTMENT_SERVICE_URL", "http://appointment-service:8002")
    MIRTH_SIMULATOR_URL = os.getenv("MIRTH_SIMULATOR_URL", "http://mirth-simulator:8003")
    
    # Message Broker Configuration
    RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")
    RABBITMQ_EXCHANGE = os.getenv("RABBITMQ_EXCHANGE", "healthcare_exchange")
    RABBITMQ_PATIENT_QUEUE = os.getenv("RABBITMQ_PATIENT_QUEUE", "patient_queue")
    RABBITMQ_APPOINTMENT_QUEUE = os.getenv("RABBITMQ_APPOINTMENT_QUEUE", "appointment_queue")
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./healthcare.db")
    
    # API Gateway
    API_GATEWAY_PORT = int(os.getenv("API_GATEWAY_PORT", "8000"))
    
    # Service Ports
    PATIENT_SERVICE_PORT = int(os.getenv("PATIENT_SERVICE_PORT", "8001"))
    APPOINTMENT_SERVICE_PORT = int(os.getenv("APPOINTMENT_SERVICE_PORT", "8002"))
    MIRTH_SIMULATOR_PORT = int(os.getenv("MIRTH_SIMULATOR_PORT", "8003"))


# Message Types for routing
class MessageType(str, Enum):
    PATIENT = "patient"
    APPOINTMENT = "appointment"


# FHIR-like data models for transformation
class FHIRPatient:
    def __init__(self, patient_data: dict):
        self.resourceType = "Patient"
        self.id = patient_data.get("id")
        self.name = [{
            "family": patient_data.get("last_name"),
            "given": [patient_data.get("first_name")]
        }]
        self.birthDate = patient_data.get("date_of_birth")
        self.gender = patient_data.get("gender")
        self.telecom = []
        if patient_data.get("email"):
            self.telecom.append({
                "system": "email",
                "value": patient_data.get("email")
            })
        if patient_data.get("phone"):
            self.telecom.append({
                "system": "phone",
                "value": patient_data.get("phone")
            })


class FHIRAppointment:
    def __init__(self, appointment_data: dict):
        self.resourceType = "Appointment"
        self.id = appointment_data.get("id")
        self.status = appointment_data.get("status", "scheduled")
        self.start = appointment_data.get("appointment_date")
        self.participant = [{
            "actor": {
                "reference": f"Patient/{appointment_data.get('patient_id')}"
            },
            "status": "accepted"
        }]
        self.serviceType = [{
            "text": appointment_data.get("service_type", "General Consultation")
        }]