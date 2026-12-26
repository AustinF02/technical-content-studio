#!/usr/bin/env python3
"""Resolve preferences or perform explicitly authorized private state operations."""
import argparse
import sys
sys.dont_write_bytecode = True
from personalization import (ConfigurationError, canonical, parse_json, read_json,
    resolve_preferences, validate_profile, new_memory, record_feedback, update_memory,
    save_private_json, bootstrap_preferences, save_default_profile)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-json', choices=['-'])
    for name in ('profile', 'memory', 'current', 'document', 'language', 'platform', 'project'):
        parser.add_argument('--' + name)
    parser.add_argument('--format', choices=['json'], default='json')
    parser.add_argument('--operation', choices=['bootstrap', 'resolve', 'save-profile', 'record', 'approve',
                                               'reject', 'edit', 'remove'], default='resolve')
    parser.add_argument('--output')
    parser.add_argument('--authorize-write', action='store_true')
    parser.add_argument('--authorize-change', action='store_true')
    parser.add_argument('--replace', action='store_true')
    parser.add_argument('--expected-digest')
    parser.add_argument('--session-only', action='store_true')
    parser.add_argument('--save-default', action='store_true')
    # argparse errors also use the deterministic redacted JSON envelope.
    parser.error = lambda _: (_ for _ in ()).throw(ConfigurationError('Invalid command arguments.'))
    try:
        args = parser.parse_args()
        if args.input_json:
            if any(getattr(args, name) for name in ('profile', 'memory', 'current', 'document',
                                                    'language', 'platform', 'project')):
                raise ConfigurationError('Stdin and file/context arguments are mutually exclusive.')
            request = parse_json(sys.stdin.read(1024 * 1024 + 1))
        else:
            request = {name: read_json(getattr(args, name)) for name in
                       ('profile', 'memory', 'current', 'document') if getattr(args, name)}
            request.update({name: getattr(args, name) for name in ('language', 'platform', 'project')
                            if getattr(args, name) is not None})
        if not isinstance(request, dict):
            raise ConfigurationError('Request must be an object.')
        allowed = ({'topic', 'current', 'document', 'host_context'} if args.operation == 'bootstrap' else
                   {'profile', 'memory', 'current', 'document', 'language', 'platform', 'project', 'skill_defaults'}
                   if args.operation == 'resolve' else {'profile'} if args.operation == 'save-profile'
                   else {'memory', 'feedback'} if args.operation == 'record' else {'memory', 'id', 'value'})
        if request.keys() - allowed:
            raise ConfigurationError('Unknown request property.')
        for key in ('profile', 'memory', 'current', 'document', 'skill_defaults'):
            if key in request and not isinstance(request[key], dict):
                raise ConfigurationError('Configuration object required.')
        if args.session_only and args.operation != 'bootstrap' or args.save_default and args.operation != 'save-profile':
            raise ConfigurationError('Invalid bootstrap flags.')
        if args.operation == 'bootstrap':
            if args.output or args.authorize_write or args.replace or args.expected_digest or args.authorize_change or args.save_default:
                raise ConfigurationError('Bootstrap is read-only.')
            result = bootstrap_preferences(**request, profile_access=not args.session_only)
        elif args.operation == 'resolve':
            if args.output or args.authorize_write or args.replace or args.expected_digest or args.authorize_change:
                raise ConfigurationError('Resolve is read-only.')
            for key in ('language', 'platform', 'project'):
                if key in request and (not isinstance(request[key], str) or not 1 <= len(request[key]) <= 128):
                    raise ConfigurationError('Invalid scope selector.')
            result = resolve_preferences(**request)
        else:
            if args.operation == 'save-profile':
                value = validate_profile(request.get('profile'))
                kind = 'author-profile'
            else:
                value = request.get('memory', new_memory())
                if args.operation == 'record':
                    feedback = request.get('feedback')
                    if not isinstance(feedback, dict):
                        raise ConfigurationError('Feedback object required.')
                    if feedback.keys() - {'category', 'key', 'value', 'event_id', 'scope', 'allow_candidates'}:
                        raise ConfigurationError('Unknown feedback property.')
                    # Candidate collection is consented by a CLI flag, not imported data.
                    if 'allow_candidates' in feedback:
                        raise ConfigurationError('Candidate consent must come from command authorization.')
                    value = record_feedback(value, **feedback, allow_candidates=args.authorize_change)
                else:
                    value = update_memory(value, request.get('id'), args.operation,
                                          authorized=args.authorize_change, value=request.get('value'))
                kind = 'editorial-memory'
            if args.save_default:
                if args.output:
                    raise ConfigurationError('Default and explicit output are mutually exclusive.')
                save_default_profile(value, authorized=args.authorize_write,
                                     replace=args.replace, expected_digest=args.expected_digest)
            elif args.output:
                save_private_json(args.output, value, authorized=args.authorize_write,
                                  replace=args.replace, expected_digest=args.expected_digest, kind=kind)
            elif args.authorize_write or args.replace or args.expected_digest:
                raise ConfigurationError('Explicit output path required.')
            result = {'schema_version': 1, 'status': 'PASS', 'state': value,
                      'storage': 'saved' if args.output or args.save_default else 'session-only'}
        print(canonical(result))
        return 0
    except (OSError, PermissionError):
        print(canonical({'schema_version': 1, 'status': 'UNVERIFIED', 'storage': 'session-only',
                         'issues': [{'rule_id': 'storage.unavailable', 'explanation': 'Required storage unavailable.',
                                     'recovery': 'Use session preferences or an authorized accessible path.'}]}))
        return 3
    except (ConfigurationError, TypeError, RecursionError, UnicodeError):
        print(canonical({'schema_version': 1, 'status': 'FAIL', 'issues': [{
            'rule_id': 'configuration.invalid', 'explanation': 'Invalid or unauthorized configuration operation.',
            'recovery': 'Review the v1 contract and explicit authorization; original data is unchanged.'}]}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
