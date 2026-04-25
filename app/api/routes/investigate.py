from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, field_validator
from typing import Optional
import uuid
from datetime import datetime
from app.core.rate_limiting import limiter
from app.agents.orchestrator import investigation_graph
from app.memory.short_term import short_term_memory

router = APIRouter(prefix="/api/v1", tags=["investigate"])


class InvestigateRequest(BaseModel):
    query: str
    target_date: str
    session_id: Optional[str] = None

    @field_validator("query")
    @classmethod
    def query_not_empty(cls, v: str) -> str:
        if not v or len(v.strip()) < 5:
            raise ValueError("Query must be at least 5 characters")
        if len(v) > 500:
            raise ValueError("Query must be under 500 characters")
        return v.strip()

    @field_validator("target_date")
    @classmethod
    def valid_date(cls, v: str) -> str:
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be YYYY-MM-DD format")
        return v


class ApproveRequest(BaseModel):
    session_id: str
    approved_action_ids: list[str]
    rejected_action_ids: list[str] = []


@router.post("/investigate")
@limiter.limit("10/minute")
async def investigate(request: Request, body: InvestigateRequest):
    session_id = body.session_id or str(uuid.uuid4())
    initial_state = {
        "session_id": session_id,
        "user_query": body.query,
        "target_date": body.target_date,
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
    config = {"configurable": {"thread_id": session_id}}
    try:
        result = await investigation_graph.ainvoke(
            initial_state, config=config
        )
        await short_term_memory.save_session(session_id, result)
        return {
            "session_id": session_id,
            "status": "completed",
            "root_cause": result.get("root_cause"),
            "proposed_actions": result.get("proposed_actions", []),
            "similar_incidents": result.get("similar_incidents", []),
            "final_response": result.get("final_response"),
            "requires_approval": result.get("requires_approval", False)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/actions/approve")
async def approve_actions(request: ApproveRequest):
    session = await short_term_memory.get_session(request.session_id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail="Session not found or expired"
        )
    proposed = session.get("proposed_actions", [])
    approved = [
        a for a in proposed
        if a["action_id"] in request.approved_action_ids
    ]
    await short_term_memory.update_session(
        request.session_id,
        {"approved_actions": approved, "status": "executed"}
    )
    return {
        "session_id": request.session_id,
        "status": "executed",
        "executed_actions": approved,
        "message": f"{len(approved)} actions approved and executed"
    }


@router.get("/session/{session_id}")
async def get_session(session_id: str):
    session = await short_term_memory.get_session(session_id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail="Session not found or expired"
        )
    return {
        "session_id": session_id,
        "status": session.get("status", "unknown"),
        "investigation_complete": session.get(
            "investigation_complete", False
        ),
        "requires_approval": session.get("requires_approval", False)
    }


@router.get("/incidents")
async def get_incidents():
    from app.db.session import AsyncSessionLocal
    from app.db.models import Incident
    from sqlalchemy import select
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Incident).order_by(Incident.incident_date.desc())
        )
        incidents = result.scalars().all()
    return {
        "total": len(incidents),
        "incidents": [
            {
                "id": i.id,
                "date": str(i.incident_date),
                "title": i.title,
                "root_cause": i.root_cause,
                "actions_taken": i.actions_taken,
                "outcome": i.outcome,
                "revenue_impact": float(i.revenue_impact or 0),
                "was_resolved": i.was_resolved
            }
            for i in incidents
        ]
    }