from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
RATE_PRECISION = Decimal("0.00000001")

def quantize_money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)

def convert_amount(amount: Decimal, rate: Decimal) -> Decimal:
    return quantize_money(amount * rate.quantize(RATE_PRECISION, rounding=ROUND_HALF_UP))