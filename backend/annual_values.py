"""Calculate holdings values from annual portfolio snapshots."""
from datetime import date
from decimal import Decimal, InvalidOperation


def number(value):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError('Amounts must be finite numbers') from None
    if not result.is_finite():
        raise ValueError('Amounts must be finite numbers')
    return result


def calculate_annual_values(snapshots):
    if not snapshots:
        raise ValueError('At least one snapshot is required')
    annual = []
    seen = set()
    for snapshot in snapshots:
        day = date.fromisoformat(snapshot['date'])
        if day.year in seen:
            raise ValueError('Provide only one snapshot per year')
        seen.add(day.year)
        if not snapshot['holdings']:
            raise ValueError('A snapshot must contain holdings')
        total = Decimal('0')
        for holding in snapshot['holdings']:
            quantity, price = number(holding['quantity']), number(holding['price'])
            if quantity < 0 or price < 0:
                raise ValueError('Quantity and price must be nonnegative')
            total += quantity * price
        annual.append({'date': day, 'total': total})
    annual.sort(key=lambda item: item['date'])
    output = []
    for i, item in enumerate(annual):
        previous = annual[i - 1] if i else None
        change = item['total'] - previous['total'] if previous else None
        pct = change / previous['total'] * 100 if previous and previous['total'] else None
        output.append({'date': item['date'].isoformat(), 'holdings_value': float(item['total']),
                       'value_change': float(change) if change is not None else None,
                       'value_change_percent': round(float(pct), 4) if pct is not None else None})
    return {'years': output}
