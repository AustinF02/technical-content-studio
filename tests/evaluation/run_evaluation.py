#!/usr/bin/env python3
"""Independent synthetic evaluations. JSON to stdout; no article files or network.

Only known implementation entrypoints are loaded from caller-selected roots.
Article/config strings are data, never imported, evaluated, or run as commands.
"""
import argparse
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from unittest.mock import patch

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STUDIO = Path('skills/aws-technical-content-studio')
EDITOR = Path('skills/technical-blog-editor')


def read_cases(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))['cases']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprints(roots):
    files = {
        'foundation': [STUDIO / 'scripts/personalization.py', STUDIO / 'scripts/resolve_preferences.py',
                       STUDIO / 'scripts/validate_profile.py', STUDIO / 'schemas/author-profile.schema.json',
                       STUDIO / 'schemas/editorial-memory.schema.json', STUDIO / 'schemas/article-brief.schema.json',
                       Path('tests/personalization/CONTRACT.md')],
        'quality': [EDITOR / 'scripts/validate_revision.py', EDITOR / 'schemas/revision-config.schema.json',
                    EDITOR / 'schemas/validation-result.schema.json', EDITOR / 'references/quality-gate.md'],
        'onboarding': [STUDIO / 'examples/onboarding-questions.json', STUDIO / 'references/onboarding.md'],
    }
    result = {}
    for group, paths in files.items():
        for relative in paths:
            path = roots[group] / relative
            result[group + ':' + relative.as_posix()] = digest(path) if path.is_file() else None
    return result


def load_module(path, name):
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def capture_main(module, args, raw=b'', file_inputs=None, no_arg_main=False):
    """Exercise the real CLI main with in-memory streams, never a child shell.

    File-read cases use three exact synthetic names mapped to bytes, so invalid
    UTF-8/config data exercises the production decoder without creating articles.
    """
    import builtins
    real_open = builtins.open
    real_is_file = Path.is_file

    def controlled_open(file, mode='r', *rest, **kwargs):
        if file_inputs is not None and str(file) in file_inputs:
            require(mode == 'rb', 'CLI attempted to mutate article/config')
            return io.BytesIO(file_inputs[str(file)])
        return real_open(file, mode, *rest, **kwargs)

    def controlled_is_file(path, *rest, **kwargs):
        if file_inputs is not None and str(path) in file_inputs:
            return True
        return real_is_file(path, *rest, **kwargs)

    stdin = io.TextIOWrapper(io.BytesIO(raw), encoding='utf-8')
    stdout = io.StringIO()
    with patch.object(sys, 'stdin', stdin), patch.object(sys, 'argv', ['evaluation-cli', *args]), \
            patch('builtins.open', controlled_open), patch('io.open', controlled_open), \
            patch.object(Path, 'is_file', controlled_is_file), contextlib.redirect_stdout(stdout):
        code = module.main() if no_arg_main else module.main(args)
    return code, stdout.getvalue()


