from datetime import datetime

from sqlalchemy.orm import Session

from app.models.appointment import Appointment


class AppointmentRepository:

    def create(
        self,
        db: Session,
        patient_id: int,
        doctor_name: str,
        appointment_date: datetime,
        status: str = "Scheduled",
    ) -> Appointment:
        appointment = Appointment(
            patient_id=patient_id,
            doctor_name=doctor_name,
            appointment_date=appointment_date,
            status=status,
        )
        db.add(appointment)
        db.commit()
        db.refresh(appointment)
        return appointment


appointment_repository = AppointmentRepository()
