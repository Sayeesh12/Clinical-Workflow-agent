from langchain_core.tools import tool

from app.core.database import SessionLocal
from app.services.prescription_service import prescription_service


@tool
def get_prescription(patient_id: int) -> dict:
    """Retrieve the latest prescription for a patient."""
    db = SessionLocal()
    try:
        result = prescription_service.get_latest_prescription(db, patient_id)
        return result.model_dump(mode="json")
    finally:
        db.close()
