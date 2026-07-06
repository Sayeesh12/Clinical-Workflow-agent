import logging

from sqlalchemy.orm import Session

from app.repositories.patient_repository import patient_repository
from app.schemas.patient import PatientInfo
from app.schemas.patient import PatientSearchResult

logger = logging.getLogger(__name__)


class PatientService:

    def search_by_name(self, db: Session, name: str) -> PatientSearchResult:
        if not name.strip():
            raise ValueError("Patient name cannot be empty.")

        patients = patient_repository.search_by_name(db, name.strip())
        patient_infos = [
            PatientInfo(
                id=p.id,
                full_name=p.full_name,
                dob=p.dob,
                email=p.email,
                phone=p.phone,
            )
            for p in patients
        ]
        logger.info("Patient search for '%s' returned %d results", name, len(patient_infos))
        return PatientSearchResult(patients=patient_infos, count=len(patient_infos))

    def get_by_id(self, db: Session, patient_id: int) -> PatientInfo | None:
        patient = patient_repository.get_by_id(db, patient_id)
        if patient is None:
            return None
        return PatientInfo(
            id=patient.id,
            full_name=patient.full_name,
            dob=patient.dob,
            email=patient.email,
            phone=patient.phone,
        )


patient_service = PatientService()
