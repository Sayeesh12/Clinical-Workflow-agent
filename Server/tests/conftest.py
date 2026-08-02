import pytest
from datetime import date, datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.patient import Patient
from app.models.prescription import Prescription
from app.models.appointment import Appointment


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    session = TestingSessionLocal()

    # Seed initial test patient data
    patient1 = Patient(
        id=1,
        full_name="Rahul Sharma",
        dob=date(1990, 5, 15),
        email="rahul.sharma@example.com",
        phone="+15550192",
    )
    patient2 = Patient(
        id=2,
        full_name="Rahul Verma",
        dob=date(1985, 8, 20),
        email="rahul.verma@example.com",
        phone="+15550193",
    )
    session.add_all([patient1, patient2])
    session.commit()

    # Seed initial test prescription data
    prescription = Prescription(
        id=1,
        patient_id=1,
        medicine="Amoxicillin",
        dosage="500mg",
        instructions="Take 1 tablet every 8 hours after meals.",
    )
    session.add(prescription)
    session.commit()

    try:
        yield session
    finally:
        session.close()
