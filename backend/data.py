def validate(data):
    snapshots = data.get('snapshots', [])
    if len(snapshots) < 2:
        raise ValueError('At least two holdings snapshots are required')
    for snapshot in snapshots:
        for row in snapshot['rows']:
            row.update(quantity=float(row['quantity']),
                       reported_market_price=float(row['reported_market_price']))
    return data
