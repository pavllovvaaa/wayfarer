from fastapi import FastAPI
from app.trips.router import router as trips_router
from contextlib import asynccontextmanager
from app.core.database import Base, engine
from app.trips import models

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title='Wayfarer API',
    description='Travel Planning Platform',
    version='1.0.0',
    lifespan=lifespan
)

app.include_router(trips_router)

@app.get('/')
async def root():
    return {
        'message': 'Welcome to Wayfarer!',
        'status': 'success',
    }

@app.get('/health')
async def health_check():
    return {
        'status': 'healthy',
    }