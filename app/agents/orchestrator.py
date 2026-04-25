from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from app.agents.state import AgentState
from app.agents.nodes import (
    sales_node,
    inventory_node,
    marketing_node,
    support_node,
    synthesis_node,
    memory_node,
    action_proposal_node,
    response_node
)


def create_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("sales_agent", sales_node)
    workflow.add_node("inventory_agent", inventory_node)
    workflow.add_node("marketing_agent", marketing_node)
    workflow.add_node("support_agent", support_node)
    workflow.add_node("synthesis", synthesis_node)
    workflow.add_node("memory_retrieval", memory_node)
    workflow.add_node("action_proposal", action_proposal_node)
    workflow.add_node("response_formatter", response_node)

    workflow.set_entry_point("sales_agent")

    workflow.add_edge("sales_agent", "inventory_agent")
    workflow.add_edge("inventory_agent", "marketing_agent")
    workflow.add_edge("marketing_agent", "support_agent")
    workflow.add_edge("support_agent", "synthesis")
    workflow.add_edge("synthesis", "memory_retrieval")
    workflow.add_edge("memory_retrieval", "action_proposal")
    workflow.add_edge("action_proposal", "response_formatter")
    workflow.add_edge("response_formatter", END)

    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)


investigation_graph = create_graph()