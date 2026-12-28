#!/usr/bin/env python3
"""Normalise supported Copilot exam JSON formats before validation/import."""
import json, sys
from pathlib import Path

SUBJECTS={'mathematics':'Maths','maths':'Maths','physics':'Physics','aerospace':'Aerospace','combined':'Combined'}

def subject(value):
    if not isinstance(value,str) or value.lower() not in SUBJECTS:
        raise ValueError(f'Unsupported subject: {value!r}')
    return SUBJECTS[value.lower()]

def convert(obj):
    if 'exam' in obj:
        return obj
    required={'title','subject','duration_minutes','feedback_mode','questions'}
    if not required.issubset(obj):
        raise ValueError('Missing examination fields: '+', '.join(sorted(required-set(obj))))
    if obj.get('total_questions',len(obj['questions'])) != len(obj['questions']):
        raise ValueError('total_questions disagrees with questions length')
    qs=[]
    for i,q in enumerate(obj['questions'],1):
        for field in ('subject','topic','question','options','correct_answer','worked_solution'):
            if field not in q: raise ValueError(f'Question {i}: missing {field}')
        if q['correct_answer'] not in ('A','B','C','D'):
            raise ValueError(f'Question {i}: correct_answer must be A-D')
        if not isinstance(q['options'],dict) or set(q['options']) != set('ABCD'):
            raise ValueError(f'Question {i}: options must contain A, B, C, D')
        qs.append({'position':i,'subject':subject(q['subject']),'topic':q['topic'],
                   'question_text':q['question'],'options':q['options'],
                   'correct_option':q['correct_answer'],'worked_solution':q['worked_solution']})
    return {'schema_version':'1.0','exam':{'title':obj['title'],
        'subject':subject(obj['subject']),'duration_minutes':obj['duration_minutes'],
        'feedback_mode':obj['feedback_mode'],'difficulty':obj.get('difficulty','Advanced')},'questions':qs}

def main():
    for name in sys.argv[1:]:
        path=Path(name)
        original=json.loads(path.read_text(encoding='utf-8'))
        converted=convert(original)
        if converted != original:
            path.write_text(json.dumps(converted,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            print(f'Normalised {path}')
        else: print(f'Already canonical: {path}')
if __name__=='__main__':
    if len(sys.argv)<2: sys.exit('Usage: normalize_exam.py file.json [file.json ...]')
    main()
