import asyncio
import httpx
import pytest
from app.weather import client as weather_client

def mock_async_client(monkeypatch, handler):
    transport = httpx.MockTransport(handler)
    original_async_client = httpx.AsyncClient

    def create_client(*args, **kwargs):
        return original_async_client(
            *args,
            transport=transport,
            **kwargs
        )

    monkeypatch.setattr(
        weather_client.httpx,
        "AsyncClient",
        create_client
    )

def test_get_city_coordinates_success(monkeypatch):
    def handler(request):
        assert request.url.params["name"] == "Москва"

        return httpx.Response(
            200,
            json={
                "results": [
                    {
                        "name": "Москва",
                        "country": "Россия",
                        "latitude": 55.75,
                        "longitude": 37.61
                    }
                ]
            }
        )

    mock_async_client(monkeypatch, handler)

    result = asyncio.run(
        weather_client.get_city_coordinates("Москва")
    )

    assert result == {
        "name": "Москва",
        "country": "Россия",
        "latitude": 55.75,
        "longitude": 37.61
    }

def test_get_city_coordinates_not_found(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json={"results": []}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(ValueError, match="Город не найден"):
        asyncio.run(
            weather_client.get_city_coordinates("Несуществующий город")
        )

def test_get_city_coordinates_invalid_json(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            content=b"invalid json",
            headers={"Content-Type": "application/json"}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(
        weather_client.WeatherAPIError,
        match="Некорректный ответ геокодирования"
    ):
        asyncio.run(
            weather_client.get_city_coordinates("Москва")
        )

def test_get_current_weather_success(monkeypatch):
    expected_weather = {
        "temperature_2m": 15.5,
        "relative_humidity_2m": 70,
        "apparent_temperature": 14.2,
        "is_day": 1,
        "precipitation": 0,
        "weather_code": 3,
        "wind_speed_10m": 12.5
    }

    def handler(request):
        assert request.url.params["latitude"] == "55.75"
        assert request.url.params["longitude"] == "37.61"

        return httpx.Response(
            200,
            json={"current": expected_weather}
        )

    mock_async_client(monkeypatch, handler)

    result = asyncio.run(
        weather_client.get_current_weather(55.75, 37.61)
    )

    assert result == expected_weather

def test_get_current_weather_invalid_json(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            content=b"invalid json",
            headers={"Content-Type": "application/json"}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(
        weather_client.WeatherAPIError,
        match="Некорректный ответ погодного сервиса"
    ):
        asyncio.run(
            weather_client.get_current_weather(55.75, 37.61)
        )

def test_get_current_weather_missing_current(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json={"latitude": 55.75, "longitude": 37.61}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(
        weather_client.WeatherAPIError,
        match="В ответе отсутствуют текущие погодные данные"
    ):
        asyncio.run(
            weather_client.get_current_weather(55.75, 37.61)
        )

def test_get_current_weather_http_error(monkeypatch):
    def handler(request):
        return httpx.Response(500)

    mock_async_client(monkeypatch, handler)

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(
            weather_client.get_current_weather(55.75, 37.61)
        )

def test_get_city_coordinates_empty_name():
    with pytest.raises(
        ValueError,
        match="Название города не может быть пустым"
    ):
        asyncio.run(
            weather_client.get_city_coordinates("")
        )

def test_get_city_coordinates_whitespace_name():
    with pytest.raises(
        ValueError,
        match="Название города не может быть пустым"
    ):
        asyncio.run(
            weather_client.get_city_coordinates("   ")
        )