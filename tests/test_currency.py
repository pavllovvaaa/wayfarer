import asyncio
from decimal import Decimal
import httpx
import pytest
from app.budget import currency as currency_client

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
        currency_client.httpx,
        "AsyncClient",
        create_client
    )

def test_get_exchange_rate_success(monkeypatch):
    def handler(request):
        assert request.url.path == "/v2/rate/USD/EUR"

        return httpx.Response(
            200,
            json={"rate": 0.92}
        )

    mock_async_client(monkeypatch, handler)

    result = asyncio.run(
        currency_client.get_exchange_rate("USD", "EUR")
    )

    assert result == Decimal("0.92")

def test_get_exchange_rate_invalid_json(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            content=b"invalid json",
            headers={"Content-Type": "application/json"}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(
        currency_client.CurrencyAPIError,
        match="Некорректный ответ валютного сервиса"
    ):
        asyncio.run(
            currency_client.get_exchange_rate("USD", "EUR")
        )

def test_get_exchange_rate_missing_rate(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json={"date": "2026-11-27"}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(
        currency_client.CurrencyAPIError,
        match="Некорректный ответ валютного сервиса"
    ):
        asyncio.run(
            currency_client.get_exchange_rate("USD", "EUR")
        )

def test_get_exchange_rate_zero_rate(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json={"rate": 0}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(
        currency_client.CurrencyAPIError,
        match="Получен некорректный курс валют"
    ):
        asyncio.run(
            currency_client.get_exchange_rate("USD", "EUR")
        )

def test_get_exchange_rate_negative_rate(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json={"rate": -1}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(
        currency_client.CurrencyAPIError,
        match="Получен некорректный курс валют"
    ):
        asyncio.run(
            currency_client.get_exchange_rate("USD", "EUR")
        )

def test_get_exchange_rate_non_finite_rate(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json={"rate": "NaN"}
        )

    mock_async_client(monkeypatch, handler)

    with pytest.raises(
        currency_client.CurrencyAPIError,
        match="Получен некорректный курс валют"
    ):
        asyncio.run(
            currency_client.get_exchange_rate("USD", "EUR")
        )

def test_get_exchange_rate_http_error(monkeypatch):
    def handler(request):
        return httpx.Response(500)

    mock_async_client(monkeypatch, handler)

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(
            currency_client.get_exchange_rate("USD", "EUR")
        )

def test_convert_currency_success(monkeypatch):
    async def mock_get_exchange_rate(from_currency, to_currency):
        assert from_currency == "USD"
        assert to_currency == "EUR"

        return Decimal("0.92")

    monkeypatch.setattr(
        currency_client,
        "get_exchange_rate",
        mock_get_exchange_rate
    )

    result = asyncio.run(
        currency_client.convert_currency(
            Decimal("100"),
            "USD",
            "EUR"
        )
    )

    assert result == Decimal("92.00")

def test_convert_currency_rounding(monkeypatch):
    async def mock_get_exchange_rate(from_currency, to_currency):
        return Decimal("0.3333")

    monkeypatch.setattr(
        currency_client,
        "get_exchange_rate",
        mock_get_exchange_rate
    )

    result = asyncio.run(
        currency_client.convert_currency(
            Decimal("10"),
            "USD",
            "EUR"
        )
    )

    assert result == Decimal("3.33")

def test_convert_currency_same_currency():
    result = asyncio.run(
        currency_client.convert_currency(
            Decimal("100.567"),
            "EUR",
            "EUR"
        )
    )

    assert result == Decimal("100.57")

def test_convert_currency_negative_amount():
    with pytest.raises(
        ValueError,
        match="Сумма не может быть отрицательной"
    ):
        asyncio.run(
            currency_client.convert_currency(
                Decimal("-100"),
                "USD",
                "EUR"
            )
        )
