from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from app.db.session import engine
from app.core.config import settings
from app.api.v1 import habits
from app.api.v1 import users
from app.api.v1 import auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    print('FastAPI started')
    async with engine.begin() as conn:
        await conn.execute(text("SELECT 1"))
        print("DB connection OK")
    yield
    await engine.dispose()
    print('FastAPI stopped')


app = FastAPI(
    lifespan=lifespan,
    title=settings.APP_NAME,
)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(habits.router)


@app.get('/')
async def root():
    return {'message': settings.APP_NAME}
