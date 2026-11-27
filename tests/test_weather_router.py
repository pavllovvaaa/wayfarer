import httpx
from app.weather import router as weather_router

def test_get_weather_success(client, monkeypatch):
    async def mock_get_city_coordinates(city):
        return {
            "name": "Москва",
            "country": "Россия",
            "latitude": 55.75,
            "longitude": 37.61
        }

    async def mock_get_current_weather(latitude, longitude):
        return {
            "temperature_2m": 15.5,
            "relative_humidity_2m": 70,
            "weather_code": 3
        }

    monkeypatch.setattr(
        weather_router,
        "get_city_coordinates",
        mock_get_city_coordinates
    )
    monkeypatch.setattr(
        weather_router,
        "get_current_weather",
        mock_get_current_weather
    )

    response = client.get("/weather/Moscow")

    assert response.status_code == 200
    assert response.json() == {
        "city": "Москва",
        "country": "Россия",
        "weather": {
            "temperature_2m": 15.5,
            "relative_humidity_2m": 70,
            "weather_code": 3
        }
    }

def test_get_weather_city_not_found(client, monkeypatch):
    async def mock_get_city_coordinates(city):
        raise ValueError("Город не найден")

    monkeypatch.setattr(
        weather_router,
        "get_city_coordinates",
        mock_get_city_coordinates
    )

    response = client.get("/weather/Unknown")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Город не найден"
    }

def test_get_weather_service_error(client, monkeypatch):
    async def mock_get_city_coordinates(city):
        raise httpx.ConnectError("Connection failed")

    monkeypatch.setattr(
        weather_router,
        "get_city_coordinates",
        mock_get_city_coordinates
    )

    response = client.get("/weather/Moscow")

    assert response.status_code == 502
    assert response.json() == {
        "detail": "Weather service is unavailable"
    }

def test_get_weather_timeout(client, monkeypatch):
    async def mock_get_city_coordinates(city):
        raise httpx.TimeoutException("Request timed out")

    monkeypatch.setattr(
        weather_router,
        "get_city_coordinates",
        mock_get_city_coordinates
    )

    response = client.get("/weather/Moscow")

    assert response.status_code == 502
    assert response.json() == {
        "detail": "Weather service is unavailable"
    }

def test_get_weather_invalid_api_response(client, monkeypatch):
    async def mock_get_city_coordinates(city):
        raise weather_router.WeatherAPIError(
            "Некорректный ответ геокодирования"
        )

    monkeypatch.setattr(
        weather_router,
        "get_city_coordinates",
        mock_get_city_coordinates
    )

    response = client.get("/weather/Moscow")

    assert response.status_code == 502
    assert response.json() == {
        "detail": "Некорректный ответ геокодирования"
    }