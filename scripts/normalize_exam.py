#!/usr/bin/env python3
"""Normalise Copilot exam JSON in place before schema validation.

Usage: python scripts/normalize_exam.py ingestion/incoming/*.json
"""
import json
import sys
from pathlib import Path

LABELS = {'A', 'B', 'C', 'D'}
SUBJECTS = {'mathematics': 'Maths', 'maths': 'Maths', 'physics': 'Physics', 'aerospace': 'Aerospace'}


def subject(value):
    if not isinstance(value, str) or value.strip().lower() not in SUBJECTS:
        raise ValueError(f'Unsupported subject: {value!r}')
    return SUBJECTS[value.strip().lower()]


def options_map(value, index):
    if isinstance(value, dict):
        result = value
    elif isinstance(value, list):
        result = {}
        for entry in value:
            if not isinstance(entry, dict) or not isinstance(entry.get('id'), str) or not isinstance(entry.get('text'), str):
                raise ValueError(f'Question {index}: options must contain id and text strings')
            key = entry['id']
            if key in result:
                raise ValueError(f'Question {index}: duplicate option {key}')
            result[key] = entry['text']
    else:
        raise ValueError(f'Question {index}: unsupported options format')
    if set(result) != LABELS or not all(isinstance(v, str) and v.strip() for v in result.values()):
        raise ValueError(f'Question {index}: options must contain non-empty A, B, C, D')
    return {key: result[key] for key in 'ABCD'}


def convert(data):
    if 'exam' in data:
        return data  # Already canonical; schema validator handles it.
    exam_subject = subject(data.get('subject'))
    exam = {
        'title': data.get('title'),
        'subject': exam_subject,
        'duration_minutes': data.get('duration_minutes'),
        'difficulty': data.get('difficulty', 'Advanced'),
        'feedback_mode': data.get('feedback_mode', 'immediate'),
    }
    questions = []
    for i, q in enumerate(data['questions'], 1):
        q_subject = subject(q.get('subject', data.get('subject')))
        if q_subject != exam_subject:
            raise ValueError(f'Question {i}: subject differs from exam subject')
        correct = q.get('correct_option', q.get('correct_answer'))
        if correct not in LABELS:
            raise ValueError(f'Question {i}: invalid correct answer {correct!r}')
        questions.append({
            'position': q.get('position', i),
            'subject': q_subject,
            'topic': q.get('topic'),
            'question_text': q.get('question_text', q.get('question')),
            'options': options_map(q.get('options'), i),
            'correct_option': correct,
            'worked_solution': q.get('worked_solution'),
        })
    if data.get('total_questions') is not None and data['total_questions'] != len(questions):
        raise ValueError('total_questions does not match questions length')
    return {'schema_version': '1.0', 'exam': exam, 'questions': questions}


def main():
    if len(sys.argv) < 2:
        raise SystemExit('Usage: normalize_exam.py FILE.json [FILE.json ...]')
    # Prepare all results first; do not modify any file if a conversion fails.
    converted = []
    for name in sys.argv[1:]:
        path = Path(name)
        original = json.loads(path.read_text(encoding='utf-8'))
        converted.append((path, convert(original)))
    for path, result in converted:
        path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'Normalised: {path}')


if __name__ == '__main__':
    main()
