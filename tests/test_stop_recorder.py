"""Synthetic gsr/1 windows only."""
import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import stop_recorder as recorder


def window(trial=1):
    frames = []
    for index in range(4):
        frames.append(dict(frame=99 + index, game_s=index / 4, monotonic_s=3 + index / 4,
                           delta_s=.25, release_trial=trial if index == 1 else None,
                           since_release_s=(index - 1) / 4, pitch_deg=-30,
                           motion_status='observed',
                           search=dict(asset='Search', time_s=1.5),
                           players=[dict(asset='/Local/Private.Clip', time_s=index / 8),
                                    dict(asset='Other', time_s=3)]))
    return dict(schema='gsr/1', run='a' * 32, trial=trial, release_frame=100,
                engine='synthetic', end_reason='complete', post_s=.5, frames=frames)


class ExportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / 'review.csv'
        self.path = self.root / 'T0001.json'
        self.w = window()

    def export(self, *picks):
        self.path.write_text(json.dumps(self.w), encoding='utf8')
        recorder.convert(self.root, self.out, picks)
        with self.out.open(encoding='utf8', newline='') as h:
            return list(csv.DictReader(h))

    def reject(self, *picks):
        with self.assertRaises(ValueError):
            self.export(*picks)
        self.assertFalse(self.out.exists())

    def test_release_playback_and_provenance(self):
        (self.root / 'snapshot0001.json').write_text('{}')
        row, = self.export()
        self.assertEqual(tuple(row), recorder.HEADER)
        self.assertEqual(row['trial'], 'T0001')
        self.assertEqual(row['result'], 'unknown')
        self.assertEqual(row['selected_time_s'], '0.125')
        self.assertEqual(float(row['release_elapsed_s']), 0)
        self.assertNotIn('Private', self.out.read_text())
        src, = json.loads(self.out.with_suffix('.sources.json').read_text())['sources']
        self.assertEqual(src['frame'], 100)
        self.assertEqual(src['sequence'], row['sequence'])
        self.assertEqual(src['sha256'], hashlib.sha256(self.path.read_bytes()).hexdigest())

    def test_duplicate_json_members_leave_input_and_outputs_untouched(self):
        self.w['frames'][1]['players'][0]['time_s'] = .55
        valid = json.dumps(self.w)
        examples = (
            ('"trial": 1,', '"trial": 1, "trial": 1,', 'trial'),
            ('"asset": "Search",', '"asset": "Search", "asset": "Search",', 'asset'),
            ('"time_s": 0.55', '"time_s": 0.55, "time_s": 0.99', 'time_s'),
        )
        side = self.out.with_suffix('.sources.json')
        for fragment, duplicate, field in examples:
            with self.subTest(field=field):
                invalid = valid.replace(fragment, duplicate, 1).encode('utf-8')
                self.assertNotEqual(invalid, valid.encode('utf-8'))
                self.path.write_bytes(invalid)
                with self.assertRaisesRegex(ValueError, f"T0001[.]json: Duplicate JSON field '{field}'"):
                    recorder.convert(self.root, self.out)
                self.assertEqual(self.path.read_bytes(), invalid)
                self.assertFalse(self.out.exists())
                self.assertFalse(side.exists())
        row, = self.export()
        self.assertEqual(tuple(row), recorder.HEADER)
        self.assertEqual(row['selected_time_s'], '0.55')

    def test_failed_csv_copy_cleans_outputs_and_allows_same_name_retry(self):
        self.path.write_text(json.dumps(self.w), encoding='utf-8')
        original_copy = recorder.shutil.copyfileobj

        def fail_csv(source, destination):
            if Path(destination.name) == self.out:
                destination.write(b'partial csv')
                raise OSError('injected CSV I/O failure')
            original_copy(source, destination)

        with patch.object(recorder.shutil, 'copyfileobj', side_effect=fail_csv):
            with self.assertRaisesRegex(OSError, 'injected CSV I/O failure'):
                recorder.convert(self.root, self.out)
        self.assertEqual(set(self.root.iterdir()), {self.path})
        recorder.convert(self.root, self.out)
        self.assertTrue(self.out.with_suffix('.sources.json').is_file())
        self.assertIn('unknown', self.out.read_text(encoding='utf-8'))

    def test_existing_outputs_survive_preflight_and_creation_race(self):
        self.path.write_text(json.dumps(self.w), encoding='utf-8')
        side = self.out.with_suffix('.sources.json')
        side.write_bytes(b'existing sidecar')
        with self.assertRaisesRegex(ValueError, 'Choose a new output filename'):
            recorder.convert(self.root, self.out)
        self.assertEqual(side.read_bytes(), b'existing sidecar')
        self.assertFalse(self.out.exists())
        side.unlink()
        original_copy = recorder.shutil.copyfileobj

        def create_other_csv(source, destination):
            original_copy(source, destination)
            if Path(destination.name) == side:
                self.out.write_bytes(b'other writer')

        with patch.object(recorder.shutil, 'copyfileobj', side_effect=create_other_csv):
            with self.assertRaises(FileExistsError):
                recorder.convert(self.root, self.out)
        self.assertEqual(self.out.read_bytes(), b'other writer')
        self.assertFalse(side.exists())
        self.assertEqual(set(self.root.iterdir()), {self.path, self.out})

    def test_human_label_and_frame(self):
        row, = self.export('T0001=101:clip')
        self.assertEqual(row['result'], 'clip')
        self.assertEqual(float(row['selected_time_s']), .25)
        self.assertEqual(float(row['release_elapsed_s']), .25)

    def test_missing_measurements_never_use_search(self):
        self.w['frames'][1].update(players=[], pitch_deg=None)
        row, = self.export()
        for name in ('sequence', 'selected_time_s', 'pitch_deg'):
            self.assertEqual(row[name], '')

    def test_unavailable_clock(self):
        self.w['frames'][1]['players'][0]['time_s'] = None
        row, = self.export()
        self.assertTrue(row['sequence'])
        self.assertEqual(row['selected_time_s'], '')

    def test_overlapping_release_is_distinct(self):
        self.w['frames'][2]['release_trial'] = 2
        other = window(2)
        other['frames'][0]['release_trial'] = 1
        for f in other['frames']:
            f['frame'] += 1
        other['release_frame'] += 1
        (self.root / 'T0002.json').write_text(json.dumps(other))
        a, b = self.export('T0002=102')
        self.assertEqual(a['sequence'], b['sequence'])
        self.assertEqual(b['result'], 'unknown')

    def test_invalid_picks(self):
        for args in [('T0001=99',), ('T0001=999',), ('T0002=100',),
                     ('T0001=100:pass',), ('T0001=100', 'T0001=101')]:
            self.reject(*args)

    def test_incomplete_cannot_be_marked_clear(self):
        self.w['end_reason'] = 'stopped'
        self.reject('T0001=100:clear')
        self.assertEqual(self.export()[0]['result'], 'unknown')

    def test_duplicate_or_mixed_run(self):
        path = self.root / 'T0002.json'
        path.write_text(json.dumps(self.w))
        self.reject()
        path.write_text(json.dumps(dict(window(2), run='b' * 32)))
        self.reject()

    def test_bad_clocks_and_ids(self):
        for key, value in [('frame', 99), ('pitch_deg', 95), ('delta_s', 0),
                           ('monotonic_s', 1), ('game_s', .5), ('since_release_s', .1),
                           ('release_trial', None), ('players', [{'asset': None, 'time_s': 2}])]:
            self.w = window()
            self.w['frames'][1][key] = value
            self.reject()
        self.w = window()
        self.w['frames'][1]['players'][0]['time_s'] = float('nan')
        self.reject()

    def test_repeat_conversion_inside_run_directory(self):
        self.out = self.root / 'Trial review.csv'
        self.export()
        self.out = self.root / 'Trial review updated.csv'
        self.assertEqual(self.export('T0001=102:clear')[0]['result'], 'clear')

    def test_filename_matches_trial(self):
        self.w = window(2)
        self.reject()

    def test_no_overwrite(self):
        self.export()
        with self.assertRaises(ValueError):
            self.export('T0001=102:clear')
        self.assertIn('unknown', self.out.read_text())


if __name__ == '__main__':
    unittest.main()
