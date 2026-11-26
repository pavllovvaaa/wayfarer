import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

async def get_city_coordinates(city: str):
    if not city.strip():
        raise ValueError("Название города не может быть пустым")
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            GEOCODING_URL,
            params={
                "name": city,
                "count": 1,
                "language": "ru",
                "format": "json"
            }
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("results")

        if not results:
            raise ValueError("Город не найден")

        return {
            "name": results[0]["name"],
            "country": results[0].get("country"),
            "latitude": results[0]["latitude"],
            "longitude": results[0]["longitude"]
        }

async def get_current_weather(latitude: float, longitude: float):
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": [
                    "temperature_2m",
                    "relative_humidity_2m",
                    "apparent_temperature",
                    "is_day",
                    "precipitation",
                    "weather_code",
                    "wind_speed_10m"
                ]
            }
        )

        response.raise_for_status()

        data = response.json()

        return data["current"]