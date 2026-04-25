import json
import redis.asyncio as redis
from app.core.config import get_settings

settings = get_settings()


class ShortTermMemory:
    def __init__(self):
        self.client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        self.ttl = 3600  # 1 hour session expiry

    async def save_session(
        self,
        session_id: str,
        data: dict
    ) -> None:
        """Save investigation state for a session"""
        await self.client.setex(
            f"session:{session_id}",
            self.ttl,
            json.dumps(data)
        )

    async def get_session(
        self,
        session_id: str
    ) -> dict | None:
        """Retrieve session state"""
        data = await self.client.get(f"session:{session_id}")
        return json.loads(data) if data else None

    async def update_session(
        self,
        session_id: str,
        updates: dict
    ) -> None:
        """Merge updates into existing session"""
        existing = await self.get_session(session_id) or {}
        existing.update(updates)
        await self.save_session(session_id, existing)

    async def save_agent_findings(
        self,
        session_id: str,
        agent_name: str,
        findings: dict
    ) -> None:
        """Save individual agent findings"""
        await self.client.setex(
            f"findings:{session_id}:{agent_name}",
            self.ttl,
            json.dumps(findings)
        )

    async def get_agent_findings(
        self,
        session_id: str,
        agent_name: str
    ) -> dict | None:
        """Retrieve specific agent findings"""
        data = await self.client.get(
            f"findings:{session_id}:{agent_name}"
        )
        return json.loads(data) if data else None

    async def get_all_findings(
        self,
        session_id: str
    ) -> dict:
        """Get all agent findings for synthesis"""
        agents = ["sales", "inventory", "marketing", "support"]
        findings = {}
        for agent in agents:
            data = await self.get_agent_findings(session_id, agent)
            if data:
                findings[agent] = data
        return findings

    async def delete_session(self, session_id: str) -> None:
        """Clean up session data"""
        await self.client.delete(f"session:{session_id}")

    async def close(self) -> None:
        await self.client.aclose()


# Singleton instance
short_term_memory = ShortTermMemory()