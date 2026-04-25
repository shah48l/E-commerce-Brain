from typing import TypedDict, Optional, Annotated
from datetime import date
import operator


def merge_dict(a, b):
    """Merge two dicts — used for parallel agent findings"""
    if a is None:
        return b
    if b is None:
        return a
    return {**a, **b}


class AgentState(TypedDict):
    # Input
    session_id: str
    user_query: str
    target_date: str

    # Agent findings — merged from parallel execution
    sales_findings: Annotated[Optional[dict], merge_dict]
    inventory_findings: Annotated[Optional[dict], merge_dict]
    marketing_findings: Annotated[Optional[dict], merge_dict]
    support_findings: Annotated[Optional[dict], merge_dict]

    # Synthesis
    root_cause: Optional[str]
    similar_incidents: Optional[list]
    proposed_actions: Optional[list]
    approved_actions: Optional[list]

    # Control
    requires_approval: bool
    investigation_complete: bool
    final_response: Optional[str]