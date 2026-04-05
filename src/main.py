import asyncio
from fastapi import FastAPI
from dotenv import load_dotenv

from src.presentation.api.inventory_routes import router as inventory_router
from src.presentation.api.internal_routes import router as internal_router
from src.infrastructure.database import engine, Base
from src.presentation.telegram.bot import dp, bot


from src.presentation.api.admin_routes import router as admin_router
from src.presentation.api.auth_routes import router as auth_router
from src.infrastructure.scheduler import setup_scheduler


load_dotenv()
app = FastAPI(title="Inventory AI Service")


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        # Create all tables on startup (only for skeleton/demo purposes)
        # In production, use migrations (e.g. Alembic)
        await conn.run_sync(Base.metadata.create_all)
    
    # Start Telegram bot in background
    asyncio.create_task(dp.start_polling(bot))

    # Setup and start APScheduler
    setup_scheduler()


app.include_router(inventory_router, prefix="/api/v1")
app.include_router(internal_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "ok", "timestamp": str(asyncio.get_event_loop().time())}


@app.get("/")
def read_root():
    return {"message": "Welcome to Inventory AI Service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
