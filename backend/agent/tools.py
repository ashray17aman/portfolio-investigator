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

    @tool('compare_holdings', 'Compare the latest uploaded holdings snapshots.', {})
    async def compare_holdings(args):
        before, after = data['snapshots'][-2:]
        return record('compare_holdings', {'period': result['period'], 'changes': holding_changes(before, after)})

    return create_sdk_mcp_server('portfolio', '1.0.0', [get_portfolio_summary, compare_holdings])
