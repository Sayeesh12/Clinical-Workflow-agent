import json
import logging

from langchain_core.messages import SystemMessage

from app.core.llm import llm
from app.graph.prompts import SYSTEM_PROMPT
from app.graph.state import AgentState
from app.tools.get_prescription import get_prescription
from app.tools.retrieve_hospital_sop import retrieve_hospital_sop
from app.tools.schedule_appointment import schedule_appointment
from app.tools.search_patient import search_patient
from app.tools.send_email import send_email

logger = logging.getLogger(__name__)

TOOLS = [
    search_patient,
    get_prescription,
    schedule_appointment,
    send_email,
    retrieve_hospital_sop,
]

llm_with_tools = llm.bind_tools(TOOLS)


def chatbot(state: AgentState) -> dict:
    messages = [SystemMessage(content=SYSTEM_PROMPT)]

    context = state.get("context", {})
    if context:
        messages.append(
            SystemMessage(
                content=f"Current session context:\n{json.dumps(context, default=str)}"
            )
        )

    messages.extend(state["messages"])
    response = llm_with_tools.invoke(messages)
    logger.debug("Chatbot response type: %s", type(response).__name__)
    return {"messages": [response]}
