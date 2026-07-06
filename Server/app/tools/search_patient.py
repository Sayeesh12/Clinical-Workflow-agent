from langchain_core.tools import tool

from app.core.database import SessionLocal
from app.services.patient_service import patient_service


@tool
def search_patient(name: str) -> dict:
    """Search patients by name. Returns structured patient records."""
    db = SessionLocal()
    try:
        result = patient_service.search_by_name(db, name)
        return result.model_dump(mode="json")
    finally:
        db.close()