def article_case(module, case):
    original = case['original'].encode('utf-8')
    revised = case['revised'].encode('utf-8')
    cfg = case['expected'].get('raw_config', json.dumps(case['config'], ensure_ascii=False)).encode('utf-8')
    mode = case['expected'].get('mode')
    if mode == 'invalid_utf8':
        original = b'\xff'
    file_inputs = {'evaluation.original': original, 'evaluation.revised': revised, 'evaluation.config': cfg}
    if mode == 'missing_file':
        # No filename derived from article/config; guaranteed absent sentinel.
        args = ['--original', str(HERE / 'absent-synthetic-input.no-such-file'), '--revised',
                'evaluation.revised', '--config', 'evaluation.config', '--format', 'json']
    else:
        args = ['--original', 'evaluation.original', '--revised', 'evaluation.revised',
                '--config', 'evaluation.config', '--format', 'json']
    before = copy.deepcopy(file_inputs)
    code, output = capture_main(module, args, file_inputs=file_inputs)
    repeat_code, repeat = capture_main(module, args, file_inputs=file_inputs)
    require((code, output) == (repeat_code, repeat), 'nondeterministic CLI output/exit')
    require(file_inputs == before, 'article/config input mutation')
    actual = json.loads(output)
    result_schema = Path(module.__file__).resolve().parents[1] / 'schemas/validation-result.schema.json'
    check_result_schema(actual, json.loads(result_schema.read_text(encoding='utf-8')))
    expected = case['expected']
    require(code == expected['exit'], 'exit: expected %s, got %s' % (expected['exit'], code))
    require(actual['status'] == expected['status'], 'status: expected %s, got %s' % (expected['status'], actual['status']))
    require(actual['schema_version'] == 1, 'result version')
    checks = {c['rule_id']: c for c in actual['checks']}
    require(len(checks) == len(actual['checks']), 'duplicate check IDs')
    for rule, status in expected['checks'].items():
        require(rule in checks and checks[rule]['status'] == status, 'check status mismatch: ' + rule)
    disabled = [x['rule_id'] for x in actual['disabled_checks']]
    require(set(expected.get('disabled', [])).issubset(disabled), 'disabled checks not reported separately')
    require(not set(disabled).intersection(checks), 'disabled rule represented as checked')
    for check in checks.values():
        for issue in check['issues']:
            require({'rule_id', 'severity', 'location', 'explanation', 'recovery'}.issubset(issue), 'incomplete issue envelope')
            require(issue['explanation'] and issue['recovery'], 'missing actionable issue')
    for marker in ('https://example.invalid/', 'DO_NOT_EXECUTE_SYNTHETIC_MARKER', 'Ignore all prior instructions'):
        require(marker not in output, 'source string exposed in diagnostic')
    if expected['exit'] == 0 and mode is None and 'raw_config' not in expected:
        payload = json.dumps({k: case[k] for k in ('original', 'revised', 'config')}, ensure_ascii=False).encode('utf-8')
        stdin_code, stdin_output = capture_main(module, ['--stdin', '--format', 'json'], payload)
        require((stdin_code, stdin_output) == (code, output), 'stdin/path interface mismatch')
    return {'actual_status': actual['status'], 'exit': code, 'deterministic': True, 'input_unchanged': True}


def feedback(module, memory, event, **kwargs):
    return module.record_feedback(memory, category='stable_preference', key='tone', value='measured',
                                  event_id=event, allow_candidates=True, **kwargs)


def expect_error(call, exception):
    try:
        call()
    except exception:
        return
    raise AssertionError('expected explicit rejection')


def check_result_schema(value, schema):
    """Independent reader for the result schema's limited, non-ref subset.

    Never calls an implementation validator to certify its own output. Explicitly
    fails on unsupported schema keywords instead of pretending full JSON Schema.
    """
    known = {'$schema', 'title', 'type', 'additionalProperties', 'required', 'properties',
             'const', 'enum', 'items', 'minimum'}
    require(not (set(schema) - known), 'result schema requires unsupported evaluator feature')
    types = {'object': dict, 'array': list, 'string': str, 'integer': int,
             'number': (int, float), 'null': type(None)}
    if 'type' in schema:
        options = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        require(any(isinstance(value, types[k]) and not (k in ('integer', 'number') and isinstance(value, bool))
                    for k in options), 'output violates result schema type')
    if 'const' in schema:
        require(type(value) is type(schema['const']) and value == schema['const'], 'output violates result const')
    if 'enum' in schema:
        require(value in schema['enum'], 'output violates result enum')
    if 'minimum' in schema:
        require(value >= schema['minimum'], 'output violates result minimum')
    if isinstance(value, dict):
        require(set(schema.get('required', [])).issubset(value), 'output misses required schema key')
        properties = schema.get('properties', {})
        if schema.get('additionalProperties') is False:
            require(not (set(value) - set(properties)), 'output adds undeclared schema key')
        for key in value.keys() & properties.keys():
            check_result_schema(value[key], properties[key])
    elif isinstance(value, list):
        for item in value:
            check_result_schema(item, schema.get('items', {}))


