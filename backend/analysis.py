def holding_changes(before, after):
    def values(snapshot):
        return {row['symbol']: row['quantity'] * row['reported_market_price'] for row in snapshot['rows']}

    opening, closing = values(before), values(after)
    changes = [{'symbol': symbol, 'change': round(closing.get(symbol, 0) - opening.get(symbol, 0), 2)}
               for symbol in sorted(opening.keys() | closing.keys())]
    return sorted(changes, key=lambda item: item['change'])


def investigate(data):
    snapshots = data['snapshots']
    totals = []
    for snapshot in snapshots:
        total = sum(row['quantity'] * row['reported_market_price'] for row in snapshot['rows'])
        totals.append({'date': snapshot['date'], 'value': round(total, 2)})
    before, after = snapshots[-2:]
    return {'totals': totals, 'changes': holding_changes(before, after),
            'period': [before['date'], after['date']]}
