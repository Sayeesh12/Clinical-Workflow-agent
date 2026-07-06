import logging
from datetime import datetime

from sqlalchemy.orm import Session

from app.repositories.appointment_repository import appointment_repository
from app.schemas.appointment import AppointmentInfo
from app.schemas.appointment import AppointmentScheduleResult

logger = logging.getLogger(__name__)


class AppointmentService:

    def schedule(
        self,
        db: Session,
        patient_id: int,
        doctor_name: str,
        appointment_date: datetime,
    ) -> AppointmentScheduleResult:
        if not doctor_name.strip():
            raise ValueError("Doctor name cannot be empty.")

        appointment = appointment_repository.create(
            db=db,
            patient_id=patient_id,
            doctor_name=doctor_name.strip(),
            appointment_date=appointment_date,
        )
        logger.info(
            "Scheduled appointment id=%d for patient_id=%d",
            appointment.id,
            patient_id,
        )
        return AppointmentScheduleResult(
            appointment=AppointmentInfo(
                id=appointment.id,
                patient_id=appointment.patient_id,
                doctor_name=appointment.doctor_name,
                appointment_date=appointment.appointment_date,
                status=appointment.status,
            ),
            scheduled=True,
            message="Appointment scheduled successfully.",
        )


appointment_service = AppointmentService()
