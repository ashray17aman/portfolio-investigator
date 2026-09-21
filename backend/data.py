import csv
import io
import ipaddress
import json
import urllib.parse
import urllib.request

MAX_BYTES = 1_000_000


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Portfolio-Investigator', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(request, timeout=15) as response:
        if urllib.parse.urlparse(response.url).hostname not in ('api.github.com', 'raw.githubusercontent.com'):
            raise ValueError('Unexpected download host')
        data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('File exceeds 1 MB')
        return data.decode('utf-8-sig')


def load_folder(url):
    parsed = urllib.parse.urlparse(url)
    parts = parsed.path.strip('/').split('/')
    if parsed.scheme != 'https' or parsed.hostname != 'github.com' or len(parts) < 5 or parts[2] != 'tree':
        raise ValueError('Use a public GitHub folder URL: https://github.com/owner/repo/tree/branch/folder')
    owner, repo, _, branch = parts[:4]
    folder = '/'.join(parts[4:])
    if any(p in ('.', '..', '') for p in parts):
        raise ValueError('Invalid folder path')
    base = f'https://api.github.com/repos/{owner}/{repo}'
    commit = json.loads(fetch(f'{base}/commits/{urllib.parse.quote(branch, safe="")}'))['sha']
    def get_file(path):
        if path.startswith('/') or any(p in ('', '.', '..') for p in path.split('/')):
            raise ValueError('Invalid manifest path')
        encoded = '/'.join(urllib.parse.quote(p, safe='') for p in (folder + '/' + path).split('/'))
        return fetch(f'https://raw.githubusercontent.com/{owner}/{repo}/{commit}/{encoded}')
    manifest = list(csv.DictReader(io.StringIO(get_file('manifest.csv'))))
    if not manifest or len(manifest) > 20:
        raise ValueError('Manifest must list 1–20 files')
    snapshots = []
    for entry in manifest:
        if entry.get('document_type') != 'holdings_snapshot':
            continue
        rows = list(csv.DictReader(io.StringIO(get_file(entry['file_path']))))
        if len(rows) > 1000:
            raise ValueError('Snapshot exceeds 1,000 rows')
        snapshots.append({'date': entry['as_of_date'], 'rows': rows})
    return {'commit': commit, 'snapshots': snapshots}


def validate(data):
    snapshots = data.get('snapshots', [])
    if len(snapshots) < 2:
        raise ValueError('At least two holdings snapshots are required')
    dates = set()
    for snapshot in snapshots:
        date = snapshot.get('date', '')
        import datetime
        datetime.date.fromisoformat(date)
        if date in dates:
            raise ValueError('Duplicate snapshot date')
        dates.add(date)
        symbols = set()
        for row in snapshot['rows']:
            symbol = row.get('symbol', '').strip().upper()
            if not symbol or symbol in symbols or row.get('currency') != 'INR':
                raise ValueError(f'Invalid or duplicate symbol, or non-INR currency in {date}')
            symbols.add(symbol)
            quantity = float(row['quantity'])
            price = float(row['reported_market_price'])
            if not (0 <= quantity < 1e12 and 0 <= price < 1e12):
                raise ValueError('Invalid quantity or price')
            row.update(symbol=symbol, quantity=quantity, reported_market_price=price)
    data['snapshots'] = sorted(snapshots, key=lambda s: s['date'])
    return data
