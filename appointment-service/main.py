"""
Appointment Service for Healthcare Interoperability PoC
Manages appointment records with SQLite database
"""
import logging
import sys
import os
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from shared.config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Appointment Service", version="1.0.0")

# Database setup
engine = create_engine(Config.DATABASE_URL.replace("healthcare.db", "appointments.db"), connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class AppointmentDB(Base):
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, nullable=False)
    appointment_date = Column(String, nullable=False)
    service_type = Column(String, default="General Consultation")
    status = Column(String, default="scheduled")
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic Models
class AppointmentCreate(BaseModel):
    patient_id: int
    appointment_date: str
    service_type: str = "General Consultation"
    status: str = "scheduled"
    notes: Optional[str] = None

class AppointmentResponse(BaseModel):
    id: int
    patient_id: int
    appointment_date: str
    service_type: str
    status: str
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AppointmentUpdate(BaseModel):
    appointment_date: Optional[str] = None
    service_type: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "appointment-service",
        "database": "connected"
    }

@app.post("/appointments", response_model=AppointmentResponse)
async def create_appointment(appointment: AppointmentCreate, db: Session = Depends(get_db)):
    """Create a new appointment"""
    try:
        db_appointment = AppointmentDB(**appointment.dict())
        db.add(db_appointment)
        db.commit()
        db.refresh(db_appointment)
        
        logger.info(f"Created appointment with ID: {db_appointment.id}")
        return db_appointment
        
    except Exception as e:
        logger.error(f"Error creating appointment: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create appointment")

@app.get("/appointments", response_model=List[AppointmentResponse])
async def get_appointments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all appointments with pagination"""
    try:
        appointments = db.query(AppointmentDB).offset(skip).limit(limit).all()
        return appointments
    except Exception as e:
        logger.error(f"Error fetching appointments: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch appointments")

@app.get("/appointments/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Get a specific appointment by ID"""
    try:
        appointment = db.query(AppointmentDB).filter(AppointmentDB.id == appointment_id).first()
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        return appointment
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching appointment {appointment_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch appointment")

@app.get("/appointments/patient/{patient_id}", response_model=List[AppointmentResponse])
async def get_appointments_by_patient(patient_id: int, db: Session = Depends(get_db)):
    """Get all appointments for a specific patient"""
    try:
        appointments = db.query(AppointmentDB).filter(AppointmentDB.patient_id == patient_id).all()
        return appointments
    except Exception as e:
        logger.error(f"Error fetching appointments for patient {patient_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch patient appointments")

@app.put("/appointments/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(appointment_id: int, appointment_update: AppointmentUpdate, db: Session = Depends(get_db)):
    """Update an appointment"""
    try:
        appointment = db.query(AppointmentDB).filter(AppointmentDB.id == appointment_id).first()
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        # Update only provided fields
        update_data = appointment_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(appointment, field, value)
        
        appointment.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(appointment)
        
        logger.info(f"Updated appointment with ID: {appointment_id}")
        return appointment
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating appointment {appointment_id}: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to update appointment")

@app.delete("/appointments/{appointment_id}")
async def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Delete an appointment"""
    try:
        appointment = db.query(AppointmentDB).filter(AppointmentDB.id == appointment_id).first()
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        db.delete(appointment)
        db.commit()
        
        logger.info(f"Deleted appointment with ID: {appointment_id}")
        return {"message": f"Appointment {appointment_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting appointment {appointment_id}: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to delete appointment")

@app.get("/appointments/status/{status}", response_model=List[AppointmentResponse])
async def get_appointments_by_status(status: str, db: Session = Depends(get_db)):
    """Get appointments by status"""
    try:
        appointments = db.query(AppointmentDB).filter(AppointmentDB.status == status).all()
        return appointments
    except Exception as e:
        logger.error(f"Error fetching appointments by status {status}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch appointments by status")

@app.patch("/appointments/{appointment_id}/status")
async def update_appointment_status(appointment_id: int, status: str, db: Session = Depends(get_db)):
    """Update appointment status"""
    try:
        appointment = db.query(AppointmentDB).filter(AppointmentDB.id == appointment_id).first()
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        appointment.status = status
        appointment.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(appointment)
        
        logger.info(f"Updated appointment {appointment_id} status to: {status}")
        return {"message": f"Appointment {appointment_id} status updated to {status}"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating appointment {appointment_id} status: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to update appointment status")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=Config.APPOINTMENT_SERVICE_PORT)