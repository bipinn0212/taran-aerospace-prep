#!/usr/bin/env python3
"""Archive and import validated exams. Run only inside trusted GitHub Actions."""
import hashlib, json, os, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo 

ROOT=Path(__file__).resolve().parent.parent
CODES={'Maths':'MATH','Physics':'PHYS','Aerospace':'AERO','Combined':'COMB'}

def api(table, method='GET', data=None, query=''):
    url=os.environ['SUPABASE_URL'].rstrip('/')+'/rest/v1/'+table+query
    key=os.environ['SUPABASE_SECRET_KEY']
    headers={'apikey':key,'Content-Type':'application/json','Prefer':'return=representation'}
    if key.startswith('eyJ'): headers['Authorization']='Bearer '+key
    req=urllib.request.Request(url,data=json.dumps(data).encode() if data is not None else None,headers=headers,method=method)
    try:
        with urllib.request.urlopen(req,timeout=30) as r: return json.loads(r.read() or b'[]')
    except urllib.error.HTTPError as e: raise RuntimeError(f'Supabase {method} {table}: HTTP {e.code}: {e.read().decode()[:500]}') from e

def process(source):
    raw=source.read_bytes(); exam=json.loads(raw); subject=exam['exam']['subject']; code=CODES[subject]
    digest=hashlib.sha256(raw).hexdigest()
    # A content digest identifies a particular generated paper across retries.
    prior=api('exams',query='?source_file=like.*'+digest[:16]+'*&select=id,external_id,status')
    if prior:
        if prior[0]['status']=='published':
            print(f'Already imported: {source} -> {prior[0]["external_id"]}');return False
        raise RuntimeError('An earlier partial import exists. Inspect the draft before retrying.')
    archive=ROOT/'examinations'
    numbers=[]
    for p in archive.rglob('*.json') if archive.exists() else []:
        m=re.search(rf'-{code}-(\d+)\.json$',p.name)
        if m: numbers.append(int(m.group(1)))
    seq=max(numbers,default=0)+1
    day=datetime.now(ZoneInfo('Europe/Stockholm')).strftime('%Y%m%d')
    external=f'{day}-{code}-{seq:03d}'
    target=archive/day[:4]/day[4:6]/day[6:8]/subject/(external+'.json')
    if target.exists(): raise RuntimeError(f'Archive collision: {target}')
    # Keep original content intact in the archive.
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(raw)
    rel=str(target.relative_to(ROOT))
    record={'title':exam['exam']['title'],'subject':subject,'duration_minutes':exam['exam']['duration_minutes'],
      'feedback_mode':exam['exam']['feedback_mode'],'status':'draft','external_id':external,
      'source_file':rel+'#'+digest[:16],'imported_at':datetime.now(ZoneInfo('UTC')).isoformat()}
    try:
        rows=api('exams','POST',[record]);eid=rows[0]['id']
        questions=[{'exam_id':eid,'subject':q['subject'],'topic':q['topic'],'question_text':q['question_text'],
                    'options':q['options'],'position':q['position']} for q in exam['questions']]
        created=api('questions','POST',questions)
        by_position={q['position']:q for q in created}
        answers=[{'question_id':by_position[q['position']]['id'],'correct_option':q['correct_option'],
                  'worked_solution':q['worked_solution']} for q in exam['questions']]
        api('answer_keys','POST',answers)
        api('exams','PATCH',{'status':'published'},'?id=eq.'+eid)
    except Exception:
        print(f'Import failed; archive retained at {rel}. Check Supabase for partial draft.',file=sys.stderr)
        raise
    source.unlink()
    print(f'Published {external}: {rel} ({len(questions)} questions)')
    return True

def main():
    files=sorted((ROOT/'ingestion/incoming').glob('*.json'))
    if not files: print('No incoming examinations');return
    for f in files: process(f)
if __name__=='__main__': main()
