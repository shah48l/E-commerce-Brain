from sqlalchemy.ext.asyncio import ( AsyncSession, create_async_engine, async_sessionmaker)
from app.core.config import get_settings


settings = get_settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    echo = False,  # Set to settings.DEBUG if you need SQL logging
    pool_size = 10, # Max persistent connection
    max_overflow = 20, # Extra connections under load 
    pool_pre_ping = True,  #Verifies the connection before use
    pool_timeout = 5,  # Don't hang forever waiting for a connection
    connect_args={"timeout": 5}  # asyncpg connect timeout in seconds
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def create_tables():
    from app.db.models import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)