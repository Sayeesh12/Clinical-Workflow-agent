from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.prescription import Prescription


class PrescriptionRepository:

    def get_latest_by_patient_id(
        self,
        db: Session,
        patient_id: int,
    ) -> Prescription | None:
        stmt = (
            select(Prescription)
            .where(Prescription.patient_id == patient_id)
            .order_by(Prescription.id.desc())
            .limit(1)
        )
        return db.scalars(stmt).first()


prescription_repository = PrescriptionRepository()
