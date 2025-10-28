"""
Metriport Integration for Healthcare Interoperability POC
Metriport provides a free open-source API for healthcare data exchange
"""
import os
import httpx
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class MetriportConfig:
    """Metriport API Configuration"""
    
    def __init__(self):
        # Metriport API Configuration
        self.api_key = os.getenv('METRIPORT_API_KEY', '')
        self.base_url = os.getenv('METRIPORT_BASE_URL', 'https://api.metriport.com')
        self.facility_id = os.getenv('METRIPORT_FACILITY_ID', '')
        
        # Sandbox mode for testing
        self.sandbox_mode = os.getenv('METRIPORT_SANDBOX', 'true').lower() == 'true'
        
        if self.sandbox_mode:
            self.base_url = 'https://api.sandbox.metriport.com'
    
    def is_configured(self) -> bool:
        """Check if Metriport is properly configured"""
        return bool(self.api_key and self.facility_id)

class MetriportPatient(BaseModel):
    """Metriport Patient Model"""
    id: Optional[str] = None
    firstName: str
    lastName: str
    dob: str  # YYYY-MM-DD format
    genderAtBirth: str  # M, F, or O
    personalIdentifiers: Optional[List[Dict[str, str]]] = None
    address: Optional[List[Dict[str, Any]]] = None
    contact: Optional[List[Dict[str, Any]]] = None

class MetriportIntegration:
    """Metriport Healthcare API Integration"""
    
    def __init__(self):
        self.config = MetriportConfig()
        self.client = httpx.AsyncClient(
            base_url=self.config.base_url,
            headers={
                'x-api-key': self.config.api_key,
                'Content-Type': 'application/json'
            },
            timeout=30.0
        )
    
    async def create_patient(self, patient_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a patient in Metriport"""
        try:
            # Transform our patient data to Metriport format
            metriport_patient = self._transform_to_metriport_patient(patient_data)
            
            response = await self.client.post(
                f'/medical/v1/patient',
                json=metriport_patient.dict(exclude_none=True),
                params={'facilityId': self.config.facility_id}
            )
            
            if response.status_code == 201:
                result = response.json()
                logger.info(f"Patient created in Metriport: {result.get('id')}")
                return result
            else:
                logger.error(f"Failed to create patient in Metriport: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating patient in Metriport: {e}")
            return None
    
    async def get_patient(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Get patient from Metriport"""
        try:
            response = await self.client.get(f'/medical/v1/patient/{patient_id}')
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Retrieved patient from Metriport: {patient_id}")
                return result
            else:
                logger.error(f"Failed to get patient from Metriport: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting patient from Metriport: {e}")
            return None
    
    async def get_patient_documents(self, patient_id: str) -> Optional[List[Dict[str, Any]]]:
        """Get patient documents from Metriport"""
        try:
            response = await self.client.get(f'/medical/v1/patient/{patient_id}/document')
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Retrieved {len(result.get('documents', []))} documents for patient: {patient_id}")
                return result.get('documents', [])
            else:
                logger.error(f"Failed to get patient documents: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting patient documents: {e}")
            return None
    
    async def get_patient_fhir_data(self, patient_id: str, resource_type: str = None) -> Optional[Dict[str, Any]]:
        """Get patient FHIR data from Metriport"""
        try:
            params = {}
            if resource_type:
                params['resourceType'] = resource_type
            
            response = await self.client.get(
                f'/medical/v1/patient/{patient_id}/fhir',
                params=params
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Retrieved FHIR data for patient: {patient_id}")
                return result
            else:
                logger.error(f"Failed to get FHIR data: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting FHIR data: {e}")
            return None
    
    async def start_document_query(self, patient_id: str) -> bool:
        """Start document query for patient"""
        try:
            response = await self.client.post(
                f'/medical/v1/patient/{patient_id}/document/query',
                params={'facilityId': self.config.facility_id}
            )
            
            if response.status_code == 202:
                logger.info(f"Document query started for patient: {patient_id}")
                return True
            else:
                logger.error(f"Failed to start document query: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error starting document query: {e}")
            return False
    
    def _transform_to_metriport_patient(self, patient_data: Dict[str, Any]) -> MetriportPatient:
        """Transform our patient data to Metriport format"""
        # Extract basic info
        first_name = patient_data.get('first_name', '')
        last_name = patient_data.get('last_name', '')
        
        # Handle date of birth
        dob = patient_data.get('date_of_birth', '')
        if isinstance(dob, str) and len(dob) == 10:  # YYYY-MM-DD format
            dob_formatted = dob
        else:
            # Default to a sample date if not provided
            dob_formatted = '1990-01-01'
        
        # Handle gender
        gender = patient_data.get('gender', 'M').upper()
        if gender not in ['M', 'F', 'O']:
            gender = 'M'
        
        # Handle address
        address = []
        if patient_data.get('address'):
            address.append({
                'addressLine1': patient_data.get('address', ''),
                'city': patient_data.get('city', ''),
                'state': patient_data.get('state', ''),
                'zip': patient_data.get('zip_code', ''),
                'country': 'USA'
            })
        
        # Handle contact
        contact = []
        if patient_data.get('email'):
            contact.append({
                'phone': patient_data.get('phone', ''),
                'email': patient_data.get('email', '')
            })
        
        # Handle personal identifiers (SSN, MRN, etc.)
        personal_identifiers = []
        if patient_data.get('ssn'):
            personal_identifiers.append({
                'type': 'ssn',
                'value': patient_data.get('ssn')
            })
        
        return MetriportPatient(
            firstName=first_name,
            lastName=last_name,
            dob=dob_formatted,
            genderAtBirth=gender,
            personalIdentifiers=personal_identifiers if personal_identifiers else None,
            address=address if address else None,
            contact=contact if contact else None
        )
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()

# Global Metriport integration instance
metriport_integration = MetriportIntegration()

class MetriportWebhookHandler:
    """Handle Metriport webhooks for real-time updates"""
    
    @staticmethod
    def handle_document_webhook(webhook_data: Dict[str, Any]) -> bool:
        """Handle document-related webhooks"""
        try:
            webhook_type = webhook_data.get('type')
            patient_id = webhook_data.get('patientId')
            
            logger.info(f"Received Metriport webhook: {webhook_type} for patient: {patient_id}")
            
            if webhook_type == 'medical.document-download':
                # Handle document download completion
                documents = webhook_data.get('documents', [])
                logger.info(f"Documents downloaded for patient {patient_id}: {len(documents)} documents")
                
            elif webhook_type == 'medical.document-conversion':
                # Handle document conversion completion
                logger.info(f"Document conversion completed for patient: {patient_id}")
                
            elif webhook_type == 'medical.consolidated-data':
                # Handle consolidated data availability
                logger.info(f"Consolidated data available for patient: {patient_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error handling Metriport webhook: {e}")
            return False

# Global webhook handler
metriport_webhook_handler = MetriportWebhookHandler()