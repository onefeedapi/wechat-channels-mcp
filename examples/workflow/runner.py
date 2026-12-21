"""OneFeedAPI offline-first workflow. Python 3.9+, standard library only."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from decimal import Decimal
import task

HERE = Path(__file__).resolve().parent


def micros(value):
    if not re.fullmatch(r'[0-9]{1,7}(?:\.[0-9]{1,6})?', str(value)):
        raise ValueError('Use USD with up to six decimal places')
    return int(Decimal(str(value)) * 1000000)


def save(path, text):
    tmp = path.with_suffix(path.suffix + '.tmp')
    with tmp.open('w', encoding='utf8', newline='') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def safe(value):
    if isinstance(value, str) and value.lstrip().startswith(('=', '+', '-', '@')):
        return "'" + value
    return value


def export(folder, state):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=task.COLUMNS, lineterminator='\n')
    writer.writeheader()
    for row in state['rows'].values():
        writer.writerow({k: safe(v) for k, v in row.items()})
    save(folder / 'results.csv', '\ufeff' + buf.getvalue())
    task.files(folder, state, save)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(key, path, params, token, cap):
    url = 'https://onefeedapi.com/v1/' + path + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + key,
        'X-Max-Price': format(Decimal(cap) / 1000000, 'f'), 'Idempotency-Key': token})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=100) as r:
            return json.load(r)
    except urllib.error.HTTPError as err:
        raise ValueError(f'HTTP {err.code}. Check usage before retrying. Keep this checkpoint.') from None
    except (OSError, ValueError, TimeoutError):
        raise ValueError('Unconfirmed response. Resume the same run, never start a duplicate.') from None


def run(folder, config, budget, steps, key=None, send=request):
    jobs = task.plan(config)
    if not jobs:
        raise ValueError('Empty input')
    fingerprint = hashlib.sha256(json.dumps([task.NAME, config, bool(key),
        hashlib.sha256((key or '').encode()).hexdigest()], sort_keys=True).encode()).hexdigest()
    checkpoint = folder / 'state.json'
    state = json.loads(checkpoint.read_text(encoding='utf8')) if checkpoint.exists() else {
        'signature': fingerprint, 'index': 0, 'step': 0, 'reserved': 0, 'rows': {}, 'seen': []}
    if state['signature'] != fingerprint:
        raise ValueError('Input, mode or API key changed. Keep the original configuration to resume.')
    samples = None if key else json.loads((HERE / 'responses.json').read_text(encoding='utf8'))

    def commit():
        save(checkpoint, json.dumps(state, ensure_ascii=False))

    export(folder, state)
    for _ in range(steps):
        if state['index'] >= len(jobs):
            break
        job = jobs[state['index']]
        path, params, price = job
        cap = micros(price)
        params = dict(params, view='full')
        if state.get('job'):
            params = {'job': state['job'], 'view': 'full'}
        elif state.get('cursor'):
            params['cursor'] = state['cursor']
        if key and state.get('expires') and state['expires'] <= time.time() and not state.get('job'):
            raise ValueError('Cursor expired. No automatic restart.')
        if not state.get('pending'):
            # A transcription and every poll share a single maximum allocation.
            amount = 0 if state.get('job') else cap
            if state['reserved'] + amount > budget:
                print('Stopped before request: budget limit.')
                break
            state['reserved'] += amount
            state['pending'] = uuid.uuid4().hex
            state['started'] = time.time()
            commit()
        elif state['reserved'] > budget:
            raise ValueError('Budget below existing allocation')
        if key:
            if time.time() - state['started'] >= 23 * 3600 or time.time() < state['started']:
                raise ValueError('Uncertain request outside safe retry window. Reconcile manually.')
            time.sleep(max(0, state.get('after', 0) - time.time()))
            response = send(key, path, params, state['pending'], cap)
        else:
            response = samples[state['step']]
        if response.get('code') != 'ok':
            raise ValueError('Request failed. Inspect usage before continuing.')
        billing = response.get('meta', {}).get('billing', {})
        if billing.get('currency') != 'USD' or micros(billing.get('amount')) > cap:
            raise ValueError('Unexpected billing. Check usage.')
        charged = state.get('job_spend', 0) + micros(billing['amount'])
        if charged > cap:
            raise ValueError('Cumulative billing exceeds the allocation. Check usage.')
        done = task.consume(job, response, state, config)
        state['job_spend'] = charged if state.get('job') and not done else 0
        if done:
            state['index'] += 1
            for k in ('cursor', 'job', 'expires', 'after'):
                state.pop(k, None)
            state['seen'] = []
        del state['pending']
        state['step'] += 1
        commit()
        export(folder, state)
    print('Complete' if state['index'] == len(jobs) else 'Paused',
          len(state['rows']), 'rows. Allocated USD ceiling:', state['reserved'] / 1000000)
    return state


def main():
    p = argparse.ArgumentParser(description=task.NAME)
    p.add_argument('--live', action='store_true')
    p.add_argument('--input', type=Path)
    p.add_argument('--budget')
    p.add_argument('--steps', type=int, default=100)
    p.add_argument('--run', default='demo')
    a = p.parse_args()
    key = os.environ.get('ONEFEED_API_KEY') if a.live else None
    if a.live and (not key or not a.budget or not a.input or a.run == 'demo'):
        p.error('Live requires ONEFEED_API_KEY, --input, --budget and a unique --run name')
    if not a.live and a.input:
        p.error('Offline mode uses the bundled sample only')
    if not re.fullmatch('[A-Za-z0-9_-]{1,64}', a.run) or a.steps < 1:
        p.error('Invalid run name or step limit')
    os.umask(0o077)
    folder = Path.home() / '.onefeedapi-examples' / task.NAME / a.run
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    config = json.loads((a.input or HERE / 'input.json').read_text(encoding='utf8'))
    if key and config == json.loads((HERE / 'input.json').read_text(encoding='utf8')):
        p.error('Replace the bundled sample with your own input before using live mode')
    lock = sqlite3.connect(folder / 'lock.sqlite', timeout=0)
    try:
        lock.execute('BEGIN EXCLUSIVE')
        run(folder, config, micros(a.budget or '1'), a.steps, key)
        print(folder / 'results.csv')
    finally:
        lock.close()


if __name__ == '__main__':
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError, sqlite3.Error, IndexError) as e:
        raise SystemExit(str(e) if isinstance(e, ValueError) else 'Check inputs, output permissions or concurrent run.')
