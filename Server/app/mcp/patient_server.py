"""Patient MCP Server exposing patient search, prescription retrieval, and appointment scheduling capabilities."""

from datetime import datetime
import logging

from mcp.server.mcpserver import MCPServer

from app.core.database import SessionLocal
from app.services.appointment_service import appointment_service
from app.services.patient_service import patient_service
from app.services.prescription_service import prescription_service

logger = logging.getLogger(__name__)

patient_mcp_server = MCPServer("Patient MCP Server")


@patient_mcp_server.tool()
def search_patient(name: str) -> dict:
    """Search patients by name in the patient database. Returns structured patient records."""
    db = SessionLocal()
    try:
        result = patient_service.search_by_name(db, name)
        return result.model_dump(mode="json")
    finally:
        db.close()


@patient_mcp_server.tool()
def get_patient(patient_id: int) -> dict:
    """Retrieve detailed information for a specific patient by ID."""
    db = SessionLocal()
    try:
        patient = patient_service.get_by_id(db, patient_id)
        if patient is None:
            return {"patient": None, "found": False, "message": f"Patient with ID {patient_id} not found."}
        return {"patient": patient.model_dump(mode="json"), "found": True}
    finally:
        db.close()


@patient_mcp_server.tool()
def get_prescription(patient_id: int) -> dict:
    """Retrieve the latest prescription for a patient by patient ID."""
    db = SessionLocal()
    try:
        result = prescription_service.get_latest_prescription(db, patient_id)
        return result.model_dump(mode="json")
    finally:
        db.close()


@patient_mcp_server.tool()
def schedule_appointment(
    patient_id: int,
    doctor_name: str,
    appointment_date: str,
) -> dict:
    """Schedule an appointment for a patient with a doctor on a specific ISO date/time."""
    db = SessionLocal()
    try:
        dt = datetime.fromisoformat(appointment_date)
        result = appointment_service.schedule(
            db=db,
            patient_id=patient_id,
            doctor_name=doctor_name,
            appointment_date=dt,
        )
        return result.model_dump(mode="json")
    finally:
        db.close()
