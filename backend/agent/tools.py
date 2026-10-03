import json
from claude_agent_sdk import tool, create_sdk_mcp_server
from analysis import holding_changes, investigate


def make_tools(data, trace, run_id):
    result = investigate(data)

    def record(name, output):
        trace.append({'id': str(len(trace) + 1), 'title': name, 'category': 'tool', 'detail': json.dumps(output, indent=2)})
        return {'content': [{'type': 'text', 'text': json.dumps(output)}]}

    @tool('get_portfolio_summary', 'Calculate portfolio values at each snapshot and report limitations.', {})
    async def get_portfolio_summary(args):
        return record('get_portfolio_summary', {'totals': result['totals'], 'quality': result['quality']})

    @tool('compare_holdings', 'Compare two uploaded snapshots. Omit dates for the latest period. Returns snapshot value changes split into opening quantity × price change and quantity change × closing price. Entries and exits are allocated to quantity. The breakdown does not measure trade profit or return.', {
        'type': 'object',
        'properties': {'start_date': {'type': 'string'}, 'end_date': {'type': 'string'}},
    })
    async def compare_holdings(args):
        def compare():
            start, end = result['period']
            start = args.get('start_date') or start
            end = args.get('end_date') or end
            snapshots = {snapshot['date']: snapshot for snapshot in data['snapshots']}
            if start not in snapshots or end not in snapshots or start >= end:
                raise ValueError('Use two uploaded snapshot dates in chronological order.')
            changes = holding_changes(snapshots[start], snapshots[end])
            return {
                'period': [start, end],
                'changes': changes,
                'price_effect_total': round(sum(row['price_effect'] for row in changes), 2),
                'quantity_effect_total': round(sum(row['quantity_effect'] for row in changes), 2),
                'quality': result['quality'],
            }
        return record('compare_holdings', compare())

    @tool('get_holdings', 'Get the uploaded holdings for each snapshot date.', {})
    async def get_holdings(args):
        return record('get_holdings', {'snapshots': [{'date': s['date'], 'holdings': [{'symbol': r['symbol'], 'quantity': r['quantity'], 'price': r['reported_market_price']} for r in s['rows']]} for s in data['snapshots']]})

    @tool('get_transactions', 'List uploaded buy and sell transactions. Sample figures may be synthetic.', {})
    async def get_transactions(args):
        def transactions():
            rows = []
            for row in data.get('transactions', []):
                trade = {key: row.get(key) for key in ('date', 'type', 'symbol', 'quantity', 'price', 'currency')}
                if trade['type'] in ('BUY', 'SELL') and trade['quantity'] and trade['price']:
                    trade['gross_trade_value'] = round(float(trade['quantity']) * float(trade['price']), 2)
                rows.append(trade)
            return {'transactions': rows}
        return record('get_transactions', transactions())

    return create_sdk_mcp_server('portfolio', '1.0.0', [get_portfolio_summary, compare_holdings, get_holdings, get_transactions])
