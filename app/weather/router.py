import httpx
from fastapi import APIRouter, HTTPException
from app.weather.client import WeatherAPIError, get_city_coordinates, get_current_weather

router = APIRouter(
    prefix="/weather",
    tags=["Weather"]
)


@router.get("/{city}")
async def get_weather(city: str):
    try:
        coordinates = await get_city_coordinates(city)

        weather = await get_current_weather(
            coordinates["latitude"],
            coordinates["longitude"]
        )

        return {
            "city": coordinates["name"],
            "country": coordinates["country"],
            "weather": weather
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except WeatherAPIError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Weather service is unavailable"
        )