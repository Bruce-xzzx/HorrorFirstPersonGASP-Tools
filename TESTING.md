# Testing

Use a clean checkout and run commands from the repository root. The browser tool
itself needs only its [HTML file](tools/stop-review/GASP-Stop-Review.html).

## Offline viewer

With Node.js 18+ the parser and simulated interface tests use only built-in modules.

```sh
node --test tools/stop-review/tests.cjs tools/stop-review/smoke.cjs
```

For the optional real-browser suite, make Playwright available to Node and install
Chrome separately. Run dependencies outside the release tree. Tests launch a fresh
headless browser, open the local file offline and use temporary downloads.

```sh
node --test tools/stop-review/browser.cjs
```

The 2026-12-12 Windows check used Node 24.12.0, Playwright 1.62.1 and Chrome
158.0.8127.108. It covered 19 Node tests and three browser scenarios, including
English and Chinese, keyboard selection, both time axes, missing values,
grouped dots, pagination, downloads, malformed imports and six viewport widths
from 320 to 1280 CSS pixels. These widths simulate layout, not device coverage.

The rc.2 browser checks add measured pixel positions for a 215 px grouped plot and
a 620 px ungrouped plot, both clocks, timed and untimed unknowns, and an
offset record in a 2,500-trial cluster. They also check comparison deltas,
keyboard selection and the Guided Demo with an imported CSV still loaded.

### Manual check without developer tools

1. Follow the [Quick Start](README.md#quick-start). For A / T04 the highlighted time should change
   from 0.910 to 0.350 seconds. Switch languages and check that T04 stays selected.
2. Click a numbered dot twice. Check that the trial ID changes. Try the next
   page and select a trial from the table.
3. Choose Demo_Stop_Left and filter the table to Unknown. B / T12 should have
   dashes for both clocks. Chart totals should still cover all eight trials.
4. Download and reopen the example CSV. Copy a row twice into the same batch.
   Opening that CSV should report the duplicate line and preserve the old view.
5. Open a filled [template](tools/stop-review/template.csv) and return to the demo.
   A template with only a header should prompt for a trial.

## Recorder integration

Use the [synthetic run](examples/stop-recorder-synthetic/README.md) to check
JSON conversion and CSV import without UE. Check both clocks, missing
playback, the manual unknown label and comparisons across sequence filters.
Choose one reference frame per trial in each CSV. See [field semantics](docs/recorder_time_semantics.md).

## Repository checks

Python 3.9+ and the standard library suffice. On Windows, substitute `py -3.11`
for `python` if needed.

```sh
python -m unittest discover -s tests -v
python tools/check_release.py --strict
```

After reviewing all changed and untracked files, update the inventory with
`python tools/check_release.py --write-manifest --strict`. Review that diff too.
The checker inspects the working tree, local Markdown links, common data leaks,
asset extensions and hashes. It cannot establish licensing, scan Git history,
evaluate poses or execute the UE trial matrix.

## Independent UE checks

The [reproduction plan](docs/CLEAN_PROJECT_REPRO_PLAN.md) separates the minimal
Plan A run from the full protocol. The [matrix](docs/REPRODUCIBILITY_MATRIX.md)
states coverage. The [evidence index](docs/evidence.md) keeps failed captures
and private reference numbers separate from the independent UE 5.4.4 sample.

For a new run, record engine build, map, revision, body, camera, input and
actual game times. Preserve the selected database, sequence, playback, mirror
flag, synchronized first- and third-person views, and failed attempts privately.
Use the first confirmed interior frame for a clip. Keep incomplete trials
unknown. Verify rendering as well as process exit in a packaged build.
