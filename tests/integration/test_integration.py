"""Integration wiring and complete legacy paragraph/asset preservation."""
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def normalized(value):
    value = re.sub(r'\((?:\.\./|references/)+([^)]*)\)',
                   lambda m: '(' + m[1].split('/')[-1] + ')', value)
    return ' '.join(value.split())


class IntegrationTests(unittest.TestCase):
    def test_every_original_rule_has_a_destination(self):
        inventory = json.loads((HERE / 'original-rules.json').read_text())
        paragraphs = set()
        for skill in ['aws-technical-content-studio', 'technical-blog-editor']:
            for path in (ROOT / 'skills' / skill).rglob('*.md'):
                if 'node_modules' in path.parts:
                    continue
                for paragraph in path.read_text().split('\n\n'):
                    paragraphs.add(hashlib.sha256(normalized(paragraph).encode()).hexdigest())
        for rule in inventory['rules']:
            with self.subTest(file=rule['original_file'], heading=rule['original_heading']):
                self.assertTrue(rule['rule_sha256'] in paragraphs, 'Original rule missing: ' + rule['rule_sha256'])

    def test_copied_owned_artifacts_remain_exact(self):
        for row in json.loads((HERE / 'source-provenance.json').read_text())['artifacts']:
            with self.subTest(path=row['path']):
                self.assertEqual(hashlib.sha256((ROOT / row['path']).read_bytes()).hexdigest(), row.get('integrated_sha256', row['sha256']))

    def test_untouched_legacy_assets_and_references(self):
        for row in json.loads((HERE / 'legacy-assets.json').read_text())['files']:
            self.assertEqual(hashlib.sha256((ROOT / row['path']).read_bytes()).hexdigest(), row['sha256'], row['path'])

    def test_local_markdown_links_resolve(self):
        paths = list((ROOT / 'skills').rglob('*.md')) + [ROOT / 'README.md', HERE / 'README.md']
        for path in paths:
            if 'node_modules' in path.parts:
                continue
            text = re.sub(r'(?ms)^```.*?^```[^\n]*', '', path.read_text())
            text = re.sub(r'`[^`\n]*`', '', text)
            for destination in re.findall(r'\]\(([^)]+)\)', text):
                if re.match(r'[a-zA-Z][\w+.-]*:', destination) or destination.startswith('#'):
                    continue
                # Existing policy's literal [Title](URL) is format documentation.
                if destination == 'URL' and path.name == 'references-policy.md':
                    continue
                local = destination.split('#')[0]
                with self.subTest(source=str(path.relative_to(ROOT)), destination=destination):
                    self.assertTrue((path.parent / local).exists())

    def test_manifest_versions_and_interfaces_agree(self):
        public = json.loads((ROOT / 'plugin.json').read_text())
        codex = json.loads((ROOT / '.codex-plugin/plugin.json').read_text())
        self.assertEqual(public['version'], codex['version'])
        self.assertEqual(public['description'], codex['description'])
        self.assertEqual(public['extensions']['com.openai']['interface'], codex['interface'])
        self.assertEqual(codex['skills'], './skills')


if __name__ == '__main__':
    unittest.main()
