from langgraph.prebuilt import tools_condition

from app.graph.state import AgentState


def route_after_chatbot(state: AgentState) -> str:
    return tools_condition(state)
