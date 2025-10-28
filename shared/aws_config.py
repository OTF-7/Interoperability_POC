"""
AWS Configuration and Utilities for Healthcare Interoperability POC
"""
import os
import boto3
import psycopg2
from psycopg2.extras import RealDictCursor
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class AWSConfig:
    """AWS Configuration and Service Clients"""
    
    def __init__(self):
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        self.access_key = os.getenv('AWS_ACCESS_KEY_ID')
        self.secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
        
        # SQS Configuration
        self.sqs_queue_url = os.getenv('AWS_SQS_QUEUE_URL')
        self.sqs_dlq_url = os.getenv('AWS_SQS_DLQ_URL')
        
        # RDS Configuration
        self.rds_endpoint = os.getenv('AWS_RDS_ENDPOINT')
        self.rds_port = int(os.getenv('AWS_RDS_PORT', '5432'))
        self.rds_db_name = os.getenv('AWS_RDS_DB_NAME', 'healthcare_poc')
        self.rds_username = os.getenv('AWS_RDS_USERNAME', 'postgres')
        self.rds_password = os.getenv('AWS_RDS_PASSWORD')
        
        # Initialize AWS clients
        self._sqs_client = None
        self._rds_connection = None
    
    @property
    def sqs_client(self):
        """Get SQS client (lazy initialization)"""
        if self._sqs_client is None:
            self._sqs_client = boto3.client(
                'sqs',
                region_name=self.region,
                aws_access_key_id=self.access_key,
                aws_secret_access_key=self.secret_key
            )
        return self._sqs_client
    
    def get_rds_connection(self):
        """Get RDS PostgreSQL connection"""
        try:
            connection = psycopg2.connect(
                host=self.rds_endpoint,
                port=self.rds_port,
                database=self.rds_db_name,
                user=self.rds_username,
                password=self.rds_password,
                cursor_factory=RealDictCursor
            )
            return connection
        except Exception as e:
            logger.error(f"Failed to connect to RDS: {e}")
            raise
    
    def send_sqs_message(self, message_body: Dict[str, Any], message_attributes: Optional[Dict] = None) -> bool:
        """Send message to SQS queue"""
        try:
            message_body_str = json.dumps(message_body)
            
            kwargs = {
                'QueueUrl': self.sqs_queue_url,
                'MessageBody': message_body_str
            }
            
            if message_attributes:
                kwargs['MessageAttributes'] = message_attributes
            
            response = self.sqs_client.send_message(**kwargs)
            logger.info(f"Message sent to SQS: {response['MessageId']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send SQS message: {e}")
            return False
    
    def receive_sqs_messages(self, max_messages: int = 10, wait_time: int = 20) -> list:
        """Receive messages from SQS queue"""
        try:
            response = self.sqs_client.receive_message(
                QueueUrl=self.sqs_queue_url,
                MaxNumberOfMessages=max_messages,
                WaitTimeSeconds=wait_time,
                MessageAttributeNames=['All']
            )
            
            messages = response.get('Messages', [])
            logger.info(f"Received {len(messages)} messages from SQS")
            return messages
            
        except Exception as e:
            logger.error(f"Failed to receive SQS messages: {e}")
            return []
    
    def delete_sqs_message(self, receipt_handle: str) -> bool:
        """Delete message from SQS queue"""
        try:
            self.sqs_client.delete_message(
                QueueUrl=self.sqs_queue_url,
                ReceiptHandle=receipt_handle
            )
            logger.info("Message deleted from SQS")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete SQS message: {e}")
            return False
    
    def is_aws_configured(self) -> bool:
        """Check if AWS is properly configured"""
        required_vars = [
            self.access_key,
            self.secret_key,
            self.sqs_queue_url,
            self.rds_endpoint,
            self.rds_password
        ]
        return all(var is not None for var in required_vars)

# Global AWS configuration instance
aws_config = AWSConfig()

class AWSMessageProcessor:
    """Process messages using AWS SQS"""
    
    def __init__(self):
        self.aws_config = aws_config
    
    async def send_async_message(self, message_type: str, data: Dict[str, Any]) -> bool:
        """Send asynchronous message to SQS"""
        message_body = {
            'message_type': message_type,
            'data': data,
            'timestamp': str(datetime.utcnow()),
            'source': 'healthcare-poc'
        }
        
        message_attributes = {
            'MessageType': {
                'StringValue': message_type,
                'DataType': 'String'
            }
        }
        
        return self.aws_config.send_sqs_message(message_body, message_attributes)
    
    def process_sqs_messages(self):
        """Process messages from SQS queue"""
        messages = self.aws_config.receive_sqs_messages()
        
        for message in messages:
            try:
                # Parse message body
                body = json.loads(message['Body'])
                message_type = body.get('message_type')
                data = body.get('data')
                
                logger.info(f"Processing message type: {message_type}")
                
                # Process based on message type
                if message_type == 'patient_created':
                    self._process_patient_message(data)
                elif message_type == 'appointment_created':
                    self._process_appointment_message(data)
                elif message_type == 'fhir_transformation':
                    self._process_fhir_message(data)
                else:
                    logger.warning(f"Unknown message type: {message_type}")
                
                # Delete message after successful processing
                self.aws_config.delete_sqs_message(message['ReceiptHandle'])
                
            except Exception as e:
                logger.error(f"Failed to process message: {e}")
                # Message will be retried or sent to DLQ based on configuration
    
    def _process_patient_message(self, data: Dict[str, Any]):
        """Process patient-related messages"""
        logger.info(f"Processing patient message: {data}")
        # Add your patient processing logic here
    
    def _process_appointment_message(self, data: Dict[str, Any]):
        """Process appointment-related messages"""
        logger.info(f"Processing appointment message: {data}")
        # Add your appointment processing logic here
    
    def _process_fhir_message(self, data: Dict[str, Any]):
        """Process FHIR transformation messages"""
        logger.info(f"Processing FHIR message: {data}")
        # Add your FHIR processing logic here

# Global message processor instance
aws_message_processor = AWSMessageProcessor()