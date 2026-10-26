import os
import uuid
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage, StreamEvent
from agent.tools import make_tools
from config import load_config
from run_log import log_event

HERE = Path(__file__).parent


async def run_agent(data, question, emit=None):
    run_id = uuid.uuid4().hex
    log_event('started', run_id=run_id, prompt=question)
    try:
        return await _run_agent(data, question, run_id, emit or (lambda event: None))
    except Exception as exc:
        log_event('failed', run_id=run_id, error_type=type(exc).__name__)
        raise


async def _run_agent(data, question, run_id, emit):
    load_config()
    if not os.getenv('ANTHROPIC_API_KEY'):
        raise ValueError('Set ANTHROPIC_API_KEY in backend/.env or the backend environment.')
    trace = []
    prompt = (HERE / 'prompt.md').read_text(encoding='utf-8')
    skill = (HERE / 'portfolio_skill.md').read_text(encoding='utf-8')
    model = os.getenv('CLAUDE_MODEL') or None
    fixture_note = 'The upload is labeled synthetic. Use public research only as separate historical context.' if data.get('synthetic') else 'The provenance of uploaded prices has not been verified.'
    emit({'type': 'skill', 'title': 'Portfolio investigation procedure loaded',
          'detail': 'The backend included the procedure in Claude’s system prompt.'})
    options = ClaudeAgentOptions(
        system_prompt=prompt + '\n\n' + skill + '\n\nData provenance: ' + fixture_note,
        mcp_servers={'portfolio': make_tools(data, trace, run_id)},
        allowed_tools=['mcp__portfolio__get_portfolio_summary', 'mcp__portfolio__compare_holdings', 'mcp__portfolio__get_transactions', 'mcp__portfolio__get_holdings', 'mcp__portfolio__calculate_annual_values', 'WebSearch'],
        tools=['WebSearch'],
        permission_mode='acceptEdits',
        setting_sources=[],
        include_partial_messages=True,
        extra_args={'no-session-persistence': None},
        max_turns=12,
        model=model,
    )
    answer = None
    tool_names = {}
    pending_text = []
    emit({'type': 'status', 'title': 'Waiting for Claude'})
    async with ClaudeSDKClient(options=options) as client:
        await client.query(question)
        async for message in client.receive_response():
            if isinstance(message, StreamEvent):
                event = message.event
                if event.get('type') == 'message_start':
                    emit({'type': 'status', 'title': 'Claude is working'})
                block = event.get('content_block', {})
                if event.get('type') == 'content_block_start' and block.get('type') == 'web_search_tool_result':
                    content = block.get('content')
                    failed = isinstance(content, dict)
                    sources = [
                        {key: row.get(key) for key in ('title', 'url')}
                        for row in content or [] if isinstance(row, dict)
                    ] if isinstance(content, list) else []
                    emit({'type': 'tool_result', 'title': 'Web search result',
                          'detail': {'error': content.get('error_code')} if failed else sources,
                          'failed': failed, 'call_id': block.get('tool_use_id')})
                    if failed:
                        log_event('tool_error', run_id=run_id, tool='WebSearch', error_type='web_search_failed')
                continue
            blocks = getattr(message, 'content', [])
            for block in blocks if isinstance(blocks, list) else []:
                if getattr(block, 'text', None):
                    pending_text.append(block.text)
                if getattr(block, 'name', None) and getattr(block, 'id', None):
                    for message_text in pending_text:
                        emit({'type': 'message', 'title': 'Claude', 'detail': message_text})
                    pending_text.clear()
                    name = block.name.removeprefix('mcp__portfolio__')
                    tool_names[block.id] = name
                    emit({'type': 'tool_call', 'title': name, 'detail': block.input, 'call_id': block.id})
                if getattr(block, 'tool_use_id', None):
                    name = tool_names.get(block.tool_use_id, 'Tool')
                    failed = bool(getattr(block, 'is_error', False))
                    emit({'type': 'tool_result', 'title': name, 'detail': block.content,
                          'failed': failed, 'call_id': block.tool_use_id})
                    if failed:
                        log_event('tool_error', run_id=run_id, tool=name, error_type='tool_result_error')
                if getattr(block, 'name', None) == 'WebSearch':
                    trace.append({'id': str(len(trace) + 1), 'title': 'WebSearch', 'category': 'search', 'detail': str(getattr(block, 'input', {}))})
            if isinstance(message, ResultMessage):
                metrics = {'usage': message.usage, 'cost_usd': message.total_cost_usd,
                           'duration_ms': message.duration_ms, 'api_ms': message.duration_api_ms,
                           'turns': message.num_turns, 'model': model}
                log_event('finished', run_id=run_id, is_error=message.is_error, **metrics)
                emit({'type': 'usage', **metrics})
                if message.is_error:
                    raise RuntimeError(f'Claude investigation failed ({message.subtype}).')
                answer = message.result or '\n\n'.join(pending_text)
    if not answer:
        raise RuntimeError('Claude returned no report')
    return {'report': answer, 'nodes': trace, 'metrics': metrics}
