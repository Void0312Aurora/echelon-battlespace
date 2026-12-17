"""Source-only Markdown path behavior; no local research evidence is loaded."""
from pathlib import Path
import tempfile
import unittest

from tools.maintenance.check_links import check_links


class DocumentLinkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ('README.md', 'CONTRIBUTING.md', 'AGENTS.md', 'artifacts/README.md'):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('# Entry\n', encoding='utf-8')

    def test_source_only_clone_reports_optional_evidence_and_external_paths(self):
        (self.root / 'README.md').write_text(
            '[Source](CONTRIBUTING.md)\n'
            '[Evidence](docs/../artifacts/run/image.png)\n'
            '[Windows](<C:/Users/example/source.zip>)\n'
            '[UNC](<\\\\host\\share\\source.zip>)\n'
            '[Unix](</external/source.zip>)\n'
            '```md\n[Not a link](missing-fenced.md)\n```\n'
            '`[Not a link](missing-inline.md)`\n', encoding='utf-8')
        result = check_links(self.root)
        self.assertEqual(result['status'], 'passed')
        self.assertEqual(len(result['local_evidence_links']), 1)
        self.assertFalse(result['local_evidence_links'][0]['present'])
        self.assertEqual(len(result['external_local_links']), 3)

    def test_missing_source_target_fails_even_when_path_mentions_artifacts(self):
        (self.root / 'README.md').write_text('[Missing](artifacts/../missing.md)', encoding='utf-8')
        result = check_links(self.root)
        self.assertEqual(result['status'], 'failed')
        self.assertEqual(result['local_evidence_links'], [])

    def test_artifact_readme_is_a_source_requirement(self):
        (self.root / 'artifacts/README.md').unlink()
        result = check_links(self.root)
        self.assertEqual(result['status'], 'failed')
        self.assertEqual(result['missing_source_targets'][0]['document'], 'artifacts/README.md')

    def test_source_targets_and_missing_artifact_targets_are_distinct(self):
        docs = self.root / 'docs'
        docs.mkdir()
        (docs / 'guide.md').write_text('[Local](../artifacts/run/record.json)\n[Broken](broken.md)', encoding='utf-8')
        result = check_links(self.root)
        self.assertEqual(result['status'], 'failed')
        self.assertEqual(len(result['local_evidence_links']), 1)
        self.assertEqual(result['missing_source_targets'][0]['destination'], 'broken.md')


if __name__ == '__main__':
    unittest.main()
