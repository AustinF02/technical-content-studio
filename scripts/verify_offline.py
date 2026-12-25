#!/usr/bin/env python3
"""Run public stdlib verification; this is not the private security gate."""
import ast
import json
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent


def main():
    for skill in ['aws-technical-content-studio', 'technical-blog-editor']:
        text = (ROOT / 'skills' / skill / 'SKILL.md').read_text(encoding='utf-8')
        # Dependency-free check of these two simple frontmatters, not a YAML parser.
        frontmatter = text.split('---', 2)
        if len(frontmatter) != 3 or frontmatter[0].strip():
            raise ValueError('Missing skill frontmatter')
        fields = dict(line.split(': ', 1) for line in frontmatter[1].strip().splitlines())
        if fields.get('name') != skill or not fields.get('description', '').strip():
            raise ValueError('Invalid skill discovery metadata')
    print('Skill name/description frontmatter subset: OK (not full YAML validation)', flush=True)
    for path in sorted(list((ROOT / 'skills').rglob('*.py')) +
                       list((ROOT / 'tests').rglob('*.py')) + list((ROOT / 'scripts').glob('*.py'))):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path.relative_to(ROOT)))
    for path in sorted((ROOT / 'skills').rglob('*.json')):
        # Optional textlint dependencies are deliberately outside this stdlib check.
        if 'node_modules' not in path.parts:
            json.loads(path.read_text(encoding='utf-8'))
    print('Python syntax and bundled JSON: OK', flush=True)
    commands = [
        [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', directory, '-q']
        for directory in ['tests/personalization', 'tests/quality_unit',
                          'tests/onboarding_unit', 'tests/integration']
    ]
    for command in commands:
        result = subprocess.run(command, cwd=ROOT, check=False)
        if result.returncode:
            return result.returncode
    result = subprocess.run([sys.executable, '-B', 'tests/evaluation/run_evaluation.py'],
                            cwd=ROOT, capture_output=True, text=True, check=False)
    report = json.loads(result.stdout)
    print(json.dumps({key: report[key] for key in ['counts', 'source_fingerprints_unchanged',
          'effects', 'semantic_manual', 'onboarding_host_behavior']}, indent=2))
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    return result.returncode


if __name__ == '__main__':
    raise SystemExit(main())
