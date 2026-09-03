def investigate(data):
    snapshots = data['snapshots']
    totals = []
    for snapshot in snapshots:
        total = sum(row['quantity'] * row['reported_market_price'] for row in snapshot['rows'])
        totals.append({'date': snapshot['date'], 'value': round(total, 2)})
    return {'totals': totals}
