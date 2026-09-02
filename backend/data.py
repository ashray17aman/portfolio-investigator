def validate(data):
    snapshots = data.get('snapshots', [])
    if len(snapshots) < 2:
        raise ValueError('At least two holdings snapshots are required')
    dates = set()
    for snapshot in snapshots:
        date = snapshot.get('date', '')
        import datetime
        datetime.date.fromisoformat(date)
        if date in dates:
            raise ValueError('Duplicate snapshot date')
        dates.add(date)
        symbols = set()
        for row in snapshot['rows']:
            symbol = row.get('symbol', '').strip().upper()
            if not symbol or symbol in symbols or row.get('currency') != 'INR':
                raise ValueError(f'Invalid or duplicate symbol, or non-INR currency in {date}')
            symbols.add(symbol)
            quantity = float(row['quantity'])
            price = float(row['reported_market_price'])
            if not (0 <= quantity < 1e12 and 0 <= price < 1e12):
                raise ValueError('Invalid quantity or price')
            row.update(symbol=symbol, quantity=quantity, reported_market_price=price)
    data['snapshots'] = sorted(snapshots, key=lambda s: s['date'])
    return data
