import asyncio
from app.agents.orchestrator import investigation_graph


async def test():
    config = {"configurable": {"thread_id": "test-session-1"}}
    initial_state = {
        "session_id": "test-session-1",
        "user_query": "Why did sales drop on April 5th?",
        "target_date": "2025-04-05",
        "sales_findings": None,
        "inventory_findings": None,
        "marketing_findings": None,
        "support_findings": None,
        "root_cause": None,
        "similar_incidents": None,
        "proposed_actions": None,
        "approved_actions": None,
        "requires_approval": False,
        "investigation_complete": False,
        "final_response": None
    }

    print("Starting investigation...\n")
    result = await investigation_graph.ainvoke(
        initial_state,
        config=config
    )
    print(result["final_response"])


asyncio.run(test())