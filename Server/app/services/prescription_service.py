import logging

from sqlalchemy.orm import Session

from app.repositories.prescription_repository import prescription_repository
from app.schemas.patient import PrescriptionInfo
from app.schemas.patient import PrescriptionResult

logger = logging.getLogger(__name__)


class PrescriptionService:

    def get_latest_prescription(
        self,
        db: Session,
        patient_id: int,
    ) -> PrescriptionResult:
        prescription = prescription_repository.get_latest_by_patient_id(
            db, patient_id
        )
        if prescription is None:
            logger.info("No prescription found for patient_id=%d", patient_id)
            return PrescriptionResult(prescription=None, found=False)

        info = PrescriptionInfo(
            id=prescription.id,
            patient_id=prescription.patient_id,
            medicine=prescription.medicine,
            dosage=prescription.dosage,
            instructions=prescription.instructions,
        )
        return PrescriptionResult(prescription=info, found=True)


prescription_service = PrescriptionService()
