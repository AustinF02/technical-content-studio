#!/usr/bin/env python3
"""Read-only recovery guidance and bounded validation of caller-edited candidates."""
import json
import math
from pathlib import Path
import sys

import validate_revision as gate


def error_result():
    return {'schema_version': 1, 'status': 'ERROR', 'voice_status': 'UNVERIFIED',
            'attempts': [], 'corrections_used': 0,
            'explanation': 'Input or technical execution failed; no editorial verdict is available.'}, 2


def length_recovery(validation, config):
    check = next((c for c in validation['checks'] if c['rule_id'] == 'length'), None)
    if not check or check['status'] != 'FAIL' or 'metrics' not in check:
        return None
    a, b = check['metrics']['original'], check['metrics']['revised']
    cfg = config.get('length', {})
    # Exactly the validator's existing inclusive comparison, including its epsilon.
    minimum = math.ceil(a * cfg.get('min_ratio', 1-cfg.get('tolerance', .1)) - 1e-9)
    maximum = math.floor(a * cfg.get('max_ratio', 1+cfg.get('tolerance', .1)) + 1e-9)
    if minimum > maximum:
        return {'minimum': minimum, 'maximum': maximum, 'action': 'request_instruction',
                'explanation': 'No integer count fits these authorized bounds.'}
    reduce = b > maximum
    required = b-maximum if reduce else minimum-b
    # A half-percent baseline margin, bounded to the actual authorized interval.
    margin = min(max(1, math.ceil(a*.005)), (maximum-minimum)//2)
    target = maximum-margin if reduce else minimum+margin
    minor = required <= max(1, math.ceil(a*.01))
    return {'minimum': minimum, 'maximum': maximum, 'direction': 'reduce' if reduce else 'expand',
            'required_change': required, 'safety_target': target,
            'change_to_target': abs(b-target), 'minor': minor,
            'action': 'review_sentence_micro_edits' if minor else 'request_instruction',
            'explanation': 'Review only redundant sentence wording; preserve code, URLs, facts, references and voice. Never pad, regenerate or automatically rewrite.' if minor else
                           'A larger conflict requires editorial review or explicit instruction; do not regenerate or force a rewrite.'}


def plan(request):
    """Validate initial revision and at most two supplied edits against one baseline."""
    try:
        if not isinstance(request, dict) or set(request) != {'original', 'revised', 'config', 'corrections'}:
            raise gate.InputError()
        corrections = request['corrections']
        if not isinstance(corrections, list) or len(corrections) > 2:
            raise gate.InputError()
        if not all(isinstance(value, str) for value in [request['original'], request['revised'], *corrections]):
            raise gate.InputError()
        attempts = []
        for candidate in [request['revised'], *corrections]:
            validation, code = gate.validate(request['original'], candidate, request['config'])
            attempts.append({'validation': validation, 'validator_exit': code,
                             'length_recovery': length_recovery(validation, request['config'])})
        return {'schema_version': 1, 'status': validation['status'], 'voice_status': 'UNVERIFIED',
                'attempts': attempts, 'corrections_used': len(corrections)}, code
    except Exception:
        # No input, paths, profile values, or exception strings enter diagnostics.
        return error_result()


def main(argv=None):
    try:
        parser = gate.Parser(description=__doc__)
        parser.add_argument('--stdin', action='store_true')
        parser.add_argument('--original')
        parser.add_argument('--revised')
        parser.add_argument('--config')
        parser.add_argument('--correction', action='append', default=[])
        args = parser.parse_args(argv)
        if args.stdin:
            if any((args.original, args.revised, args.config, args.correction)):
                raise gate.InputError()
            request = gate.loads(gate.bounded_read(sys.stdin.buffer, 4*gate.MAX_BYTES))
        else:
            if not all((args.original, args.revised, args.config)) or len(args.correction) > 2:
                raise gate.InputError()
            def read(path):
                with Path(path).open('rb') as stream:
                    return gate.bounded_read(stream)
            request = {'original': read(args.original), 'revised': read(args.revised),
                       'config': gate.loads(read(args.config)),
                       'corrections': [read(path) for path in args.correction]}
        result, code = plan(request)
    except Exception:
        result, code = error_result()
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(',', ':')))
    return code


if __name__ == '__main__':
    sys.exit(main())
