from datetime import date

from pydantic import BaseModel


class PatientInfo(BaseModel):
    id: int
    full_name: str
    dob: date
    email: str
    phone: str | None = None


class PatientSearchResult(BaseModel):
    patients: list[PatientInfo]
    count: int


class PrescriptionInfo(BaseModel):
    id: int
    patient_id: int
    medicine: str
    dosage: str
    instructions: str


class PrescriptionResult(BaseModel):
    prescription: PrescriptionInfo | None
    found: bool
