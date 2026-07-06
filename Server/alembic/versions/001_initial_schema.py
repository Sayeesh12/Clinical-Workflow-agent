"""Initial schema and seed data.

Revision ID: 001
Revises:
Create Date: 2026-07-05
"""

from typing import Sequence
from typing import Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "patients",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("full_name", sa.String(length=100), nullable=False),
        sa.Column("dob", sa.Date(), nullable=False),
        sa.Column("email", sa.String(length=150), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )

    op.create_table(
        "prescriptions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("patient_id", sa.Integer(), nullable=False),
        sa.Column("medicine", sa.String(length=200), nullable=False),
        sa.Column("dosage", sa.String(length=100), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["patient_id"], ["patients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "appointments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("patient_id", sa.Integer(), nullable=False),
        sa.Column("doctor_name", sa.String(length=100), nullable=False),
        sa.Column("appointment_date", sa.DateTime(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.ForeignKeyConstraint(["patient_id"], ["patients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    patients = sa.table(
        "patients",
        sa.column("id", sa.Integer),
        sa.column("full_name", sa.String),
        sa.column("dob", sa.Date),
        sa.column("email", sa.String),
        sa.column("phone", sa.String),
    )
    prescriptions = sa.table(
        "prescriptions",
        sa.column("id", sa.Integer),
        sa.column("patient_id", sa.Integer),
        sa.column("medicine", sa.String),
        sa.column("dosage", sa.String),
        sa.column("instructions", sa.Text),
    )
    appointments = sa.table(
        "appointments",
        sa.column("id", sa.Integer),
        sa.column("patient_id", sa.Integer),
        sa.column("doctor_name", sa.String),
        sa.column("appointment_date", sa.DateTime),
        sa.column("status", sa.String),
    )

    op.bulk_insert(
        patients,
        [
            {
                "id": 1,
                "full_name": "Rahul Sharma",
                "dob": "1998-04-10",
                "email": "rahul@gmail.com",
                "phone": "9876543210",
            },
            {
                "id": 2,
                "full_name": "Rahul Verma",
                "dob": "1997-11-02",
                "email": "rahulv@gmail.com",
                "phone": "9999999999",
            },
            {
                "id": 3,
                "full_name": "Priya Rao",
                "dob": "1996-01-15",
                "email": "priya@gmail.com",
                "phone": "8888888888",
            },
        ],
    )
    op.bulk_insert(
        prescriptions,
        [
            {
                "id": 1,
                "patient_id": 1,
                "medicine": "Paracetamol 500mg",
                "dosage": "Twice Daily",
                "instructions": "After Food",
            },
            {
                "id": 2,
                "patient_id": 2,
                "medicine": "Amoxicillin 250mg",
                "dosage": "Three Times Daily",
                "instructions": "Before Food",
            },
            {
                "id": 3,
                "patient_id": 3,
                "medicine": "Vitamin D",
                "dosage": "Once Daily",
                "instructions": "Morning",
            },
        ],
    )
    op.bulk_insert(
        appointments,
        [
            {
                "id": 1,
                "patient_id": 1,
                "doctor_name": "Dr. Mehta",
                "appointment_date": "2026-07-08 10:30:00",
                "status": "Scheduled",
            },
            {
                "id": 2,
                "patient_id": 2,
                "doctor_name": "Dr. Rao",
                "appointment_date": "2026-07-09 14:00:00",
                "status": "Scheduled",
            },
            {
                "id": 3,
                "patient_id": 3,
                "doctor_name": "Dr. Kumar",
                "appointment_date": "2026-07-10 09:00:00",
                "status": "Completed",
            },
        ],
    )

    for table in ("patients", "prescriptions", "appointments"):
        op.execute(
            sa.text(
                f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
                f"(SELECT COALESCE(MAX(id), 1) FROM {table}))"
            )
        )


def downgrade() -> None:
    op.drop_table("appointments")
    op.drop_table("prescriptions")
    op.drop_table("patients")
