from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import httpx

CURRENCY_API_URL = "https://api.frankfurter.dev/v2"

class CurrencyAPIError(Exception):
    pass

async def get_exchange_rate(
    from_currency: str,
    to_currency: str
) -> Decimal:
    url = f"{CURRENCY_API_URL}/rate/{from_currency}/{to_currency}"

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        response.raise_for_status()

        try:
            data = response.json()
            rate = Decimal(str(data["rate"]))
        except (ValueError, KeyError, TypeError, InvalidOperation):
            raise CurrencyAPIError(
                "Некорректный ответ валютного сервиса"
            )

    if not rate.is_finite() or rate <= 0:
        raise CurrencyAPIError("Получен некорректный курс валют")

    return rate

async def convert_currency(
    amount: Decimal,
    from_currency: str,
    to_currency: str
) -> Decimal:
    if amount < 0:
        raise ValueError("Сумма не может быть отрицательной")

    if from_currency == to_currency:
        return amount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    rate = await get_exchange_rate(
        from_currency,
        to_currency
    )

    converted_amount = amount * rate

    return converted_amount.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )
