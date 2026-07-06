from langgraph.graph import END
from langgraph.graph import START
from langgraph.graph import StateGraph
from langgraph.prebuilt import ToolNode

from app.graph.checkpointer import checkpointer
from app.graph.nodes.chatbot import TOOLS
from app.graph.nodes.chatbot import chatbot
from app.graph.routers.router import route_after_chatbot
from app.graph.state import AgentState
from app.graph.state import update_context_from_tools


def build_graph():
    builder = StateGraph(AgentState)

    builder.add_node("chatbot", chatbot)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_node("update_context", update_context_from_tools)

    builder.add_edge(START, "chatbot")
    builder.add_conditional_edges("chatbot", route_after_chatbot)
    builder.add_edge("tools", "update_context")
    builder.add_edge("update_context", "chatbot")

    return builder.compile(checkpointer=checkpointer)


graph = build_graph()
