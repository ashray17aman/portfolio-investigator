"""Calculate holdings values from annual portfolio snapshots."""
from datetime import date


def calculate_annual_values(snapshots):
    annual = []
    for snapshot in snapshots:
        day = date.fromisoformat(snapshot['date'])
        total = sum(float(row['quantity']) * float(row['price']) for row in snapshot['holdings'])
        annual.append({'date': day, 'total': total})
    annual.sort(key=lambda item: item['date'])
    return {'years': [{'date': item['date'].isoformat(), 'holdings_value': item['total']}
                      for item in annual]}
