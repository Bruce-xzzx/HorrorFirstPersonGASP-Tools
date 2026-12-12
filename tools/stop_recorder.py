#!/usr/bin/env python3
"""Convert one local gsr/1 run to Stop Review CSV. Python 3.10+."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import tempfile
from pathlib import Path

HEADER = ('batch', 'trial', 'sequence', 'selected_time_s', 'release_elapsed_s',
          'pitch_deg', 'result')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(x, low=0, high=86400):
    require(type(x) in (int, float) and low <= x <= high and math.isfinite(x),
            f'Expected a finite number in [{low}, {high}]')
    return x


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reject_constant(value):
    raise ValueError(f'Invalid JSON number: {value}')


def unique_object(pairs):
    result = {}
    for field, value in pairs:
        require(field not in result, f'Duplicate JSON field {field!r}')
        result[field] = value
    return result


def read_window(path):
    require(path.stat().st_size <= 32 * 1024 * 1024, 'Window exceeds 32 MiB')
    data = path.read_bytes()
    w = json.loads(data, parse_constant=reject_constant, object_pairs_hook=unique_object)
    require(isinstance(w, dict) and w.get('schema') == 'gsr/1', 'Expected gsr/1')
    require(isinstance(w['run'], str) and re.fullmatch('[0-9a-fA-F]{32}', w['run']),
            'Invalid run ID')
    require(type(w['trial']) is int and 0 < w['trial'] <= 2147483647, 'Invalid trial ID')
    anchor = w['release_frame']
    require(type(anchor) is int and anchor >= 0, 'Invalid release frame')
    frames = w['frames']
    require(isinstance(frames, list) and 0 < len(frames) <= 4096, 'Invalid window length')
    previous = -1
    last_game = last_clock = -1
    release = None
    for f in frames:
        require(isinstance(f, dict) and type(f['frame']) is int and f['frame'] > previous,
                'Frame IDs must increase')
        previous = f['frame']
        last_game = number(f['game_s'], last_game, 1e12)
        last_clock = number(f['monotonic_s'], last_clock, 1e12)
        require(number(f['delta_s']) > 0, 'Expected positive tick delta')
        event = f['release_trial']
        require(event is None or (type(event) is int and event > 0), 'Invalid event ID')
        require((event == w['trial']) == (previous == anchor), 'Release anchor mismatch')
        if previous == anchor:
            release = f
    require(release is not None, 'Release frame absent')
    for f in frames:
        elapsed = number(f['since_release_s'], -5)
        require(abs(f['game_s'] - release['game_s'] - elapsed) < 1e-6,
                'Inconsistent release clock')
    require(w['end_reason'] in ('complete', 'stopped', 'pawn_changed', 'sample_limit'),
            'Invalid window end')
    post = number(w['post_s'], 0, 10)
    if w['end_reason'] == 'complete':
        require(frames[-1]['since_release_s'] >= post, 'Incomplete post window')
    return w, digest(data)


def playback(f):
    players = f['players']
    require(isinstance(players, list), 'Invalid player list')
    if not players:
        return None, None
    player = players[0]
    asset, time = player['asset'], player['time_s']
    require(asset is None or (isinstance(asset, str) and asset.strip()), 'Invalid asset')
    if time is not None:
        number(time)
        require(asset, 'Playback clock without an asset')
    return asset, time


def parse_picks(specs):
    picks = {}
    for spec in specs:
        m = re.fullmatch(r'(T[0-9]{4,10})=([0-9]+)(?::(unknown|clip|clear))?', spec)
        require(m, 'Expected --pick T0001=123 or --pick T0001=123:clip')
        trial, frame, result = m.groups()
        require(trial not in picks, f'Duplicate pick for {trial}')
        picks[trial] = int(frame), result or 'unknown'
    return picks


def write_outputs(output, side, mapping, rows):
    require(not any(path.exists() or path.is_symlink() for path in (output, side)),
            'Choose a new output filename')
    with tempfile.TemporaryDirectory(prefix='.stop-review-', dir=output.parent) as temporary:
        draft_csv = Path(temporary) / 'review.csv'
        draft_side = Path(temporary) / 'sources.json'
        draft_side.write_text(mapping, encoding='utf-8')
        with draft_csv.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.writer(handle, lineterminator='\n')
            writer.writerow(HEADER)
            writer.writerows(rows)

        # Exclusive opens protect existing files even after the preflight.
        # Each output is independent. Roll back files created by this attempt
        # if a handled write fails, without touching a replaced path.
        created = []
        try:
            for draft, target in ((draft_side, side), (draft_csv, output)):
                with draft.open('rb') as source, target.open('xb') as destination:
                    created.append((target, os.fstat(destination.fileno())))
                    shutil.copyfileobj(source, destination)
        except BaseException as error:
            cleanup_errors = []
            for target, identity in reversed(created):
                try:
                    if os.path.samestat(target.lstat(), identity):
                        target.unlink()
                except FileNotFoundError:
                    pass
                except OSError as cleanup_error:
                    cleanup_errors.append(str(cleanup_error))
            if cleanup_errors:
                raise OSError(f'{error}; output cleanup failed: {"; ".join(cleanup_errors)}') from error
            raise


def convert(folder, output, specs=()):
    require(output.suffix.lower() == '.csv', 'Use a .csv output path')
    picks = parse_picks(specs)
    rows, sources = [], []
    seen = set()
    run = None
    # Snapshots have no release. Only the recorder's trial files enter the study.
    paths = sorted(p for p in folder.glob('T*.json')
                   if not p.name.lower().endswith('.sources.json'))
    require(0 < len(paths) <= 2500, 'Select one run directory with 1 to 2500 trials')
    for path in paths:
        try:
            w, sha = read_window(path)
            trial = f"T{w['trial']:04d}"
            require(trial not in seen, f'Duplicate trial {trial}')
            require(path.stem == trial, f'Filename must match {trial}.json')
            seen.add(trial)
            require(run is None or w['run'] == run, 'Mixed run IDs')
            run = w['run']
            frame_id, result = picks.pop(trial, (w['release_frame'], 'unknown'))
            f = next((x for x in w['frames'] if x['frame'] == frame_id), None)
            require(f is not None and frame_id >= w['release_frame'],
                    'Choose a recorded frame at or after release')
            require(result != 'clear' or w['end_reason'] == 'complete',
                    'Cannot mark an interrupted window clear')
            asset, clock = playback(f)
            alias = 'seq_' + digest(asset.encode('utf-8'))[:16] if asset else ''
            pitch = f['pitch_deg']
            if pitch is not None:
                number(pitch, -90, 90)
            elapsed = number(f['since_release_s'])
            rows.append(('R' + run, trial, alias, clock, elapsed, pitch, result))
            sources.append(dict(trial=trial, file=path.name, sha256=sha,
                                engine=w['engine'], release_frame=w['release_frame'],
                                frame=frame_id, monotonic_s=f['monotonic_s'],
                                end_reason=w['end_reason'], motion_status=f['motion_status'],
                                sequence=alias, players=f['players'], search=f['search'],
                                result=result))
        except (ValueError, KeyError, TypeError) as e:
            raise ValueError(f'{path.name}: {e}') from e
    require(not picks, f'Unknown picks: {sorted(picks)}')
    side = output.with_suffix('.sources.json')
    mapping = json.dumps(dict(run=run, clock='players[0].time_s', sources=sources),
                         ensure_ascii=False, indent=2, allow_nan=False)
    write_outputs(output, side, mapping, rows)
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path, help='directory containing T0001.json etc.')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('-o', '--output', type=Path, help='new CSV path')
    group.add_argument('--frames', help='list candidate frames for one trial, e.g. T0001')
    parser.add_argument('--pick', action='append', default=[], metavar='TRIAL=FRAME[:LABEL]',
                        help='repeat for manual choices, default is release with unknown')
    args = parser.parse_args()
    try:
        if args.frames is not None:
            require(not args.pick and re.fullmatch(r'T[0-9]{4,10}', args.frames),
                    'Use --frames T0001 by itself')
            path = args.run / (args.frames + '.json')
            try:
                w, _ = read_window(path)
            except ValueError as error:
                raise ValueError(f'{path.name}: {error}') from error
            require(args.frames == f"T{w['trial']:04d}", 'Trial ID mismatch')
            print('Frame  AfterRelease_s  Playback_s  Pitch_deg  Players  FrontAsset')
            for f in w['frames']:
                if f['frame'] >= w['release_frame']:
                    asset, time = playback(f)
                    print(f['frame'], round(f['since_release_s'], 6), time, f['pitch_deg'],
                          len(f['players']), asset)
        else:
            count = convert(args.run, args.output, args.pick)
            print(f'{count} trials. Keep the raw files and .sources.json private.')
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as e:
        parser.error(str(e))


if __name__ == '__main__':
    main()
