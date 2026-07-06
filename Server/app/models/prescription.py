from sqlalchemy import ForeignKey
from sqlalchemy import String
from sqlalchemy import Text

from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from app.core.database import Base


class Prescription(Base):
    __tablename__ = "prescriptions"

    id: Mapped[int] = mapped_column(primary_key=True)

    patient_id: Mapped[int] = mapped_column(
        ForeignKey("patients.id")
    )

    medicine: Mapped[str] = mapped_column(
        String(200)
    )

    dosage: Mapped[str] = mapped_column(
        String(100)
    )

    instructions: Mapped[str] = mapped_column(
        Text
    )

    patient = relationship(
        "Patient",
        back_populates="prescriptions",
    )