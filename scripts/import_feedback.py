#!/usr/bin/env python3
"""Import reviewed feedback via existing Supabase REST credentials. No overwrite."""
import json, os, sys, urllib.request, urllib.error
from pathlib import Path
from urllib.parse import quote
ROOT = Path(__file__).resolve().parent.parent
INCOMING = ROOT / 'ingestion' / 'feedback'
ARCHIVE = ROOT / 'ingestion' / 'feedback-archive'

def api(table, method='GET', data=None, query=''):
    url = os.environ['SUPABASE_URL'].rstrip('/') + '/rest/v1/' + table + query
    key = os.environ['SUPABASE_SECRET_KEY']
    headers = {'apikey': key, 'Content-Type': 'application/json', 'Prefer': 'return=representation'}
    if key.startswith('eyJ'):
        headers['Authorization'] = 'Bearer ' + key
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            return json.loads(response.read() or b'[]')
    except urllib.error.HTTPError as error:
        raise RuntimeError(f'{method} {table} HTTP {error.code}: {error.read().decode()[:500]}') from error

def get(table, filters, fields):
    params = '&'.join(f'{k}=eq.{quote(str(v), safe="")}' for k, v in filters.items())
    return api(table, query='?' + params + '&select=' + fields)

def process(path):
    obj = json.loads(path.read_text(encoding='utf-8'))
    title = obj.get('exam_title')
    items = obj.get('questions')
    if not isinstance(title, str) or not title.strip() or not isinstance(items, list) or not items:
        raise ValueError(f'{path.name}: invalid feedback root')
    positions = []
    for item in items:
        pos = item.get('question_position')
        if type(pos) is not int or pos < 1 or not isinstance(item.get('solution_steps'), list) or not item['solution_steps']:
            raise ValueError(f'{path.name}: invalid position or solution_steps')
        if not isinstance(item.get('option_elimination'), dict) or not isinstance(item.get('common_mistakes'), list):
            raise ValueError(f'{path.name}: invalid option_elimination/common_mistakes')
        if item.get('faster_method') is not None and not isinstance(item['faster_method'], str):
            raise ValueError(f'{path.name}: invalid faster_method')
        if item.get('key_takeaway') is not None and not isinstance(item['key_takeaway'], str):
            raise ValueError(f'{path.name}: invalid key_takeaway')
        positions.append(pos)
    if sorted(positions) != list(range(1, len(items)+1)):
        raise ValueError(f'{path.name}: positions must be unique and consecutive')
    exams = get('exams', {'title': title}, 'id,title,status,feedback_mode')
    if len(exams) != 1 or exams[0]['status'] != 'published' or exams[0]['feedback_mode'] != 'delayed':
        raise ValueError(f'{path.name}: require one published delayed-feedback exam with exact title; found {len(exams)}')
    eid = exams[0]['id']
    questions = get('questions', {'exam_id': eid}, 'id,position')
    if len(questions) != len(items) or sorted(q['position'] for q in questions) != positions:
        raise ValueError(f'{path.name}: database questions do not match feedback positions')
    by_pos = {q['position']: q['id'] for q in questions}
    if len(by_pos) != len(items):
        raise ValueError(f'{path.name}: duplicate database positions')
    # Query existing feedback for all question IDs. This is a non-overwriting import.
    ids = ','.join(by_pos[p] for p in positions)
    existing = api('question_feedback', query='?question_id=in.(' + ids + ')&select=question_id')
    if existing:
        raise ValueError(f'{path.name}: {len(existing)} existing feedback rows; refusing overwrite/partial import')
    target = ARCHIVE / path.name
    if target.exists():
        raise RuntimeError(f'{path.name}: archive target already exists; refusing import')
    records = [dict(question_id=by_pos[i['question_position']], solution_steps=i['solution_steps'],
                    faster_method=i.get('faster_method'), option_elimination=i['option_elimination'],
                    common_mistakes=i['common_mistakes'], key_takeaway=i.get('key_takeaway')) for i in items]
    created = api('question_feedback', 'POST', records)
    if len(created) != len(records):
        raise RuntimeError(f'{path.name}: unexpected inserted row count {len(created)}')
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    path.rename(target)
    print(f'Imported {len(created)} feedback rows for exam {eid}; archived {target}')

def main():
    files = sorted(INCOMING.glob('*.json'))
    if not files:
        print('No feedback files pending')
    for file in files:
        process(file)

if __name__ == '__main__':
    main()