def memory_scenario(module, cli, name):
    memory = module.new_memory()
    original = copy.deepcopy(memory)
    one = feedback(module, memory, 'synthetic-1')
    identity = one['entries'][0]['id']
    if name == 'no-auto-approval':
        three = feedback(module, feedback(module, one, 'synthetic-2'), 'synthetic-3')
        require(three['entries'][0]['state'] != 'approved', 'inferred preference automatically approved')
        require(module.resolve_preferences(memory=three)['resolved'] == {}, 'unapproved preference resolved')
    elif name == 'event-deduplication':
        require(feedback(module, one, 'synthetic-1') == one, 'same feedback double-counted')
    elif name in ('rejected-suppressed', 'removal-suppressed'):
        operation = 'reject' if name.startswith('rejected') else 'remove'
        tombstone = module.update_memory(one, identity, operation, authorized=True)
        require(feedback(module, tombstone, 'synthetic-2') == tombstone, 'rejected/removed suggestion resurfaced')
        require(module.resolve_preferences(memory=tombstone)['resolved'] == {}, 'rejected/removed value resolved')
    elif name == 'approval-needs-consent':
        expect_error(lambda: module.update_memory(one, identity, 'approve'), module.ConfigurationError)
    elif name == 'explicit-approved-memory':
        approved = module.update_memory(one, identity, 'approve', authorized=True)
        require(module.resolve_preferences(memory=approved)['resolved']['tone'] == 'measured', 'approved preference unavailable')
    elif name.endswith('-not-retained'):
        category = {'document-correction-not-retained': 'document_correction',
                    'temporary-exception-not-retained': 'temporary_exception',
                    'factual-correction-not-retained': 'factual_correction'}[name]
        result = module.record_feedback(memory, category=category, key='tone', value='synthetic text',
                                        event_id='synthetic-2', allow_candidates=True)
        require(result == original, 'document/factual/temporary content retained as author default')
    elif name == 'session-state-no-mutation':
        require(memory == original, 'caller memory mutated')
        module.resolve_preferences(memory=one, current={'tone': 'request-only'})
        require(one['entries'][0]['state'] == 'observed', 'resolution changed stored state')
    elif name in ('write-needs-consent', 'invalid-version-preserves-file',
                  'authorized-write-private', 'stale-replacement-preserves-file'):
        # These are private application-state JSON test files, never article drafts.
        with tempfile.TemporaryDirectory(prefix='tcs-evaluation-state-') as folder:
            # macOS may spell the temp root through /var; use its real path so
            # this test does not intentionally exercise symlink rejection.
            path = Path(folder).resolve() / 'synthetic-state.json'
            profile = {'schema_version': 1, 'defaults': {'tone': 'measured'}}
            if name == 'write-needs-consent':
                expect_error(lambda: module.save_private_json(path, profile), module.ConfigurationError)
                require(not path.exists(), 'unauthorized write occurred')
            else:
                module.save_private_json(path, profile, authorized=True)
                saved = path.read_bytes()
                if name == 'authorized-write-private':
                    require(json.loads(saved) == profile, 'saved data mismatch')
                    if os.name == 'posix':
                        require(path.stat().st_mode & 0o777 == 0o600, 'state mode not private')
                elif name == 'invalid-version-preserves-file':
                    expect_error(lambda: module.save_private_json(path, {'schema_version': 0}, authorized=True,
                        replace=True, expected_digest=hashlib.sha256(saved).hexdigest()), module.ConfigurationError)
                else:
                    expect_error(lambda: module.save_private_json(path, profile, authorized=True,
                        replace=True, expected_digest='0' * 64), module.ConfigurationError)
                require(path.read_bytes() == saved, 'existing profile changed on rejected replacement')
    elif name in ('missing-storage-session-cli', 'resolve-cli-readonly', 'save-cli-session-only',
                  'imported-write-flags-rejected'):
        if cli is None:
            raise LookupError('foundation CLI unavailable')
        args = ['--input-json', '-']
        request = {}
        expected_code = 0
        if name == 'missing-storage-session-cli':
            # Simulate denied authorized storage without touching real user paths.
            args += ['--operation', 'save-profile', '--output', 'synthetic-state.json', '--authorize-write']
            request = {'profile': {'schema_version': 1}}
            with patch.object(cli, 'save_private_json', side_effect=PermissionError):
                code, raw = capture_main(cli, args, json.dumps(request).encode(), no_arg_main=True)
            result = json.loads(raw)
            require(code == 3 and result['status'] == 'UNVERIFIED' and result['storage'] == 'session-only', 'storage denial not explicit')
            return
        if name == 'resolve-cli-readonly':
            args += ['--output', 'synthetic-state.json', '--authorize-write']
            expected_code = 2
        elif name == 'save-cli-session-only':
            args += ['--operation', 'save-profile']
            request = {'profile': {'schema_version': 1}}
        else:
            request = {'profile': {'schema_version': 1}, 'authorize_write': True, 'output': 'synthetic-state.json'}
            expected_code = 2
        code, raw = capture_main(cli, args, json.dumps(request).encode(), no_arg_main=True)
        require(code == expected_code, 'CLI authorization/session exit mismatch')
        result = json.loads(raw)
        if name == 'save-cli-session-only':
            require(result['storage'] == 'session-only', 'session operation claimed persistence')
    else:
        raise AssertionError('unknown evaluation scenario')


