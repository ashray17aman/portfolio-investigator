"""Run deterministic checks; optionally run Claude and a separate model grader."""
import argparse
import asyncio
import json
import os
from pathlib import Path
from analysis import investigate
from data import validate


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', action='store_true', help='Run the agent and model grader (uses API credits)')
    args = parser.parse_args()
    data = validate(json.loads((Path(__file__).parent.parent / 'sample-data/demo.json').read_text()))
    result = investigate(data)
    assert result['totals'][-1]['value'] == 116000
    assert result['changes'][0] == {'symbol': 'AUTOCO', 'change': -18000}
    print('Deterministic checks passed: snapshot values and largest change.')
    if args.model:
        from config import load_config
        load_config()
        from agent.runner import run_agent
        from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage
        run = await run_agent(data, 'Analyze the portfolio and explain its limitations.')
        assert len(run['nodes']) >= 2, 'Expected both portfolio tool calls'
        rubric = 'Grade this report from 0 to 4: one point each for correct 116000 latest value, correct AUTOCO -18000 change, stating value changes are not investment returns, and no invented market causes. Explain each point briefly. Report:\n' + run['report']
        async with ClaudeSDKClient(options=ClaudeAgentOptions(setting_sources=[], tools=[], max_turns=1, model=os.getenv('CLAUDE_MODEL') or None)) as client:
            await client.query(rubric)
            async for message in client.receive_response():
                if isinstance(message, ResultMessage):
                    if message.is_error:
                        raise RuntimeError(message.result)
                    print('Model grade (not a deterministic correctness guarantee):', message.result)


if __name__ == '__main__':
    asyncio.run(main())
