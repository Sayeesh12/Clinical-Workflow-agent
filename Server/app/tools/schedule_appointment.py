from langchain_core.tools import tool

from app.graph.interrupts import request_approval
from app.mcp.client import mcp_client
from app.schemas.appointment import AppointmentScheduleResult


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

    return mcp_client.call_tool(
        "patient",
        "schedule_appointment",
        {
            "patient_id": patient_id,
            "doctor_name": doctor_name,
            "appointment_date": appointment_date,
        },
    )
