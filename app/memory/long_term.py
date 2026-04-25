import chromadb
from chromadb.utils import embedding_functions
from datetime import date
from app.core.config import get_settings

settings = get_settings()


class LongTermMemory:
    def __init__(self):
        # Embedded ChromaDB — no separate server needed
        self.client = chromadb.PersistentClient(
            path="./chroma_db"
        )

        # Use Anthropic-compatible embeddings
        self.embedding_fn = (
            embedding_functions.DefaultEmbeddingFunction()
        )

        # Get or create incidents collection
        self.collection = self.client.get_or_create_collection(
            name="incidents",
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )

    async def store_incident(
        self,
        incident_id: int,
        title: str,
        description: str,
        root_cause: str,
        actions_taken: list,
        outcome: str,
        incident_date: str,
        affected_areas: list
    ) -> str:
        """
        Store incident in ChromaDB for semantic search.
        Returns the embedding_id.
        """
        # Combine fields into searchable document
        document = f"""
        Title: {title}
        Description: {description}
        Root Cause: {root_cause}
        Actions Taken: {', '.join([str(a) for a in actions_taken])}
        Outcome: {outcome}
        """

        embedding_id = f"incident_{incident_id}"

        self.collection.upsert(
            ids=[embedding_id],
            documents=[document],
            metadatas=[{
                "incident_id": incident_id,
                "incident_date": incident_date,
                "affected_areas": ",".join(affected_areas or []),
                "title": title
            }]
        )

        return embedding_id

    async def find_similar_incidents(
        self,
        query: str,
        n_results: int = 3
    ) -> list[dict]:
        """
        Semantic search for similar past incidents.
        This powers: 'What did we do last time?'
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=min(n_results, self.collection.count())
        )

        if not results["ids"][0]:
            return []

        similar = []
        for i, doc_id in enumerate(results["ids"][0]):
            similar.append({
                "embedding_id": doc_id,
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "similarity_score": round(
                    1 - results["distances"][0][i], 3
                )
            })

        return similar

    async def load_incidents_from_db(
        self,
        session
    ) -> None:
        """
        Bootstrap ChromaDB from PostgreSQL incidents table.
        Run once at startup.
        """
        from sqlalchemy import select
        from app.db.models import Incident

        result = await session.execute(select(Incident))
        incidents = result.scalars().all()

        if not incidents:
            return

        for incident in incidents:
            await self.store_incident(
                incident_id=incident.id,
                title=incident.title,
                description=incident.description,
                root_cause=incident.root_cause,
                actions_taken=incident.actions_taken or [],
                outcome=incident.outcome or "",
                incident_date=str(incident.incident_date),
                affected_areas=incident.affected_areas or []
            )

        print(f"  ✅ Loaded {len(incidents)} incidents into ChromaDB")


# Singleton instance
long_term_memory = LongTermMemory()