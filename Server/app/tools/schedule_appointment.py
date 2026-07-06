from datetime import datetime

from langchain_core.tools import tool

from app.core.database import SessionLocal
from app.graph.interrupts import request_approval
from app.schemas.appointment import AppointmentScheduleResult
from app.services.appointment_service import appointment_service


@tool
def schedule_appointment(
    patient_id: int,
    doctor_name: str,
    appointment_date: str,
) -> dict:
    """Schedule an appointment. Requires human approval before execution."""
    approval = request_approval(
        action_type="schedule_appointment",
        message="Approve scheduling this appointment?",
        payload={
            "patient_id": patient_id,
            "doctor_name": doctor_name,
            "appointment_date": appointment_date,
        },
    )

    if approval != "approved":
        return AppointmentScheduleResult(
            appointment=None,
            scheduled=False,
            message="Appointment scheduling was cancelled.",
        ).model_dump(mode="json")

    db = SessionLocal()
    try:
        result = appointment_service.schedule(
            db=db,
            patient_id=patient_id,
            doctor_name=doctor_name,
            appointment_date=datetime.fromisoformat(appointment_date),
        )
        return result.model_dump(mode="json")
    finally:
        db.close()
