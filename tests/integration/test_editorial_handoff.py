"""Synthetic resolver/validator regressions and instruction contracts, not model UAT.

The curated revisions below are fixtures, not generated writer/editor output.
No private profile, samples, history or saved state is accessed.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / 'skills/aws-technical-content-studio'
EDITOR = ROOT / 'skills/technical-blog-editor'


def run_json(script, request, *arguments):
    result = subprocess.run([sys.executable, '-B', str(script), *arguments],
                            input=json.dumps(request), text=True, capture_output=True,
                            cwd=ROOT, check=False)
    return result.returncode, json.loads(result.stdout)


class ResolverHandoffTests(unittest.TestCase):
    def resolve(self, request):
        code, result = run_json(STUDIO / 'scripts/resolve_preferences.py', request,
                                '--input-json', '-')
        self.assertEqual(code, 0)
        return result

    def test_writer_and_editor_same_authorized_inputs_retain_scoped_fields(self):
        request = {
            'profile': {'schema_version': 1,
                        'defaults': {'tone': 'synthetic global', 'experience': 'synthetic context'},
                        'languages': {'ja': {'first_person': 'synthetic pronoun'}},
                        'platforms': {'qiita': {'structure': 'synthetic platform'}},
                        'projects': {'fixture': {'audience': 'synthetic project'}}},
            'language': 'ja', 'platform': 'qiita', 'project': 'fixture',
            'document': {'editing_intensity': 'synthetic document'},
            'current': {'tone': 'synthetic current'},
        }
        writer = self.resolve(request)
        editor = self.resolve(json.loads(json.dumps(request)))
        self.assertEqual(editor['resolved'], writer['resolved'])
        self.assertEqual(editor['sources'], {
            'tone': 'current', 'experience': 'global', 'first_person': 'language',
            'structure': 'platform', 'audience': 'project', 'editing_intensity': 'document'})
        # A sanitized diagnostic projection uses returned names/layers only.
        trace = sorted(editor['sources'].items())
        self.assertNotIn('synthetic', json.dumps(trace))
        lost_handoff = self.resolve({'language': 'ja', 'platform': 'qiita'})
        self.assertNotEqual(editor['resolved'], lost_handoff['resolved'])

    def test_new_current_override_does_not_mutate_or_expand_scope(self):
        profile = {'schema_version': 1, 'languages': {
            'ja': {'first_person': 'synthetic ja'}, 'en': {'tone': 'synthetic en'}}}
        original = json.dumps(profile, sort_keys=True)
        ja = self.resolve({'profile': profile, 'language': 'ja',
                           'current': {'first_person': 'synthetic exception'}})
        self.assertEqual(ja['sources']['first_person'], 'current')
        en = self.resolve({'profile': profile, 'language': 'en'})
        self.assertNotIn('first_person', en['resolved'])
        self.assertEqual(json.dumps(profile, sort_keys=True), original)

    def test_absence_and_unretrieved_samples_are_not_proven_by_pass(self):
        absent = self.resolve({})
        empty = self.resolve({'profile': {'schema_version': 1}})
        sample_ref_only = self.resolve({'profile': {'schema_version': 1, 'samples': [{
            'id': 'fixture', 'source_kind': 'text', 'source_ref': 'not retrieved',
            'approved': True}]}})
        for result in (absent, empty, sample_ref_only):
            self.assertEqual(result['status'], 'PASS')
            self.assertEqual(result['resolved'], {})
            self.assertEqual(result['sources'], {})
            self.assertNotIn('experience', result['resolved'])
        self.assertEqual(absent, sample_ref_only)


class CuratedRevisionTests(unittest.TestCase):
    # These supplied synthetic statements define the fixture's meaning oracle.
    supplied = (
        '動機は、設定の選択理由を読者に伝えることです。',
        '私は比較の条件をそろえる方針を選びました。',
        'どの条件で判断が変わるかは、まだ疑問です。',
        '便利さよりも、説明できる範囲を大事にしたいと感じます。',
    )
    core = '\n\n'.join(supplied) + '\n\n' + (
        '設定の意味と制約を分けて説明します。根拠のない成功や実測値は書きません。' * 7)
    original = core + '\n\n設定の意味と制約を、ここでもう一度説明します。'

    def gate(self, original, revised, config=None):
        return run_json(EDITOR / 'scripts/validate_revision.py', {
            'original': original, 'revised': revised,
            'config': {'schema_version': 1, **(config or {})}}, '--stdin', '--format', 'json')

    def test_curated_shortening_preserves_supplied_voice_within_real_guard(self):
        code, report = self.gate(self.original, self.core)
        self.assertEqual(code, 0)
        length = next(check for check in report['checks'] if check['rule_id'] == 'length')
        self.assertEqual(length['status'], 'PASS')
        for item in self.supplied:
            self.assertIn(item, self.core)
        self.assertLess(len(self.core), len(self.original))

    def test_gate_pass_does_not_certify_semantic_voice(self):
        # Equal visible length, but every supplied perspective has been removed.
        flattened = self.core
        for item in self.supplied:
            flattened = flattened.replace(item, '文' * len(item))
        self.assertEqual(self.gate(self.original, flattened)[0], 0)
        self.assertTrue(all(item not in flattened for item in self.supplied))

    def test_absent_context_fixture_stays_impersonal(self):
        neutral = '設定の意味と制約を説明します。実測結果は未提供です。'
        self.assertEqual(self.gate(neutral, neutral)[0], 0)
        self.assertFalse(any(item in neutral for item in self.supplied))
        # This is a curated negative control, not a detector of invented experience.
        fabricated = neutral + '私は実際に試して成功しました。'
        self.assertNotEqual(neutral, fabricated)


class CurrentArticleContextTests(unittest.TestCase):
    """Curated semantic-map controls; not a model or naturalness assessment."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location(
            'handoff_foundation', STUDIO / 'scripts/personalization.py')
        self.foundation = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.foundation)
        self.brief = {
            'schema_version': 1,
            'central_question': '設定を増やす前に、選択理由を説明できるだろうか。',
            'motivation': '選択理由がわからず、判断の手がかりを整理したい。',
            'main_argument': '便利さだけでなく、説明できる範囲を大切にしたい。',
            'firsthand_observations': [],
            'limitations': ['実行結果は未提供で、どの条件で判断が変わるかは未確認。'],
            'protected_passages': [{'id': 'reflection', 'text': 'まだ判断に迷っている。',
                                    'provenance': 'supplied'}],
        }

    def test_existing_brief_accepts_question_and_reflection_without_measured_experience(self):
        writer = self.foundation.validate(self.brief, 'article-brief')
        editor = self.foundation.validate(json.loads(json.dumps(writer)), 'article-brief')
        self.assertEqual(writer, editor)
        self.assertEqual(editor['firsthand_observations'], [])
        self.assertNotIn('TESTED', json.dumps(editor))

    def test_missing_motivation_stays_absent_in_session_fallback(self):
        brief = self.foundation.validate({'schema_version': 1}, 'article-brief')
        self.assertNotIn('motivation', brief)
        self.assertNotIn('central_question', brief)
        self.assertNotIn('firsthand_observations', brief)
        # The schema permits missing context; the skill must ask/fallback separately.
        text = (STUDIO / 'references/writer-editor-handoff.md').read_text()
        self.assertIn('ask one short question', text)
        self.assertIn('Reuse an already pending clarification', text)
        self.assertIn('explicit session fallback', text)

    def test_curated_map_survives_shortening_and_detects_loss_or_upgraded_certainty(self):
        # Fixed synthetic locations and exact-match oracle only, not semantic AI.
        expected = {
            'intro': self.brief['motivation'],
            'explanation': self.brief['main_argument'],
            'ending': self.brief['limitations'][0] + self.brief['protected_passages'][0]['text'],
        }
        original = {key: text + 'この点をもう一度説明します。' for key, text in expected.items()}
        shortened = dict(expected)
        def missing(candidate):
            return {key for key, text in expected.items() if text not in candidate.get(key, '')}
        self.assertFalse(missing(original))
        self.assertFalse(missing(shortened))
        flattened = dict(shortened, explanation='便利な機能について解説します。')
        self.assertEqual(missing(flattened), {'explanation'})
        certainty = dict(shortened, ending='実際に検証し、判断できました。')
        self.assertEqual(missing(certainty), {'ending'})
        self.assertEqual(self.brief['firsthand_observations'], [])

    def test_context_contract_is_wired_without_new_schema_or_forced_narrative(self):
        text = (STUDIO / 'references/writer-editor-handoff.md').read_text()
        for field in self.brief:
            if field != 'schema_version':
                self.assertIn('`' + field + '`', text)
        self.assertIn('not another serialized schema', text)
        self.assertIn('do not force story headings', text)
        self.assertIn('methodological gap', text)
        for root in (STUDIO, EDITOR):
            self.assertIn('semantic content preservation map', (root / 'SKILL.md').read_text())


