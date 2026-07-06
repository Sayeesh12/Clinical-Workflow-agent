from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.patient import Patient


class PatientRepository:

    def search_by_name(self, db: Session, name: str) -> list[Patient]:
        pattern = "%" + name.replace("%", r"\%").replace("_", r"\_") + "%"
        stmt = select(Patient).where(
            Patient.full_name.ilike(pattern)
        )
        return list(db.scalars(stmt).all())

    def get_by_id(self, db: Session, patient_id: int) -> Patient | None:
        return db.get(Patient, patient_id)


patient_repository = PatientRepository()
