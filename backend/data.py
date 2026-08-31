def validate(data):
    snapshots = data.get('snapshots', [])
    if len(snapshots) < 2:
        raise ValueError('At least two holdings snapshots are required')
    for snapshot in snapshots:
        symbols = set()
        for row in snapshot['rows']:
            symbol = row.get('symbol', '').strip().upper()
            if not symbol or symbol in symbols or row.get('currency') != 'INR':
                raise ValueError(f"Invalid or duplicate symbol, or non-INR currency in {snapshot.get('date', '')}")
            symbols.add(symbol)
            quantity = float(row['quantity'])
            price = float(row['reported_market_price'])
            if not (0 <= quantity < 1e12 and 0 <= price < 1e12):
                raise ValueError('Invalid quantity or price')
            row.update(symbol=symbol, quantity=quantity, reported_market_price=price)
    return data
