"""Calculate holdings values from annual portfolio snapshots."""
from datetime import date


def calculate_annual_values(snapshots):
    annual = []
    for snapshot in snapshots:
        day = date.fromisoformat(snapshot['date'])
        total = sum(float(row['quantity']) * float(row['price']) for row in snapshot['holdings'])
        annual.append({'date': day, 'total': total})
    annual.sort(key=lambda item: item['date'])
    output = []
    for i, item in enumerate(annual):
        previous = annual[i - 1] if i else None
        change = item['total'] - previous['total'] if previous else None
        pct = change / previous['total'] * 100 if previous and previous['total'] else None
        output.append({'date': item['date'].isoformat(), 'holdings_value': item['total'],
                       'value_change': change, 'value_change_percent': round(pct, 4) if pct is not None else None})
    return {'years': output}