class NarrativePreferenceTests(unittest.TestCase):
    """Existing-contract controls; no semantic scoring or pronoun heuristic."""

    def resolve(self, request):
        return run_json(STUDIO / 'scripts/resolve_preferences.py', request,
                        '--input-json', '-')

    def test_freeform_current_narrative_guidance_overrides_scoped_profile(self):
        profile = {'schema_version': 1, 'languages': {'ja': {
            'structure': 'Synthetic outline-first preference',
            'tone': 'Synthetic concise sentences'}}}
        snapshot = json.dumps(profile, sort_keys=True)
        current = {'structure': 'Follow the supplied inquiry; connect each next topic.',
                   'tone': 'Vary rhythm; preserve uncertainty and supported reflection.',
                   'editing_intensity': 'Use sparse emphasis; preserve protected facts.'}
        code, result = self.resolve({'profile': profile, 'language': 'ja', 'current': current})
        self.assertEqual(code, 0)
        self.assertEqual(result['resolved'], current)
        self.assertEqual(set(result['sources'].values()), {'current'})
        self.assertEqual(json.dumps(profile, sort_keys=True), snapshot)
        self.assertNotIn('experience', result['resolved'])

    def test_semantic_dimension_names_are_not_accepted_profile_keys(self):
        for field in ('narrative_structure', 'sentence_rhythm', 'introduction_style',
                      'transitions', 'reflection_style', 'visual_emphasis'):
            with self.subTest(field=field):
                code, result = self.resolve({'current': {field: 'synthetic'}})
                self.assertEqual(code, 2)
                self.assertEqual(result['status'], 'FAIL')
        code, empty = self.resolve({})
        self.assertEqual(code, 0)
        self.assertEqual(empty['resolved'], {})

    def test_body_guidance_keeps_qualifications_and_illustrations_separate(self):
        text = (STUDIO / 'references/writer-editor-handoff.md').read_text()
        for clause in ('Read the actual sequence', 'explicitly\nlabel them illustrative',
                       'retaining precise qualifications next to each affected claim',
                       'never invent a personal opinion or experiment',
                       'Resolution replaces a field', 'not individual\ndimensions',
                       'saved-profile application separately from supplied current context'):
            self.assertIn(clause, text)


