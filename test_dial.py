import asyncio
from openai import AsyncAzureOpenAI
from app.core.config import get_settings

settings = get_settings()

client = AsyncAzureOpenAI(
    api_key=settings.DIAL_API_KEY,
    api_version=settings.DIAL_API_VERSION,
    azure_endpoint=settings.DIAL_BASE_URL
)

async def test():
    response = await client.chat.completions.create(
        model=settings.DIAL_MODEL,
        messages=[
            {"role": "user", "content": "Say hello in one sentence."}
        ]
    )
    print(response.choices[0].message.content)

asyncio.run(test())