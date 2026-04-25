import asyncio
from app.memory.long_term import long_term_memory
from app.db.session import AsyncSessionLocal


async def test():
    async with AsyncSessionLocal() as session:
        await long_term_memory.load_incidents_from_db(session)

    results = await long_term_memory.find_similar_incidents(
        "sales drop due to products out of stock"
    )
    for r in results:
        print(f"Score: {r['similarity_score']}")
        print(f"Title: {r['metadata']['title']}")
        print()


asyncio.run(test())