class ClarificationInstructionTests(unittest.TestCase):
    """Instruction/example contracts, not runtime UX or human voice proof."""

    def setUp(self):
        self.text = (STUDIO / 'references/writer-editor-handoff.md').read_text()
        self.choices = dict(re.findall(r'^- ([A-C]) — (.+)$', self.text, re.MULTILINE))

    def test_exact_three_distinct_suggestions_plus_custom_and_combined(self):
        self.assertEqual(set(self.choices), {'A', 'B', 'C'})
        self.assertEqual(len(set(self.choices.values())), 3)
        self.assertIn('自由記述や A+C', self.text)
        self.assertIn('Accept custom wording and combined answers faithfully', self.text)

    def test_unconfirmed_or_unselected_suggestion_is_not_fact(self):
        self.assertIn('never facts about the author before selection', self.text)
        self.assertIn('do not add an unselected suggestion to the brief', self.text)
        self.assertIn('retaining\nqualifications', self.text)

    def test_supplied_context_skips_and_binary_does_not_force_three(self):
        self.assertIn('already supplied the relevant motivation/question, skip clarification entirely',
                      self.text)
        self.assertIn('do not force three choices', self.text)
        self.assertIn('near-duplicates', self.text)

    def test_answer_scope_session_only_and_no_saved_writes(self):
        self.assertIn("session's current article; do not write saved memory or profile defaults",
                      self.text)
        self.assertIn('pronoun preference applies in its stated scope', self.text)
        # The existing schema accepts a synthetic custom combined answer as-is.
        spec = importlib.util.spec_from_file_location(
            'clarification_foundation', STUDIO / 'scripts/personalization.py')
        foundation = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(foundation)
        answer = self.choices['A'] + self.choices['C'] + '費用は対象外。'
        brief = foundation.validate({'schema_version': 1, 'motivation': answer}, 'article-brief')
        self.assertEqual(brief['motivation'], answer)
        self.assertNotIn(self.choices['B'], brief['motivation'])
        self.assertNotIn('firsthand_observations', brief)


class InstructionContractTests(unittest.TestCase):
    def test_both_entrypoints_load_same_handoff_and_localized_delivery(self):
        for root in (STUDIO, EDITOR):
            text = (root / 'SKILL.md').read_text()
            for name in ('writer-editor-handoff.md', 'editorial-delivery.md'):
                destinations = re.findall(r'\]\(([^)]+/' + name + r')\)', text)
                self.assertEqual(len(destinations), 1)
                self.assertEqual((root / destinations[0]).resolve(),
                                 (STUDIO / 'references' / name).resolve())

    def test_localized_summary_and_precedence_contract(self):
        text = (STUDIO / 'references/editorial-delivery.md').read_text()
        for label in ('正確性・参考資料', 'コード・文字数', '文体・意図',
                      '公開用メタデータ・未解決事項', '未実行', '未確認'):
            self.assertIn(label, text)
        self.assertIn('cannot remove, ignore or override mandatory higher-priority', text)
        self.assertIn('outside the article', text)
        self.assertIn('diagnostics available separately', text)

    def test_original_voice_policy_and_legacy_assets_remain_exact(self):
        # Includes new article vs supplied/handwritten opening rules, unchanged.
        manifest = json.loads((ROOT / 'tests/integration/legacy-assets.json').read_text())
        for row in manifest['files']:
            if row['path'].endswith(('editorial-preferences.md', 'platforms.md')):
                self.assertEqual(hashlib.sha256((ROOT / row['path']).read_bytes()).hexdigest(),
                                 row['sha256'])

    def test_no_private_values_required_and_semantic_limit_explicit(self):
        text = (STUDIO / 'references/writer-editor-handoff.md').read_text()
        for clause in ('Keep private values out of trace', 'Missing context stays missing',
                       'A Quality Gate\nPASS cannot certify voice',
                       'not generated', 'Do not force first person'):
            if clause == 'not generated':
                self.assertIn('none is evidence that a model followed', text)
            else:
                self.assertIn(clause, text)


if __name__ == '__main__':
    unittest.main()
