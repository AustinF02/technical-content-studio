#!/usr/bin/env python3
"""Read-only validation of a versioned personalization contract."""
import argparse
import sys
sys.dont_write_bytecode = True
from personalization import ConfigurationError, canonical, parse_json, read_json, validate, validate_memory, validate_profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--profile')
    source.add_argument('--input-json', choices=['-'])
    parser.add_argument('--kind', choices=['author-profile', 'editorial-memory', 'article-brief'], default='author-profile')
    parser.add_argument('--format', choices=['json'], default='json')
    parser.error = lambda _: (_ for _ in ()).throw(ConfigurationError('Invalid command arguments.'))
    try:
        args = parser.parse_args()
        value = parse_json(sys.stdin.read(1024 * 1024 + 1)) if args.input_json else read_json(args.profile)
        if args.kind == 'editorial-memory':
            validate_memory(value)
        elif args.kind == 'author-profile':
            validate_profile(value)
        else:
            validate(value, args.kind)
        result, code = {'schema_version': 1, 'status': 'PASS', 'issues': []}, 0
    except OSError:
        result, code = {'schema_version': 1, 'status': 'UNVERIFIED', 'issues': [{
            'rule_id': 'input.unavailable', 'explanation': 'Required input unavailable.',
            'recovery': 'Provide an authorized accessible file or stdin JSON.'}]}, 3
    except (ConfigurationError, TypeError, RecursionError, UnicodeError):
        result, code = {'schema_version': 1, 'status': 'FAIL', 'issues': [{
            'rule_id': 'configuration.invalid', 'explanation': 'Invalid or unsupported v1 configuration.',
            'recovery': 'Preserve the original; correct against the bundled schema or use session defaults.'}]}, 2
    print(canonical(result))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
