#!/usr/bin/env python3
'''Unit tests for the dependency-free release checker.'''

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import check_release as checker


class CheckerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.make_repo()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def make_repo(self) -> None:
        for rel in checker.REQUIRED_FILES:
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            if rel in checker.RECORDER_REVIEWED_BYTES:
                path.write_bytes((ROOT / rel).read_bytes())
                continue
            if rel == 'LICENSE':
                content = (ROOT / 'LICENSE').read_text(encoding='utf-8')
            elif rel == 'ASSET_LICENSES.md':
                content = (ROOT / rel).read_text(encoding='utf-8')
            elif rel == 'THIRD_PARTY_NOTICES.md':
                content = '# Notices\n\nGASP is not included.\n'
            else:
                content = '# placeholder\n'
            path.write_text(content, encoding='utf-8')
        checker.write_manifest(self.root)

    def codes(self, issues: list[checker.Issue]) -> set[str]:
        return {issue.code for issue in issues}

    def test_clean_repo_passes(self) -> None:
        issues = checker.run_checks(self.root)
        self.assertEqual([], [issue for issue in issues if issue.severity == 'error'])

    def test_mit_text_and_separate_asset_scope(self) -> None:
        self.assertEqual([], checker.check_license_scope(self.root))
        (self.root / 'LICENSE').write_text('MIT License', encoding='utf-8')
        (self.root / 'ASSET_LICENSES.md').write_text('No scope', encoding='utf-8')
        self.assertEqual({'LICENSE_SCOPE', 'ASSET_LICENSE_SCOPE'},
                         self.codes(checker.check_license_scope(self.root)))

    def test_forbidden_extension(self) -> None:
        (self.root / 'bad.uasset').write_bytes(b'x')
        issues = checker.scan_forbidden_files(self.root)
        self.assertIn('FORBIDDEN_EXTENSION', self.codes(issues))

    def test_forbidden_directory(self) -> None:
        (self.root / 'Content').mkdir()
        (self.root / 'Content' / 'note.txt').write_text('x', encoding='utf-8')
        issues = checker.scan_forbidden_files(self.root)
        self.assertIn('FORBIDDEN_DIRECTORY', self.codes(issues))

    def test_absolute_path(self) -> None:
        (self.root / 'README.md').write_text('D:' + '\\private', encoding='utf-8')
        issues = checker.scan_text_risks(self.root)
        self.assertIn('ABSOLUTE_PATH', self.codes(issues))

    def test_secret_pattern(self) -> None:
        (self.root / 'README.md').write_text('api' + '_key = abcdef123456', encoding='utf-8')
        issues = checker.scan_text_risks(self.root)
        self.assertIn('POSSIBLE_SECRET', self.codes(issues))

    def test_broken_link(self) -> None:
        (self.root / 'README.md').write_text('[missing](missing.md)', encoding='utf-8')
        issues = checker.check_links(self.root)
        self.assertIn('BROKEN_LINK', self.codes(issues))

    def test_manifest_hash_mismatch(self) -> None:
        (self.root / 'README.md').write_text('changed after manifest\n', encoding='utf-8')
        issues = checker.verify_manifest(self.root)
        self.assertIn('MANIFEST_HASH_MISMATCH', self.codes(issues))

    def test_unlisted_file(self) -> None:
        (self.root / 'extra.md').write_text('extra\n', encoding='utf-8')
        issues = checker.verify_manifest(self.root)
        self.assertIn('UNLISTED_FILE', self.codes(issues))

    def test_large_file(self) -> None:
        (self.root / 'big.bin').write_bytes(b'x' * 20)
        issues = checker.scan_large_files(self.root, max_bytes=10)
        self.assertIn('LARGE_FILE', self.codes(issues))

    def test_media_warning(self) -> None:
        (self.root / 'shot.png').write_bytes(b'not really a png')
        issues = checker.scan_media(self.root)
        self.assertIn('MEDIA_REVIEW_REQUIRED', self.codes(issues))
        self.assertTrue(all(issue.severity == 'warning' for issue in issues))

    def test_reviewed_readme_gif_requires_exact_bytes(self) -> None:
        rel, _ = checker.REVIEWED_README_GIF
        image = self.root / rel
        image.parent.mkdir(parents=True, exist_ok=True)
        image.write_bytes((ROOT / rel).read_bytes())
        self.assertEqual([], checker.scan_media(self.root))
        image.write_bytes(image.read_bytes() + b'changed')
        self.assertIn('MEDIA_REVIEW_REQUIRED', self.codes(checker.scan_media(self.root)))

    def test_recorder_allowlist_blocks_descriptor_edits_and_other_plugin_files(self) -> None:
        self.assertEqual([], checker.scan_forbidden_files(self.root))
        descriptor = self.root / checker.RECORDER_DESCRIPTOR
        descriptor.write_bytes(descriptor.read_bytes() + b' ')
        self.assertIn('UNREVIEWED_RECORDER_BYTES', self.codes(checker.scan_forbidden_files(self.root)))
        unknown = self.root / 'Plugins/Other.uplugin'
        unknown.write_text('{}', encoding='utf-8')
        self.assertIn('FORBIDDEN_EXTENSION', self.codes(checker.scan_forbidden_files(self.root)))
        unknown.with_suffix('.lib').write_bytes(b'object')
        self.assertIn('UNREVIEWED_PLUGIN_PATH', self.codes(checker.scan_forbidden_files(self.root)))

    def test_recorder_data_exceptions_and_renamed_exports(self) -> None:
        fixture = self.root / sorted(checker.RECORDER_FIXTURES)[0]
        fixture.write_bytes(fixture.read_bytes() + b' ')
        (self.root / 'renamed.json').write_text(json.dumps({'schema': 'gsr/1'}), encoding='utf-8')
        (self.root / 'output.sources.json').write_text('{}', encoding='utf-8')
        (self.root / 'renamed.csv').write_text(
            ','.join(checker.RECORDER_CSV_HEADER) + '\nR' + 'a' * 32 + ',T0001,S,0,0,0,unknown\n',
            encoding='utf-8',
        )
        issues = checker.scan_forbidden_files(self.root)
        self.assertIn('UNREVIEWED_RECORDER_BYTES', self.codes(issues))
        self.assertEqual(
            {'renamed.json','output.sources.json','renamed.csv'},
            {issue.path for issue in issues if issue.code == 'RECORDER_EXPORT'},
        )

    def test_recorder_sources_still_undergo_privacy_and_asset_checks(self) -> None:
        descriptor = self.root / checker.RECORDER_DESCRIPTOR
        descriptor.write_text('D:' + '/private', encoding='utf-8')
        source = next(self.root.glob('Plugins/**/*.cpp'))
        source.write_bytes(b'\0text')
        issues = checker.scan_text_risks(self.root)
        self.assertIn('ABSOLUTE_PATH', self.codes(issues))
        self.assertIn('BINARY_TEXT', self.codes(issues))
        asset = descriptor.parent / 'Content' / 'Example.uasset'
        asset.parent.mkdir()
        asset.write_bytes(b'x')
        codes = self.codes(checker.scan_forbidden_files(self.root))
        self.assertTrue({'FORBIDDEN_EXTENSION','FORBIDDEN_DIRECTORY'} <= codes)

    def test_manifest_round_trip(self) -> None:
        checker.write_manifest(self.root)
        issues = checker.verify_manifest(self.root)
        self.assertEqual([], issues)


    def test_viewer_and_issue_templates_are_required(self) -> None:
        for rel in ['README.zh-CN.md', 'tools/stop-review/GASP-Stop-Review.html',
                    '.github/ISSUE_TEMPLATE/bug_report.md']:
            (self.root / rel).unlink()
        self.assertEqual(len(checker.check_required_files(self.root)), 3)

    def test_viewer_text_checks(self) -> None:
        viewer = self.root / 'tools/stop-review'
        (viewer / 'GASP-Stop-Review.html').write_text('test' + '@example.invalid', encoding='utf-8')
        (viewer / 'smoke.cjs').write_text('github_' + 'pat_' + 'x' * 21, encoding='utf-8')
        (viewer / 'browser.cjs').write_text('C:' + '/private', encoding='utf-8')
        self.assertEqual(self.codes(checker.scan_text_risks(self.root)),
                         {'EMAIL_REVIEW_REQUIRED', 'POSSIBLE_SECRET', 'ABSOLUTE_PATH'})

    def test_log_and_project_data(self) -> None:
        folder = self.root / 'sAvEd'
        folder.mkdir()
        for name in ['test.LOG', 'private.jsonl', 'archive.utoc']:
            (folder / name).write_bytes(b'x')
        issues = checker.scan_forbidden_files(self.root)
        self.assertEqual(sum(i.code == 'FORBIDDEN_EXTENSION' for i in issues), 3)
        self.assertIn('FORBIDDEN_DIRECTORY', self.codes(issues))

    def test_manifest_boundaries(self) -> None:
        data = checker.build_manifest(self.root)
        data['release'] = 'old'
        data['included_files'][0]['path'] = '../outside'
        del data['included_files'][1]['bytes']
        path = self.root / checker.MANIFEST_NAME
        path.write_text(json.dumps(data), encoding='utf-8')
        codes = self.codes(checker.verify_manifest(self.root))
        self.assertTrue({'MANIFEST_METADATA', 'MANIFEST_SIZE_MISMATCH', 'MANIFEST_PATH'} <= codes)
        path.write_bytes(b'[]')
        self.assertIn('INVALID_MANIFEST', self.codes(checker.verify_manifest(self.root)))


if __name__ == '__main__':
    unittest.main()
