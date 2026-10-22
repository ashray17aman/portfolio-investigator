import json
import asyncio
import csv
import io
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from data import validate
from analysis import investigate

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_QUESTION = 'Compare the uploaded snapshots, identify the largest changes, and research relevant public context.'


def parse_investigation(body):
    if not isinstance(body, dict):
        raise ValueError('Expected a JSON object.')
    question = body.get('question', '')
    if not isinstance(question, str) or len(question) > 4000:
        raise ValueError('Enter a question with at most 4,000 characters.')
    files = body.get('files')
    if body.get('demo') and not files:
        files = [
            path.read_text(encoding='utf-8')
            for path in sorted((ROOT / 'sample-dataset').glob('*.csv'))
        ]
    if not isinstance(files, list) or not 1 <= len(files) <= 10:
        raise ValueError('Choose 1 to 10 CSV files.')
    grouped = {}
    transactions = []
    synthetic = False
    for content in files:
        if not isinstance(content, str) or len(content.encode('utf-8')) > 1000000:
            raise ValueError('Each CSV must be at most 1 MB.')
        reader = csv.DictReader(io.StringIO(content.lstrip('\ufeff')), strict=True)
        required = {'snapshot_date', 'symbol', 'quantity', 'reported_market_price', 'currency'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Missing CSV columns. Use the portfolio CSV template.')
        for index, row in enumerate(reader, start=1):
            if index > 5000:
                raise ValueError('Each CSV must contain at most 5,000 rows.')
            if None in row or None in row.values():
                raise ValueError(f'CSV data row {index} has the wrong number of columns.')
            if row.get('data_source') == 'synthetic':
                synthetic = True
            kind = (row.get('record_type') or 'HOLDING').strip().upper()
            if kind == 'HOLDING':
                grouped.setdefault(row['snapshot_date'], []).append(row)
            elif kind == 'TRANSACTION':
                transactions.append(row)
            else:
                raise ValueError(f'Unknown record type in CSV data row {index}.')
    data = {'snapshots': [{'date': day, 'rows': rows} for day, rows in grouped.items()],
            'transactions': transactions, 'synthetic': synthetic}
    return validate(data), question.strip() or DEFAULT_QUESTION


def run_investigation(data, question, emit=None):
    from agent.runner import run_agent

    result = investigate(data)
    result.update(asyncio.run(run_agent(data, question, emit)))
    result['agent'] = 'Claude Agent SDK'
    return result


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path not in ('/api/investigate', '/api/investigate/stream'):
            self.send_error(404)
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 62000000:
                raise ValueError('Request too large')
            body = json.loads(self.rfile.read(length))
            data, question = parse_investigation(body)
        except (ValueError, csv.Error) as exc:
            self.respond(400, {'error': str(exc)})
            return

        if self.path.endswith('/stream'):
            self.stream_investigation(data, question)
            return
        try:
            self.respond(200, run_investigation(data, question))
        except Exception as exc:
            self.respond(502, {'error': self.agent_error(exc)})

    def stream_investigation(self, data, question):
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
        self.send_header('Cache-Control', 'no-store, no-transform')
        self.send_header('X-Accel-Buffering', 'no')
        self.end_headers()

        def emit(event):
            payload = json.dumps(event, ensure_ascii=False)
            self.wfile.write(f'data: {payload}\n\n'.encode('utf-8'))
            self.wfile.flush()

        try:
            emit({'type': 'status', 'title': f"Validated {len(data['snapshots'])} portfolio snapshots"})
            result = run_investigation(data, question, emit)
            emit({'type': 'complete', 'result': result})
        except ConnectionError:
            return
        except Exception as exc:
            try:
                emit({'type': 'error', 'message': self.agent_error(exc)})
            except ConnectionError:
                pass

    @staticmethod
    def agent_error(exc):
        if isinstance(exc, ValueError) and str(exc).startswith('Set ANTHROPIC_API_KEY'):
            return str(exc)
        if isinstance(exc, RuntimeError) and str(exc).startswith('Claude investigation failed'):
            return str(exc)
        return 'The agent could not finish. Check the backend configuration and investigation log.'

    def respond(self, status, payload):
        content = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__ == '__main__':
    port = int(os.getenv('PORTFOLIO_BACKEND_PORT', '8000'))
    with ThreadingHTTPServer(('127.0.0.1', port), Handler) as server:
        print(f'Backend listening on http://127.0.0.1:{port}', flush=True)
        server.serve_forever()
