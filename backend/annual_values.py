"""Calculate holding values and, when complete external flows are supplied, XIRR."""
from datetime import date
from decimal import Decimal, InvalidOperation
import math


def number(value):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError('Amounts must be finite numbers') from None
    if not result.is_finite():
        raise ValueError('Amounts must be finite numbers')
    return result


def xirr(flows):
    """Solve a single-sign-change series: contributions followed by proceeds."""
    if len(flows) < 2 or flows[0][1] >= 0:
        return None
    positive_seen = False
    for _, amount in flows[1:]:
        if amount > 0:
            positive_seen = True
        elif amount < 0 and positive_seen:
            return None
    start = flows[0][0]
    if flows[-1][0] <= start or not any(amount > 0 for _, amount in flows[1:]):
        return None
    def npv(rate):
        return sum(float(amount) / (1 + rate) ** ((day - start).days / 365.0) for day, amount in flows)
    low, high = -0.9999, 1.0
    while npv(high) > 0 and high < 1_000_000:
        high *= 2
    if npv(low) < 0 or npv(high) > 0:
        return None
    for _ in range(100):
        mid = (low + high) / 2
        if npv(mid) > 0:
            low = mid
        else:
            high = mid
    result = (low + high) / 2
    return round(result * 100, 4) if math.isfinite(result) else None


def calculate_annual_values(snapshots, external_cash_flows=None, cash_flows_complete=False):
    if not snapshots:
        raise ValueError('At least one snapshot is required')
    annual = []
    seen = set()
    for snapshot in snapshots:
        day = date.fromisoformat(snapshot['date'])
        if day.year in seen:
            raise ValueError('Provide only one snapshot per year')
        seen.add(day.year)
        if not snapshot['holdings']:
            raise ValueError('A snapshot must contain holdings')
        total = Decimal('0')
        for holding in snapshot['holdings']:
            quantity, price = number(holding['quantity']), number(holding['price'])
            if quantity < 0 or price < 0:
                raise ValueError('Quantity and price must be nonnegative')
            total += quantity * price
        annual.append({'date': day, 'total': total})
    annual.sort(key=lambda item: item['date'])
    flows = []
    for flow in external_cash_flows or []:
        flows.append((date.fromisoformat(flow['date']), number(flow['amount'])))
    output = []
    for i, item in enumerate(annual):
        previous = annual[i - 1] if i else None
        change = item['total'] - previous['total'] if previous else None
        pct = change / previous['total'] * 100 if previous and previous['total'] else None
        result = {'date': item['date'].isoformat(), 'holdings_value': float(item['total']),
                  'value_change': float(change) if change is not None else None,
                  'value_change_percent': round(float(pct), 4) if pct is not None else None,
                  'xirr_percent': None, 'xirr_status': 'No preceding snapshot' if not previous else 'Complete dated external cash flows not supplied'}
        if previous and cash_flows_complete:
            # Investor convention: contributions negative, withdrawals positive.
            period = [(previous['date'], -previous['total'])]
            period += [(day, amount) for day, amount in flows if previous['date'] < day <= item['date']]
            period.append((item['date'], item['total']))
            period.sort(key=lambda entry: entry[0])
            result['xirr_percent'] = xirr(period)
            result['xirr_status'] = 'calculated' if result['xirr_percent'] is not None else 'Unsupported or ambiguous cash-flow pattern'
        output.append(result)
    return {'years': output, 'note': 'Holdings value excludes cash and other assets. Value change is not an investment return; XIRR requires complete external cash flows and valuations including cash.'}