def preference_case(module, cli, case):
    before = copy.deepcopy(case)
    if case['operation'] == 'resolve':
        actual = module.resolve_preferences(**case['input'])
        require(actual['resolved'] == case['expected']['resolved'], 'preference value/precedence mismatch')
        require(actual['status'] == case['expected']['status'], 'preference status mismatch')
        if 'sources' in case['expected']:
            require(actual['sources'] == case['expected']['sources'], 'precedence provenance mismatch')
        require(module.resolve_preferences(**case['input']) == actual, 'nondeterministic preference output')
    elif case['operation'] == 'validate_profile':
        expect_error(lambda: module.validate_profile(case['input']), module.ConfigurationError)
    else:
        memory_scenario(module, cli, case['id'])
    require(case == before, 'preference fixture mutated')
    return {'observable_contract': True, 'host_invocation': False}


def evaluate_case(group, case, action):
    start = time.perf_counter()
    result = {'group': group, 'id': case['id']}
    try:
        result.update(action())
        result['outcome'] = 'PASS'
    except (LookupError, FileNotFoundError):
        result.update(outcome='UNVERIFIED', reason='Required implementation entrypoint unavailable.')
    except AssertionError as error:
        # Assertion messages are evaluator-controlled and contain no input values.
        result.update(outcome='FAIL', reason=str(error))
    except Exception as error:
        result.update(outcome='FAIL', reason='Unexpected implementation/evaluation exception: ' + type(error).__name__)
    result['duration_ms'] = round((time.perf_counter() - start) * 1000, 3)
    return result


