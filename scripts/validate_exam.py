#!/usr/bin/env python3
"""Validate examination schema, question numbering, and common MathJax/LaTeX defects."""
import json
import re
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

# Deliberately bounded checks: syntax linting is not a TeX compiler or maths proof.
MATH = re.compile(r'\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$|(?<!\$)\$[^$\n]+\$(?!\$)')
KNOWN = {'sqrt','frac','dfrac','tfrac','pi','theta','Delta','alpha','beta','gamma','lambda',
         'mu','sigma','omega','phi','sin','cos','tan','ln','log','exp','int','sum','prod',
         'lim','infty','in','notin','le','leq','ge','geq','neq','pm','mp','cdot','times',
         'vec','mathbf','mathrm','text','left','right','begin','end','overline','hat','cup',
         'bar','dot','ddot','partial','nabla','to','rightarrow','approx','equiv','lVert', 'rVert', 'ne',
         'circ','degree','quad','qquad','geqslant','leqslant','operatorname'}

def latex_errors(text, path):
    errors=[]
    if not isinstance(text,str): return [f'{path}: expected text']
    if '\\'*2 in text:
        errors.append(f'{path}: doubled backslash; check JSON escaping')
    spans=list(MATH.finditer(text))
    outside=MATH.sub('',text)
    if re.search(r'\\(?:\(|\)|\[|\])',outside) or '$' in outside:
        errors.append(f'{path}: unmatched math delimiter')
    for m in spans:
        value=m.group()
        if value.startswith('\\('): body=value[2:-2]
        elif value.startswith('\\['): body=value[2:-2]
        elif value.startswith('$$'): body=value[2:-2]
        else: body=value[1:-1]
        if not body.strip(): errors.append(f'{path}: empty math expression')
        if body.count('{')!=body.count('}'):
            errors.append(f'{path}: unbalanced TeX braces')
        for command in re.findall(r'\\([A-Za-z]+)',body):
            if command not in KNOWN:
                errors.append(f'{path}: unknown LaTeX command \\{command} (extend allowlist after review)')
    return errors

def validate_content(obj):
    errors=[]
    positions=[q['position'] for q in obj['questions']]
    if sorted(positions)!=list(range(1,len(positions)+1)):
        errors.append('Question positions must be unique and consecutive from 1')
    if obj['exam']['subject']!='Combined' and any(q['subject']!=obj['exam']['subject'] for q in obj['questions']):
        errors.append('Question subjects must match the examination subject')
    for q in obj['questions']:
        p=f"questions.{q['position']}"
        for field in ('question_text','worked_solution'):
            errors.extend(latex_errors(q[field],f'{p}.{field}'))
        for label,value in q['options'].items():
            errors.extend(latex_errors(value,f'{p}.options.{label}'))
    return errors

def main():
    if len(sys.argv)<2:
        print('Usage: python scripts/validate_exam.py FILE.json [FILE.json ...]',file=sys.stderr)
        return 2
    schema=json.loads(Path(__file__).resolve().parent.parent.joinpath('exam-schema.json').read_text())
    validator=Draft202012Validator(schema)
    failed=False
    for filename in sys.argv[1:]:
        try:
            obj=json.loads(Path(filename).read_text(encoding='utf-8'))
            errors=[f"{'.'.join(map(str,e.absolute_path)) or 'root'}: {e.message}" for e in validator.iter_errors(obj)]
            if not errors: errors.extend(validate_content(obj))
            if errors:
                failed=True
                print(f'INVALID: {filename}',file=sys.stderr)
                for e in errors: print('  - '+e,file=sys.stderr)
            else: print(f"VALID: {filename} ({len(obj['questions'])} questions)")
        except (OSError,json.JSONDecodeError,ValueError,KeyError,TypeError) as e:
            failed=True
            print(f'INVALID: {filename}: {e}',file=sys.stderr)
    return 1 if failed else 0
if __name__=='__main__':sys.exit(main())
