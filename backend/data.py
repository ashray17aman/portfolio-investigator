def validate(data):
    snapshots = data.get('snapshots', [])
    if len(snapshots) < 2:
        raise ValueError('At least two holdings snapshots are required')
    for snapshot in snapshots:
        for row in snapshot['rows']:
            quantity = float(row['quantity'])
            price = float(row['reported_market_price'])
            if not (0 <= quantity < 1e12 and 0 <= price < 1e12):
                raise ValueError('Invalid quantity or price')
            row.update(quantity=quantity, reported_market_price=price)
    return data
