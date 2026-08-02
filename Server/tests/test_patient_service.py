import pytest
from app.services.patient_service import patient_service
from app.services.prescription_service import prescription_service


def test_search_by_name(db_session):
    result = patient_service.search_by_name(db_session, "Rahul")
    assert result.count == 2
    assert len(result.patients) == 2
    names = [p.full_name for p in result.patients]
    assert "Rahul Sharma" in names
    assert "Rahul Verma" in names


def test_get_patient_by_id(db_session):
    patient = patient_service.get_by_id(db_session, 1)
    assert patient is not None
    assert patient.full_name == "Rahul Sharma"
    assert patient.email == "rahul.sharma@example.com"


def test_get_nonexistent_patient_by_id(db_session):
    patient = patient_service.get_by_id(db_session, 999)
    assert patient is None


def test_get_latest_prescription(db_session):
    result = prescription_service.get_latest_prescription(db_session, 1)
    assert result.found is True
    assert result.prescription is not None
    assert result.prescription.medicine == "Amoxicillin"
    assert result.prescription.dosage == "500mg"


def test_get_prescription_not_found(db_session):
    result = prescription_service.get_latest_prescription(db_session, 999)
    assert result.found is False
    assert result.prescription is None