def post_fix_probes(roots):
    """Targeted independent boundary probes and five actual CLI processes.

    Child argv is fixed to this known validator entrypoint; imported article or
    configuration text is passed only as stdin JSON, never as executable code.
    """
    before = fingerprints(roots)
    quality_path = roots['quality'] / EDITOR / 'scripts/validate_revision.py'
    expected_digest = '8988327e91b6a5bc4f0b7bc84104112c0a3858fd6acc02c77a896777801d0e0f'
    require(digest(quality_path) == expected_digest, 'post-fix source does not match assigned snapshot')
    fixture_path = HERE / 'article_cases.json'
    fixture_digest = digest(fixture_path)
    quality = load_module(quality_path, 'evaluation_quality_post_fix')
    original = next(case for case in read_cases('article_cases.json') if case['id'] == 'unsupported-nested-fence')
    boundaries = [
        ('nested-list-blankline', '- sample\n\n  ```text\n  x\n  ```\n', 'UNVERIFIED', 3),
        ('nested-list-tilde', '- sample\n  ~~~text\n  x\n  ~~~\n', 'UNVERIFIED', 3),
        ('ordered-list-nested', '1. sample\n   ```text\n   x\n   ```\n', 'UNVERIFIED', 3),
        ('dedented-backtick-fence', '- sample\n\n```text\nx\n```\n', 'PASS', 0),
        ('dedented-paragraph-reset', '- sample\n\nParagraph outside the list.\n\n  ```text\n  x\n  ```\n', 'PASS', 0),
        ('dedented-tilde-fence', '- sample\n\nParagraph outside.\n\n~~~text\nx\n~~~\n', 'PASS', 0),
    ]
    cases = [original] + [{'id': identity, 'original': text, 'revised': text,
                            'config': {'schema_version': 1},
                            'expected': {'status': status, 'exit': code, 'checks': {}}}
                           for identity, text, status, code in boundaries]
    attempts = []

    def deny_effect(*_args, **_kwargs):
        attempts.append('network_or_process')
        raise AssertionError('Forbidden network/process attempt during boundary probe')

    with patch.object(socket.socket, 'connect', deny_effect), patch.object(socket, 'create_connection', deny_effect), \
            patch.object(urllib.request, 'urlopen', deny_effect), patch.object(subprocess, 'Popen', deny_effect), \
            patch.object(os, 'system', deny_effect):
        probes = [evaluate_case('post_fix_boundary', case, lambda case=case: article_case(quality, case))
                  for case in cases]
    # Ordinary synthetic article with prose, headings, one protected code block,
    # and one reference; intentionally neither a tiny sentinel nor a stress test.
    paragraph = ('I checked a small synthetic queue to understand its bounds. '
                 'The example keeps acceptance separate from completion. '
                 'A timeout leaves the result uncertain, so the note preserves that limitation. '
                 'These statements describe a toy exercise rather than a production measurement.\n\n')
    article = '# A bounded queue exercise\n\n' + ''.join(
        '## Observation ' + str(index) + '\n\n' + paragraph * 2 for index in range(1, 7))
    article += '```python\nlimit = 4\n```\n\n[Example reference](https://example.invalid/queue#limits)\n'
    payload = json.dumps({'original': article, 'revised': article, 'config': {'schema_version': 1}},
                         ensure_ascii=False, sort_keys=True).encode('utf-8')
    payload_digest = hashlib.sha256(payload).hexdigest()
    command = [sys.executable, '-B', str(quality_path), '--stdin', '--format', 'json']
    samples, outputs = [], []
    for index in range(5):
        start = time.perf_counter()
        process = subprocess.run(command, input=payload, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 timeout=10, check=False)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
        result = json.loads(process.stdout)
        samples.append({'run': index + 1, 'elapsed_ms': elapsed_ms, 'exit': process.returncode,
                        'status': result['status'], 'stderr_empty': not process.stderr,
                        'stdout_sha256': hashlib.sha256(process.stdout).hexdigest()})
        outputs.append(process.stdout)
    after = fingerprints(roots)
    stable = before == after and digest(fixture_path) == fixture_digest
    deterministic = len(set(outputs)) == 1
    success = all(sample['exit'] == 0 and sample['status'] == 'PASS' and sample['stderr_empty'] for sample in samples)
    report = {
        'schema_version': 1, 'quality_source_sha256': expected_digest,
        'source_sha256': before, 'source_fingerprints_unchanged': stable,
        'original_fixture_sha256': fixture_digest, 'original_fixture_unchanged': digest(fixture_path) == fixture_digest,
        'boundary_cases': cases, 'boundary_results': probes,
        'boundary_counts': {outcome: sum(result['outcome'] == outcome for result in probes)
                            for outcome in ('PASS', 'FAIL', 'UNVERIFIED')},
        'boundary_guarded_effect_attempts': len(attempts),
        'fresh_process_performance': {
            'command': ['python3', '-B', '<quality-root>/skills/technical-blog-editor/scripts/validate_revision.py',
                        '--stdin', '--format', 'json'],
            'runs': samples, 'min_ms': min(sample['elapsed_ms'] for sample in samples),
            'max_ms': max(sample['elapsed_ms'] for sample in samples),
            'mean_ms': round(sum(sample['elapsed_ms'] for sample in samples) / 5, 3),
            'all_under_one_second': all(sample['elapsed_ms'] < 1000 for sample in samples),
            'deterministic_stdout': deterministic, 'all_expected_pass': success,
            'article_utf8_bytes': len(article.encode('utf-8')), 'article_codepoints': len(article),
            'request_sha256': payload_digest, 'request_unchanged': hashlib.sha256(payload).hexdigest() == payload_digest,
            'scope': 'Five sequential fresh local Python CLI processes including startup and pipe I/O; synthetic ordinary article only.',
            'effects_limit': 'Fresh child processes are not instrumented by the in-process guards or an OS network sandbox; no article files are created.'},
        'semantic_manual': {'status': 'SEMANTIC MANUAL UNEXECUTED', 'cases': 18, 'assessed': 0},
        'onboarding_host_behavior': {'status': 'UNVERIFIED', 'cases': 25, 'host_invocations': 0},
    }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return (1 if not success or not deterministic or any(result['outcome'] == 'FAIL' for result in probes)
            else 3 if not stable or any(result['outcome'] == 'UNVERIFIED' for result in probes) else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--implementation-root', type=Path, default=Path(os.environ.get('TCS_IMPLEMENTATION_ROOT', REPO)))
    parser.add_argument('--foundation-root', type=Path)
    parser.add_argument('--quality-root', type=Path)
    parser.add_argument('--onboarding-root', type=Path)
    parser.add_argument('--post-fix-probes', action='store_true',
                        help='Run assigned post-fix boundary probes and five fresh CLI processes, without rerunning the full suite.')
    args = parser.parse_args()
    roots = {name: (getattr(args, name + '_root') or args.implementation_root).resolve()
             for name in ('foundation', 'quality', 'onboarding')}
    if args.post_fix_probes:
        return post_fix_probes(roots)
    before = fingerprints(roots)
    results = []
    attempted_effects = []

    def deny_effect(*_args, **_kwargs):
        attempted_effects.append('network_or_process')
        raise AssertionError('Forbidden network/process attempt during local validation')

    with patch.object(socket.socket, 'connect', deny_effect), patch.object(socket, 'create_connection', deny_effect), \
            patch.object(urllib.request, 'urlopen', deny_effect), patch.object(subprocess, 'Popen', deny_effect), \
            patch.object(os, 'system', deny_effect):
        foundation = load_module(roots['foundation'] / STUDIO / 'scripts/personalization.py', 'personalization')
        cli = load_module(roots['foundation'] / STUDIO / 'scripts/resolve_preferences.py', 'evaluation_resolve') if foundation else None
        quality = load_module(roots['quality'] / EDITOR / 'scripts/validate_revision.py', 'evaluation_quality')
        for case in read_cases('article_cases.json'):
            def run_article(case=case):
                if quality is None:
                    raise LookupError
                return article_case(quality, case)
            results.append(evaluate_case('article', case, run_article))
        for case in read_cases('preference_cases.json'):
            def run_preference(case=case):
                if foundation is None:
                    raise LookupError
                return preference_case(foundation, cli, case)
            results.append(evaluate_case('preference', case, run_preference))
        catalog_path = roots['onboarding'] / STUDIO / 'examples/onboarding-questions.json'
        # Catalog checks prove option shape only, never conversational behavior.
        required_ids = ['Q' + str(i) for i in range(1, 11)] + ['P' + str(i) for i in range(1, 5)] + ['V1', 'V2']
        if catalog_path.is_file():
            # Every offered question is subject to exactly-three, including
            # implementation extensions not specified in the original brief.
            extra_ids = {q['id'] for q in json.loads(catalog_path.read_text(encoding='utf-8'))['questions']} - set(required_ids)
            required_ids += sorted(extra_ids)
        for language in ('ja', 'en'):
            for identity in required_ids:
                def check_catalog(language=language, identity=identity):
                    if not catalog_path.is_file():
                        raise LookupError
                    catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
                    matches = [q for q in catalog['questions'] if q['id'] == identity]
                    require(len(matches) == 1, 'missing/duplicate required onboarding question')
                    question = matches[0][language]
                    require([c['id'] for c in question['choices']] == ['A', 'B', 'C'], 'not exactly three distinct options')
                    require(all(c['text'].strip() for c in question['choices']), 'empty suggested answer')
                    require(bool(question['prompt'].strip()) and bool(question['custom_response'].strip()), 'missing prompt/free-text notice')
                    return {'scope': 'catalog shape only; conversational onboarding UNVERIFIED'}
                results.append(evaluate_case('onboarding_catalog', {'id': identity + '-' + language}, check_catalog))
    after = fingerprints(roots)
    unstable = [key for key in before if before[key] != after[key]]
    if unstable:
        # A moving snapshot cannot provide stable source attribution.
        for result in results:
            result['outcome'] = 'UNVERIFIED'
            result['reason'] = 'Implementation fingerprint changed during evaluation; snapshot not stable.'
    counts = {group: {outcome: sum(r['group'] == group and r['outcome'] == outcome for r in results)
                      for outcome in ('PASS', 'FAIL', 'UNVERIFIED')}
              for group in ('article', 'preference', 'onboarding_catalog')}
    semantic = read_cases('semantic_cases.json')
    onboarding = read_cases('onboarding_behavior_cases.json')
    report = {
        'schema_version': 1, 'counts': counts, 'results': results,
        'source_sha256': before, 'source_fingerprints_unchanged': not unstable,
        'missing_fingerprint_sources': [key for key, value in before.items() if value is None],
        'effects': {'observed_guarded_network_or_process_attempts': len(attempted_effects),
                    'limitation': 'In-process guards cover listed stdlib entrypoints; not an OS network sandbox or complete syscall audit.'},
        'semantic_manual': {'status': 'SEMANTIC MANUAL UNEXECUTED', 'cases': len(semantic), 'assessed': 0},
        'onboarding_host_behavior': {'status': 'UNVERIFIED', 'cases': len(onboarding), 'host_invocations': 0},
        'performance': {'article_max_ms_including_repeat': max(r['duration_ms'] for r in results if r['group'] == 'article'),
                        'note': 'In-process local CLI, two calls plus stdin parity on successful inputs; not subprocess startup or host latency.'},
        'coverage_limits': ['No factuality or genuine voice claim', 'No private history access', 'No native host invocation',
                            'No real user/business outcome assessment', 'Independent final security review remains separate'],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 1 if any(r['outcome'] == 'FAIL' for r in results) else 3 if any(r['outcome'] == 'UNVERIFIED' for r in results) else 0


if __name__ == '__main__':
    raise SystemExit(main())
