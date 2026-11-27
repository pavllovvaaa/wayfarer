from fastapi import FastAPI
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import setup_logging
from app.trips.router import router as trips_router
from app.users.router import router as auth_router
from app.favorites.router import router as favorites_router
from app.comments.router import router as comments_router
from app.trips.route_router import router as trip_routes_router
from app.itinerary.router import router as itinerary_router
from app.budget.router import router as budget_router
from app.trip_members.router import router as trip_members_router
from app.trip_members.invitation_router import router as invitation_router
from app.weather.router import router as weather_router

app = FastAPI(
    title="Wayfarer API",
    description="Travel Planning Platform",
    version="1.0.0"
)

setup_logging()
register_exception_handlers(app)

app.include_router(trips_router)
app.include_router(auth_router)
app.include_router(favorites_router)
app.include_router(comments_router)
app.include_router(trip_routes_router)
app.include_router(itinerary_router)
app.include_router(budget_router)
app.include_router(trip_members_router)
app.include_router(invitation_router)
app.include_router(weather_router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to Wayfarer!",
        "status": "success",
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
    }
