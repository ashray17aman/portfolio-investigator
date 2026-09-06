"""Run deterministic checks against the sample portfolio."""
import argparse
import asyncio
import json
from pathlib import Path
from analysis import investigate
from data import validate


async def main():
    parser = argparse.ArgumentParser()
    parser.parse_args()
    data = validate(json.loads((Path(__file__).parent.parent / 'sample-data/demo.json').read_text()))
    result = investigate(data)
    assert result['totals'][-1]['value'] == 116000
    assert result['changes'][0] == {'symbol': 'AUTOCO', 'change': -18000}
    print('Deterministic checks passed: snapshot values and largest change.')


if __name__ == '__main__':
    asyncio.run(main())
