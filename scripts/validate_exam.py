#!/usr/bin/env python3
"""Validate Copilot exam JSON; non-zero exit code prevents publication."""
import json, sys
from pathlib import Path
from jsonschema import Draft202012Validator

def main():
    if len(sys.argv) < 2:
        print('Usage: python scripts/validate_exam.py FILE.json [FILE.json ...]', file=sys.stderr)
        return 2
    schema = json.loads(Path(__file__).resolve().parent.parent.joinpath('exam-schema.json').read_text())
    validator = Draft202012Validator(schema)
    failed = False
    for filename in sys.argv[1:]:
        try:
            obj = json.loads(Path(filename).read_text(encoding='utf-8'))
            errors = [f"{'.'.join(map(str,e.absolute_path)) or 'root'}: {e.message}" for e in validator.iter_errors(obj)]
            if not errors:
                positions = [q['position'] for q in obj['questions']]
                if sorted(positions) != list(range(1,len(positions)+1)):
                    errors.append('Question positions must be unique and consecutive from 1')
                if obj['exam']['subject'] != 'Combined' and any(q['subject'] != obj['exam']['subject'] for q in obj['questions']):
                    errors.append('Question subjects must match the examination subject')
            if errors:
                failed = True
                print(f'INVALID: {filename}',file=sys.stderr)
                for e in errors: print('  - '+e,file=sys.stderr)
            else: print(f'VALID: {filename} ({len(positions)} questions)')
        except (OSError,json.JSONDecodeError) as e:
            failed = True
            print(f'INVALID: {filename}: {e}',file=sys.stderr)
    return 1 if failed else 0
if __name__ == '__main__': sys.exit(main())
