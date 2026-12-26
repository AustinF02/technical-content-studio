import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / 'skills/aws-technical-content-studio/scripts'
spec = importlib.util.spec_from_file_location('personalization', SCRIPTS / 'personalization.py')
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class FoundationTests(unittest.TestCase):
    def approved_presentations(self, *values):
        memory = p.new_memory()
        for index, value in enumerate(values):
            memory = p.record_feedback(memory, category='stable_preference', key='presentation',
                value=value, event_id='presentation-' + str(index), allow_candidates=True)
            memory = p.update_memory(memory, memory['entries'][-1]['id'], 'approve', authorized=True)
        return memory

    def test_disjoint_approved_memory_leaves_merge(self):
        memory = self.approved_presentations({'palette': 'blue'}, {'density': 'minimal'})
        result = p.resolve_preferences(memory=memory)
        self.assertEqual(result['resolved']['presentation'], {'palette': 'blue', 'density': 'minimal'})
        self.assertEqual(result['status'], 'PASS')
        command = ['python3', '-B', str(SCRIPTS / 'resolve_preferences.py'), '--input-json', '-']
        run = subprocess.run(command, input=json.dumps({'memory': memory}), text=True, capture_output=True)
        self.assertEqual(run.returncode, 0)
        memory['entries'].reverse()
        self.assertEqual(p.resolve_preferences(memory=memory), result)

    def test_disjoint_profile_memory_objects_do_not_warn(self):
        memory = self.approved_presentations({'palette': 'blue'})
        result = p.resolve_preferences({'schema_version': 1, 'defaults': {
            'presentation': {'density': 'minimal'}}}, memory=memory,
            document={'presentation': {'design': 'business'}},
            current={'presentation': {'reuse': 'current'}})
        self.assertEqual(result['warnings'], [])
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['sources'], {'presentation.palette': 'global',
            'presentation.density': 'global', 'presentation.design': 'document',
            'presentation.reuse': 'current'})

    def test_identical_approved_overlap_and_actual_conflict(self):
        memory = self.approved_presentations({'palette': 'blue'}, {'palette': 'blue', 'density': 'minimal'})
        self.assertEqual(p.resolve_preferences(memory=memory)['resolved']['presentation'],
                         {'palette': 'blue', 'density': 'minimal'})
        conflict = self.approved_presentations({'palette': 'blue'}, {'palette': 'red', 'density': 'minimal'})
        for entries in [conflict['entries'], list(reversed(conflict['entries']))]:
            conflict['entries'] = entries
            with self.assertRaises(p.ConfigurationError):
                p.resolve_preferences(memory=conflict)

    def test_nested_conflict_warning_identifies_only_differing_leaf(self):
        memory = self.approved_presentations({'palette': 'blue', 'density': 'minimal'})
        result = p.resolve_preferences({'schema_version': 1, 'defaults': {
            'presentation': {'palette': 'green', 'density': 'minimal', 'design': 'business'}}}, memory=memory)
        self.assertEqual(len(result['warnings']), 1)
        self.assertIn('presentation.palette', result['warnings'][0])
        self.assertNotIn('density', result['warnings'][0])
        self.assertNotIn('blue', result['warnings'][0])
        self.assertEqual(result['resolved']['presentation']['palette'], 'green')

    def test_nested_memory_precedence_removal_and_invalid_type(self):
        memory = self.approved_presentations({'palette': 'blue'}, {'density': 'minimal'})
        result = p.resolve_preferences({'schema_version': 1, 'defaults': {
            'required_expressions': ['example']}, 'languages': {'ja': {'presentation': {'palette': 'green'}}}},
            memory=memory, language='ja', document={'presentation': {'density': 'detailed'}},
            current={'required_expressions': [], 'presentation': {'density': 'balanced'}})
        self.assertEqual(result['resolved']['required_expressions'], [])
        self.assertEqual(result['resolved']['presentation'], {'palette': 'green', 'density': 'balanced'})
        self.assertEqual(result['sources']['presentation.palette'], 'language')
        self.assertEqual(result['sources']['presentation.density'], 'current')
        removed = p.update_memory(memory, memory['entries'][0]['id'], 'remove', authorized=True)
        self.assertEqual(p.resolve_preferences(memory=removed)['resolved']['presentation'], {'density': 'minimal'})
        memory['entries'][0]['value'] = {'palette': []}
        with self.assertRaises(p.ConfigurationError):
            p.resolve_preferences(memory=memory)

    def profile(self):
        return {'schema_version': 1, 'defaults': {'tone': 'global'},
                'languages': {'ja': {'tone': 'language'}},
                'platforms': {'qiita': {'tone': 'platform'}},
                'projects': {'demo': {'tone': 'project'}}}

    def test_precedence(self):
        layers = [('current', {'tone': 'current'}, {'tone': 'document'}, 'demo', 'qiita', 'ja'),
                  ('document', {}, {'tone': 'document'}, 'demo', 'qiita', 'ja'),
                  ('project', {}, {}, 'demo', 'qiita', 'ja'),
                  ('platform', {}, {}, None, 'qiita', 'ja'),
                  ('language', {}, {}, None, None, 'ja'),
                  ('global', {}, {}, None, None, None)]
        for source, current, document, project, platform, language in layers:
            with self.subTest(source=source):
                result = p.resolve_preferences(self.profile(), current=current, document=document,
                                               project=project, platform=platform, language=language)
                self.assertEqual(result['resolved']['tone'], source)
                self.assertEqual(result['sources']['tone'], source)

    def test_absent_and_unknown_version(self):
        self.assertEqual(p.resolve_preferences()['resolved'], {})
        for version in [0, 2, True, '1']:
            with self.subTest(version=version), self.assertRaises(p.ConfigurationError):
                p.validate_profile({'schema_version': version})

    def test_unknown_and_unsafe_settings(self):
        for value in [{'disable_security': True}, {'tone': 3}, {'presentation': {'command': 'unused'}},
                      {'required_expressions': [3]}, {'memory': {'candidate_threshold': 0}}]:
            with self.subTest(value=value), self.assertRaises(p.ConfigurationError):
                p.validate_profile({'schema_version': 1, 'defaults': value})

    def test_nested_override_and_list_clear(self):
        profile = {'schema_version': 1, 'defaults': {'presentation': {'design': 'balanced', 'density': 'minimal'},
                   'required_expressions': ['example']}}
        result = p.resolve_preferences(profile, current={'presentation': {'density': 'detailed'},
                                                        'required_expressions': []})
        self.assertEqual(result['resolved']['presentation'], {'design': 'balanced', 'density': 'detailed'})
        self.assertEqual(result['resolved']['required_expressions'], [])

    def test_samples_metadata_only(self):
        p.validate_profile({'schema_version': 1, 'samples': [{'id': 'sample-1', 'source_kind': 'text',
                           'source_ref': 'provided-in-session', 'approved': True}]})
        with self.assertRaises(p.ConfigurationError):
            p.validate_profile({'schema_version': 1, 'samples': [{'content': 'never ingest'}]})

    def record(self, memory, event='event-1', **kwargs):
        return p.record_feedback(memory, category='stable_preference', key='tone', value='concise',
                                 event_id=event, allow_candidates=True, **kwargs)

    def test_memory_threshold_dedup_no_implicit_approval(self):
        m = self.record(p.new_memory())
        self.assertEqual(m['entries'][0]['state'], 'observed')
        self.assertEqual(self.record(m), m)
        m = self.record(m, 'event-2')
        self.assertEqual(m['entries'][0]['state'], 'candidate')
        m = self.record(m, 'event-3')
        self.assertTrue(m['entries'][0]['suggestion_due'])
        self.assertEqual(p.resolve_preferences(memory=m)['resolved'], {})

    def test_memory_approval_rejection_removal(self):
        m = self.record(p.new_memory())
        identity = m['entries'][0]['id']
        with self.assertRaises(p.ConfigurationError):
            p.update_memory(m, identity, 'approve')
        approved = p.update_memory(m, identity, 'approve', authorized=True)
        self.assertEqual(p.resolve_preferences(memory=approved)['resolved']['tone'], 'concise')
        for action in ['reject', 'remove']:
            rejected = p.update_memory(approved, identity, action, authorized=True)
            self.assertEqual(self.record(rejected, 'new-event'), rejected)
            self.assertEqual(p.resolve_preferences(memory=rejected)['resolved'], {})

    def test_feedback_categories_not_learned(self):
        for category in p.CATEGORIES:
            m = p.record_feedback(p.new_memory(), category=category, key='tone', value='example',
                                  event_id='event', allow_candidates=False)
            self.assertEqual(m['entries'], [])
        for category in p.CATEGORIES - p.PREFERENCE_CATEGORIES:
            m = p.record_feedback(p.new_memory(), category=category, key='tone', value='example',
                                  event_id='event', allow_candidates=True)
            self.assertEqual(m['entries'], [])

    def test_profile_wins_same_layer_conflict(self):
        m = self.record(p.new_memory())
        m = p.update_memory(m, m['entries'][0]['id'], 'approve', authorized=True)
        result = p.resolve_preferences(self.profile(), memory=m)
        self.assertEqual(result['resolved']['tone'], 'global')
        self.assertTrue(result['warnings'])

    def test_safe_writes_and_invalid_bytes_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / 'profile.json'
            profile = {'schema_version': 1}
            with self.assertRaises(p.ConfigurationError):
                p.save_private_json(path, profile)
            p.save_private_json(path, profile, authorized=True)
            before = path.read_bytes()
            with self.assertRaises(p.ConfigurationError):
                p.save_private_json(path, self.profile(), authorized=True)
            with self.assertRaises(p.ConfigurationError):
                p.save_private_json(path, {'schema_version': 99}, authorized=True, replace=True)
            self.assertEqual(path.read_bytes(), before)
            if os.name != 'nt':
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            link = Path(directory).resolve() / 'link.json'
            link.symlink_to(path)
            with self.assertRaises(p.ConfigurationError):
                p.save_private_json(link, profile, authorized=True, replace=True)

    def test_private_path_not_repository(self):
        with self.assertRaises(p.ConfigurationError):
            p.save_private_json(ROOT / 'private-profile.json', {'schema_version': 1}, authorized=True)

    def test_stdio_cli_deterministic_redacted_errors(self):
        command = ['python3', str(SCRIPTS / 'resolve_preferences.py'), '--input-json', '-']
        payload = json.dumps({'current': {'tone': 'concise'}})
        runs = [subprocess.run(command, input=payload, text=True, capture_output=True) for _ in range(2)]
        self.assertEqual(runs[0].returncode, 0)
        self.assertEqual(runs[0].stdout, runs[1].stdout)
        bad = subprocess.run(command, input='{"current":{"unknown":"PRIVATE-SENTINEL"}}',
                             text=True, capture_output=True)
        self.assertEqual(bad.returncode, 2)
        self.assertNotIn('PRIVATE-SENTINEL', bad.stdout + bad.stderr)
        duplicate = subprocess.run(command, input='{"current":{},"current":{}}', text=True, capture_output=True)
        self.assertEqual(duplicate.returncode, 2)

    def test_approved_memory_at_all_scopes(self):
        for category, scope, selector in [
            ('stable_preference', {}, {}),
            ('language_preference', {'language': 'ja'}, {'language': 'ja'}),
            ('platform_preference', {'platform': 'qiita'}, {'platform': 'qiita'}),
            ('project_preference', {'project': 'demo'}, {'project': 'demo'})]:
            with self.subTest(category=category):
                m = p.record_feedback(p.new_memory(), category=category, scope=scope,
                    key='tone', value='approved', event_id='one', allow_candidates=True)
                m = p.update_memory(m, m['entries'][0]['id'], 'approve', authorized=True)
                self.assertEqual(p.resolve_preferences(memory=m, **selector)['resolved']['tone'], 'approved')
                if scope:
                    self.assertEqual(p.resolve_preferences(memory=m)['resolved'], {})

    def test_memory_schema_matches_key_type_and_scope(self):
        m = self.record(p.new_memory())
        for key, value in [('value', 42), ('scope', {'project': 'wrong'}), ('category', 'sensitive_information')]:
            changed = json.loads(json.dumps(m))
            changed['entries'][0][key] = value
            with self.subTest(key=key), self.assertRaises(p.ConfigurationError):
                p.validate(changed, 'editorial-memory')

    def test_explicit_edit_requires_new_approval(self):
        m = self.record(p.new_memory())
        identity = m['entries'][0]['id']
        m = p.update_memory(m, identity, 'approve', authorized=True)
        m = p.update_memory(m, identity, 'edit', authorized=True, value='precise')
        self.assertEqual(p.resolve_preferences(memory=m)['resolved'], {})
        self.assertEqual(self.record(m, 'again'), m)
        m = p.update_memory(m, m['entries'][1]['id'], 'approve', authorized=True)
        self.assertEqual(p.resolve_preferences(memory=m)['resolved']['tone'], 'precise')

    def test_paths_and_no_autocreate(self):
        self.assertEqual(str(p.default_profile_path({'XDG_CONFIG_HOME': '/synthetic'}, 'posix')),
                         '/synthetic/technical-content-studio/author-profile.json')
        self.assertIn('technical-content-studio', str(p.default_profile_path({'APPDATA': 'synthetic'}, 'nt')))
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory).resolve() / 'absent/profile.json'
            with self.assertRaises(p.ConfigurationError):
                p.save_private_json(target, {'schema_version': 1}, authorized=True)
            self.assertFalse(target.parent.exists())

    def test_replacement_digest_and_permission_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory).resolve() / 'profile.json'
            p.save_private_json(target, {'schema_version': 1}, authorized=True)
            before = target.read_bytes()
            with self.assertRaises(p.ConfigurationError):
                p.save_private_json(target, self.profile(), authorized=True, replace=True, expected_digest='stale')
            digest = p.hashlib.sha256(before).hexdigest()
            with patch.object(p.tempfile, 'mkstemp', side_effect=PermissionError), self.assertRaises(PermissionError):
                p.save_private_json(target, self.profile(), authorized=True, replace=True, expected_digest=digest)
            self.assertEqual(before, target.read_bytes())
            p.save_private_json(target, self.profile(), authorized=True, replace=True, expected_digest=digest)
            self.assertEqual(p.read_json(target), self.profile())

    def test_invalid_profile_cli_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'invalid.json'
            target.write_bytes(b'{"schema_version":0}')
            before = target.read_bytes()
            run = subprocess.run(['python3', str(SCRIPTS / 'validate_profile.py'), '--profile', str(target)],
                                 capture_output=True)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(target.read_bytes(), before)
            target.write_bytes(b'\xff')
            run = subprocess.run(['python3', str(SCRIPTS / 'validate_profile.py'), '--profile', str(target)],
                                 capture_output=True)
            self.assertEqual(run.returncode, 2)

    def test_cli_unavailable_and_session_state(self):
        result = subprocess.run(['python3', str(SCRIPTS / 'validate_profile.py'), '--profile',
                                 '/nonexistent-synthetic/profile.json'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 3)
        payload = json.dumps({'profile': {'schema_version': 1}})
        run = subprocess.run(['python3', str(SCRIPTS / 'resolve_preferences.py'), '--operation', 'save-profile',
                              '--input-json', '-'], input=payload, capture_output=True, text=True)
        self.assertEqual(json.loads(run.stdout)['storage'], 'session-only')
        self.assertEqual(run.returncode, 0)

    def test_invalid_current_and_thresholds(self):
        for invalid in [[], False, 'text', 0]:
            with self.subTest(invalid=invalid), self.assertRaises(p.ConfigurationError):
                p.resolve_preferences(current=invalid)
        with self.assertRaises(p.ConfigurationError):
            p.new_memory(4, 3)
        with self.assertRaises(p.ConfigurationError):
            p.validate_profile({'schema_version': 1, 'defaults': {'memory': {'candidate_threshold': 4}}})


if __name__ == '__main__':
    unittest.main()
