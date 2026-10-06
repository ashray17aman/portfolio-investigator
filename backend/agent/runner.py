import os
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage
from agent.tools import make_tools
from config import load_config

HERE = Path(__file__).parent


async def run_agent(data, question):
    load_config()
    if not os.getenv('ANTHROPIC_API_KEY'):
        raise ValueError('Set ANTHROPIC_API_KEY in backend/.env or the backend environment.')
    prompt = (HERE / 'prompt.md').read_text(encoding='utf-8')
    trace = []
    options = ClaudeAgentOptions(system_prompt=prompt, tools=['WebSearch'], setting_sources=[],
                                 mcp_servers={'portfolio': make_tools(data, trace, '')},
                                 allowed_tools=['mcp__portfolio__get_portfolio_summary', 'mcp__portfolio__compare_holdings', 'mcp__portfolio__get_holdings', 'mcp__portfolio__get_transactions', 'WebSearch'],
                                 extra_args={'no-session-persistence': None},
                                 max_turns=12, model=os.getenv('CLAUDE_MODEL') or None)
    async with ClaudeSDKClient(options=options) as client:
        await client.query(question)
        async for message in client.receive_response():
            if isinstance(message, ResultMessage) and not message.is_error and message.result:
                return {'report': message.result, 'nodes': trace}
    raise RuntimeError('Claude returned no report')
