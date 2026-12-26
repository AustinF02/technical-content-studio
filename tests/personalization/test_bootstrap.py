"""Synthetic child-process config isolation, not a fresh-model editorial UAT."""
from test_personalization import p, SCRIPTS
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.config = Path(self.temp.name).resolve()
        self.env = dict(os.environ, XDG_CONFIG_HOME=str(self.config))
        self.profile = {'schema_version': 1, 'defaults': {'language': 'ja', 'platform': 'qiita',
            'tone': 'conversational', 'audience': 'engineers', 'editing_intensity': 'light'},
            'languages': {'ja': {'first_person': '私'}},
            'platforms': {'qiita': {'citations': 'both'}}}

    def tearDown(self):
        self.temp.cleanup()

    def invoke(self, request, *flags):
        return subprocess.run(['python3', '-B', str(SCRIPTS / 'resolve_preferences.py'),
            '--input-json', '-', *flags], input=json.dumps(request), env=self.env,
            capture_output=True, text=True)

    def save(self):
        run = self.invoke({'profile': self.profile}, '--operation', 'save-profile',
                          '--save-default', '--authorize-write')
        self.assertEqual(run.returncode, 0, run.stdout)

    def test_independent_process_onboard_save_then_topic_only_load(self):
        first = self.invoke({'topic': 'A synthetic CSV import observation'}, '--operation', 'bootstrap')
        initial = json.loads(first.stdout)
        self.assertEqual(initial['profile_state'], 'absent')
        self.assertFalse((self.config / 'technical-content-studio').exists())
        self.assertEqual(len(initial['onboarding']), 3)
        for question in initial['onboarding']:
            self.assertEqual(len(question['choices']), 3)
            self.assertTrue(question['custom_response'])
        denied = self.invoke({'profile': self.profile}, '--operation', 'save-profile', '--save-default')
        self.assertEqual(denied.returncode, 2)
        self.assertFalse((self.config / 'technical-content-studio').exists())
        self.save()
        second = self.invoke({'topic': 'A synthetic log rotation observation'}, '--operation', 'bootstrap')
        loaded = json.loads(second.stdout)
        self.assertEqual(loaded['profile_state'], 'loaded')
        self.assertEqual(loaded['onboarding'], [])
        self.assertEqual(loaded['resolved']['first_person'], '私')
        self.assertEqual(loaded['sources']['first_person'], 'language')
        self.assertEqual(loaded['resolved']['citations'], 'both')
        self.assertEqual(loaded['host_memory'], 'unavailable')

    def test_declared_scope_and_current_override(self):
        self.save()
        with patch.dict(os.environ, self.env):
            result = p.bootstrap_preferences(topic='logs', current={'tone': 'objective', 'language': 'en'},
                                             host_context={'platform': 'medium'})
        self.assertEqual(result['resolved']['tone'], 'objective')
        self.assertNotIn('first_person', result['resolved'])
        self.assertNotIn('citations', result['resolved'])
        self.assertEqual(result['sources']['tone'], 'current')

    def test_revoked_and_unsafe_fallback_no_values(self):
        self.save()
        path = self.config / 'technical-content-studio/author-profile.json'
        revoked = self.invoke({'topic': 'logs'}, '--operation', 'bootstrap', '--session-only')
        self.assertEqual(json.loads(revoked.stdout)['profile_state'], 'session-only')
        for mode in [0o644, 0o666]:
            path.chmod(mode)
            run = self.invoke({'topic': 'logs'}, '--operation', 'bootstrap')
            result = json.loads(run.stdout)
            self.assertEqual(result['status'], 'UNVERIFIED')
            self.assertNotIn('conversational', run.stdout)
        path.chmod(0o600)
        path.parent.chmod(0o755)
        self.assertEqual(json.loads(self.invoke({'topic': 'logs'}, '--operation', 'bootstrap').stdout)
                         ['profile_state'], 'invalid-or-untrusted')

    def test_malformed_oversized_and_symlink(self):
        self.save()
        path = self.config / 'technical-content-studio/author-profile.json'
        for data in [b'{private-broken', b'x' * (p.MAX_BYTES + 1)]:
            path.write_bytes(data)
            result = self.invoke({'topic': 'logs'}, '--operation', 'bootstrap')
            self.assertEqual(json.loads(result.stdout)['profile_state'], 'invalid-or-untrusted')
            self.assertEqual(path.read_bytes(), data)
        # Only synthetic fixture state is removed here, never owner data.
        path.unlink()
        target = self.config / 'synthetic.json'
        target.write_text(json.dumps(self.profile))
        path.symlink_to(target)
        result = self.invoke({'topic': 'logs'}, '--operation', 'bootstrap')
        self.assertEqual(json.loads(result.stdout)['profile_state'], 'invalid-or-untrusted')

    def test_foreign_owner_unreadable_and_ancestor_symlink(self):
        self.save()
        with patch.dict(os.environ, self.env), patch.object(p.os, 'getuid', return_value=-1):
            self.assertEqual(p.bootstrap_preferences()['profile_state'], 'invalid-or-untrusted')
        with patch.dict(os.environ, self.env), patch.object(p.os, 'open', side_effect=PermissionError):
            self.assertEqual(p.bootstrap_preferences()['profile_state'], 'unavailable')
        alias = self.config / 'alias'
        alias.symlink_to(self.config / 'technical-content-studio', target_is_directory=True)
        with self.assertRaises(p.ConfigurationError):
            p._trusted_profile_path(alias / 'author-profile.json')

    def test_unknown_language_no_guess_and_import_cannot_consent(self):
        with patch.dict(os.environ, self.env):
            self.assertNotIn('language', p.bootstrap_preferences()['resolved'])
        run = self.invoke({'topic': 'logs', 'authorize_write': True}, '--operation', 'bootstrap')
        self.assertEqual(run.returncode, 2)
        self.assertFalse((self.config / 'technical-content-studio').exists())
        run = self.invoke({'topic': 'logs', 'profile': self.profile}, '--operation', 'bootstrap')
        self.assertEqual(run.returncode, 2)


if __name__ == '__main__':
    unittest.main()
