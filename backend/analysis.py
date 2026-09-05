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
    changes = holding_changes(before, after)
    nodes = [
        {'id': 'load', 'title': 'Validate snapshots', 'detail': f"Loaded {len(snapshots)} snapshots at commit {data.get('commit', 'demo')}.", 'category': 'input'},
        {'id': 'values', 'title': 'Calculate snapshot values', 'detail': 'Quantity × reported price for each holding.', 'category': 'calculation'},
        {'id': 'changes', 'title': 'Compare holdings', 'detail': 'Compare holding values between the two latest snapshots.', 'category': 'calculation'},
        {'id': 'research', 'title': 'Market research', 'detail': 'Not connected. Sector comparison and web research require data providers.', 'category': 'placeholder'},
    ]
    return {'totals': totals, 'changes': changes, 'nodes': nodes, 'period': [before['date'], after['date']], 'quality': 'Snapshot value changes include purchases and sales. They are not investment returns or performance attribution.', 'agent': 'Scripted placeholder; Claude Agent SDK is not connected.'}
