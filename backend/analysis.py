from decimal import Decimal


def holding_changes(before, after):
    opening = {row['symbol']: row for row in before['rows']}
    closing = {row['symbol']: row for row in after['rows']}
    changes = []
    for symbol in sorted(opening.keys() | closing.keys()):
        old, new = opening.get(symbol), closing.get(symbol)
        old_quantity = Decimal(str(old['quantity'])) if old else Decimal(0)
        new_quantity = Decimal(str(new['quantity'])) if new else Decimal(0)
        old_price = Decimal(str((old or new)['reported_market_price']))
        new_price = Decimal(str((new or old)['reported_market_price']))
        price_effect = old_quantity * (new_price - old_price)
        quantity_effect = (new_quantity - old_quantity) * new_price
        changes.append({
            'symbol': symbol,
            'change': float(round(price_effect + quantity_effect, 2)),
            'price_effect': float(round(price_effect, 2)),
            'quantity_effect': float(round(quantity_effect, 2)),
            'opening_quantity': float(old_quantity),
            'closing_quantity': float(new_quantity),
            'opening_price': float(old_price) if old else None,
            'closing_price': float(new_price) if new else None,
        })
    return sorted(changes, key=lambda item: item['change'])


def investigate(data):
    snapshots = data['snapshots']
    totals = [{'date': s['date'], 'value': round(sum(r['quantity'] * r['reported_market_price'] for r in s['rows']), 2)} for s in snapshots]
    before, after = snapshots[-2:]
    changes = [
        {'symbol': row['symbol'], 'change': row['change']}
        for row in holding_changes(before, after)
    ]
    nodes = [
        {'id': 'load', 'title': 'Validate snapshots', 'detail': f"Loaded {len(snapshots)} snapshots at commit {data.get('commit', 'demo')}.", 'category': 'input'},
        {'id': 'values', 'title': 'Calculate snapshot values', 'detail': 'Quantity × reported price for each holding.', 'category': 'calculation'},
        {'id': 'changes', 'title': 'Compare holdings', 'detail': 'Compare holding values between the two latest snapshots.', 'category': 'calculation'},
        {'id': 'research', 'title': 'Market research', 'detail': 'Not connected. Sector comparison and web research require data providers.', 'category': 'placeholder'},
    ]
    return {'totals': totals, 'changes': changes, 'nodes': nodes, 'period': [before['date'], after['date']], 'quality': 'Snapshot value changes include purchases and sales. They are not investment returns or performance attribution.', 'agent': 'Scripted placeholder; Claude Agent SDK is not connected.'}
