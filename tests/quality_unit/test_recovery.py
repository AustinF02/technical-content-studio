"""Synthetic recovery regressions; no owner drafts or profile values."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / 'skills/technical-blog-editor/scripts'
sys.path.insert(0, str(SCRIPTS))
import validate_revision as gate


class RecoveryTests(unittest.TestCase):
    def run_plan(self, original, revised, corrections=None, config=None):
        request = dict(original=original, revised=revised,
                       config=config or {'schema_version': 1}, corrections=corrections or [])
        result = subprocess.run([sys.executable, str(SCRIPTS / 'plan_revision_recovery.py'), '--stdin'],
                                input=json.dumps(request), text=True, capture_output=True)
        return result.returncode, json.loads(result.stdout)

    def test_uat_four_over_is_real_editorial_failure(self):
        report, code = gate.validate('文'*2350, '文'*2589, {'schema_version': 1})
        self.assertEqual((code, report['status']), (1, 'FAIL'))
        code, plan = self.run_plan('文'*2350, '文'*2589)
        self.assertEqual((code, plan['status']), (1, 'FAIL'))
        length = plan['attempts'][0]['length_recovery']
        self.assertEqual((length['minimum'], length['maximum'], length['required_change']), (2115, 2585, 4))
        self.assertEqual((length['direction'], length['safety_target'], length['minor']), ('reduce', 2573, True))

    def test_boundaries_and_large_violation(self):
        for size, status in [(90, 'PASS'), (110, 'PASS'), (89, 'FAIL'), (111, 'FAIL'), (160, 'FAIL')]:
            with self.subTest(size=size):
                _, plan = self.run_plan('文'*100, '文'*size)
                self.assertEqual(plan['status'], status)
                if status == 'FAIL':
                    self.assertEqual(plan['attempts'][0]['length_recovery']['minor'], size in (89, 111))

    def test_actual_micro_edit_and_protected_content(self):
        protected = '\n\n```sh\nprintf safe\n```\n\n[Guide](https://example.invalid/guide?q=a#part)\n'
        voice = '短く書く。試した範囲を残す。'
        original = voice + '文'*200 + protected
        revised = voice + '文'*224 + protected
        final = voice + '文'*217 + protected
        code, plan = self.run_plan(original, revised, [final])
        self.assertEqual((code, plan['status'], plan['corrections_used']), (0, 'PASS', 1))
        self.assertEqual(plan['voice_status'], 'UNVERIFIED')
        self.assertEqual(final[:len(voice)], voice)
        for bad in [final.replace('printf safe', 'printf changed'), final.replace('?q=a', '?q=b')]:
            self.assertEqual(self.run_plan(original, revised, [bad])[1]['status'], 'FAIL')

    def test_two_correction_budget_and_final_candidate(self):
        code, plan = self.run_plan('文'*100, '文'*120, ['文'*115, '文'*109])
        self.assertEqual((code, plan['status'], len(plan['attempts'])), (0, 'PASS', 3))
        self.assertEqual(plan['attempts'][-1]['validation']['checks'][2]['metrics']['revised'], 109)
        self.assertEqual(self.run_plan('文'*100, '文'*120, ['文'*115, '文'*114])[0], 1)
        self.assertEqual(self.run_plan('文'*100, '文'*120, ['文'*115]*3)[1]['status'], 'ERROR')

    def test_technical_error_vs_editorial_fail_and_unverified(self):
        self.assertEqual(self.run_plan('文'*100, '文'*120)[1]['status'], 'FAIL')
        self.assertEqual(self.run_plan('```\nopen', '```\nopen')[1]['status'], 'UNVERIFIED')
        self.assertEqual(self.run_plan('text', 'text', config={'schema_version': 1, 'unknown': True})[1]['status'], 'ERROR')
        for args, data in [(['--stdin'], '{'), (['--original', '/missing/input', '--revised', '/missing/output', '--config', '/missing/config'], None)]:
            result = subprocess.run([sys.executable, str(SCRIPTS / 'plan_revision_recovery.py'), *args], input=data, capture_output=True, text=True)
            self.assertEqual((result.returncode, json.loads(result.stdout)['status']), (2, 'ERROR'))
            self.assertNotIn('/missing', result.stdout + result.stderr)
        spec = importlib.util.spec_from_file_location('recovery', SCRIPTS / 'plan_revision_recovery.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with patch.object(module.gate, 'validate', side_effect=RuntimeError('private runtime detail')):
            result, code = module.plan({'original': 'text', 'revised': 'text', 'config': {'schema_version': 1}, 'corrections': []})
        self.assertEqual((code, result['status']), (2, 'ERROR'))
        self.assertNotIn('private', json.dumps(result))

    def test_warning_and_no_new_article_exemption(self):
        cfg = {'schema_version': 1, 'phrases': {'rules': [{'text': 'word', 'kind': 'excluded', 'severity': 'warning'}]}}
        self.assertEqual(self.run_plan('word', 'word', config=cfg)[1]['status'], 'WARN')
        for mode in ('new_article', 'user_supplied'):
            cfg = {'schema_version': 1, mode: True}
            self.assertEqual(self.run_plan('文'*100, '文'*120, config=cfg)[1]['status'], 'ERROR')
        # Both workflows must supply their actual pre-edit baseline: no routing exemption.
        for _workflow in ('new internal draft', 'supplied article'):
            self.assertEqual(self.run_plan('文'*100, '文'*120)[0], 1)

    def test_concise_voice_file_input_is_preserved_without_first_person(self):
        source = '# 検証メモ\n\n結果だけ残す。未確認の点は分ける。\n'
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / name for name in ('original.md', 'revised.md', 'config.json')]
            contents = [source, source, '{"schema_version":1}']
            for path, content in zip(paths, contents):
                path.write_text(content, encoding='utf-8')
            before = [path.read_bytes() for path in paths]
            result = subprocess.run([sys.executable, str(SCRIPTS / 'plan_revision_recovery.py'),
                                     '--original', str(paths[0]), '--revised', str(paths[1]), '--config', str(paths[2])],
                                    text=True, capture_output=True)
            self.assertEqual((result.returncode, json.loads(result.stdout)['status']), (0, 'PASS'))
            self.assertEqual([path.read_bytes() for path in paths], before)
            self.assertNotIn(source, result.stdout)


if __name__ == '__main__':
    unittest.main()
