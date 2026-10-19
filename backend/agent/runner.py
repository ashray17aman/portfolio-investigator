import os
import uuid
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage
from agent.tools import make_tools
from config import load_config
from run_log import log_event

HERE = Path(__file__).parent


async def run_agent(data, question):
    run_id = uuid.uuid4().hex
    log_event('started', run_id=run_id, prompt=question)
    try:
        return await _run_agent(data, question, run_id)
    except Exception as exc:
        log_event('failed', run_id=run_id, error_type=type(exc).__name__)
        raise


async def _run_agent(data, question, run_id):
    load_config()
    if not os.getenv('ANTHROPIC_API_KEY'):
        raise ValueError('Set ANTHROPIC_API_KEY in backend/.env or the backend environment.')
    prompt = (HERE / 'prompt.md').read_text(encoding='utf-8')
    skill = (HERE / 'portfolio_skill.md').read_text(encoding='utf-8')
    trace = []
    fixture_note = 'The upload is labeled synthetic. Use public research only as separate historical context.' if data.get('synthetic') else 'The provenance of uploaded prices has not been verified.'
    options = ClaudeAgentOptions(system_prompt=prompt + '\n\n' + skill + '\n\nData provenance: ' + fixture_note, tools=['WebSearch'], setting_sources=[],
                                 mcp_servers={'portfolio': make_tools(data, trace, run_id)},
                                 allowed_tools=['mcp__portfolio__get_portfolio_summary', 'mcp__portfolio__compare_holdings', 'mcp__portfolio__get_holdings', 'mcp__portfolio__get_transactions', 'mcp__portfolio__calculate_annual_values', 'WebSearch'],
                                 extra_args={'no-session-persistence': None},
                                 max_turns=12, model=os.getenv('CLAUDE_MODEL') or None)
    async with ClaudeSDKClient(options=options) as client:
        await client.query(question)
        async for message in client.receive_response():
            if isinstance(message, ResultMessage) and not message.is_error and message.result:
                return {'report': message.result, 'nodes': trace}
    raise RuntimeError('Claude returned no report')
