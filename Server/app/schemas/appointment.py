from datetime import datetime

from pydantic import BaseModel


class AppointmentInfo(BaseModel):
    id: int
    patient_id: int
    doctor_name: str
    appointment_date: datetime
    status: str


class AppointmentScheduleResult(BaseModel):
    appointment: AppointmentInfo | None
    scheduled: bool
    message: str
