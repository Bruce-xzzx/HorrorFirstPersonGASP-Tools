# Examples

These files are synthetic or sanitized design examples. They are not copies of
production evidence and do not contain Unreal assets.

For the offline viewer use its [seven-column template](../tools/stop-review/template.csv)
or [24 synthetic trials](../tools/stop-review/example.csv). The files below use
different schemas. See the [field mapping](../docs/reproducibility.md).

## Files

- `synthetic_stop_trials.json` is a small synthetic trial matrix.
- `evidence_record.schema.json` describes the minimum metadata for a new run.

## Input and expected output

### Synthetic trial matrix

Input: `synthetic_stop_trials.json` contains six synthetic trials covering Walk,
Jog, Sprint, three FPS caps, three camera pitches, and several approach
durations.

Expected use:

- confirm that a reader can parse the fields;
- use the rows as a template for a real run ledger;
- do not treat the rows as executed tests;
- do not infer a pass from the absence of an image.

The repository checker does not execute these trials. It checks repository
structure, local links, path and secret rules, and manifest hashes.

### Evidence schema

Input: `evidence_record.schema.json` requires `run_id`, `trial_id`, `synthetic`,
`capture_path`, `sha256`, and `metadata_status`.

Expected use:

- set `synthetic` to `false` only for a real, reviewed record;
- use a repository-relative path or an explicitly redacted placeholder for
  `capture_path`;
- mark missing metadata as `unknown` or `partial`;
- keep `selected_database`, `selected_sequence`, and `selected_time_s` when they
  are available;
- do not put a private absolute path into a public record.

## Manual asset reference checks

There is no public Unreal asset scanner in this repository. Use the editor's
read-only inspection tools on a project you are allowed to open.

The independent A/B/C execution plan is in
[../docs/CLEAN_PROJECT_REPRO_PLAN.md](../docs/CLEAN_PROJECT_REPRO_PLAN.md). The minimum
Plan A run has independent evidence. Plans B and C remain open.

Before opening the editor:

1. Record the engine build, GASP source, project revision, and starting asset
   hashes.
2. Confirm that the project is a test or reference project, not a production
   project you must not touch.
3. Close any session that could write to the assets you are inspecting.

Then inspect:

- the character Blueprint and its skeletal mesh;
- the source Motion Matching AnimBP and the visible-body AnimBP;
- the skeleton and retarget chain;
- the Chooser and its context type;
- the Dense and Sparse Pose Search databases;
- the Stop clips referenced by the databases;
- the camera hierarchy and the neck-seal attachment.

Use Reference Viewer or the asset registry to follow references. Record missing
or broken references as `unknown` or `not_comparable`; do not auto-repair them
during an inspection.

## Chooser type-binding check

The packaged build can expose a mismatch that the editor hides.

1. Open the AnimBP that calls `EvaluateChooser`.
2. Check the input pin type. It must match the actual AnimBP class, not a
   different sample character class.
3. Confirm the input is connected to Self where the reference expects it.
4. Open the Chooser and confirm the context type matches the same AnimBP.
5. Cook and package the project.
6. In the packaged build, test stationary look, Walk/Jog/Sprint stops, strafing,
   diagonals, and the debug view.

The reference case declared `ABP_SandboxCharacter` while the actual instance was
`ABP_RuntimeExample`. The editor resolved the property dynamically; the cooked
build did not. The fix typed the input as the actual AnimBP and connected Self.

This is a diagnostic pattern, not a universal asset path. Your class names will
differ.

## Regression evidence checklist

For every real batch, record:

- run id, date, map, engine build, and project revision;
- character, skeleton, retarget, body mesh, and camera setup;
- gait, speed, input state, camera pitch, and FPS cap;
- selected database, sequence, time, and mirror flag;
- actual `seconds_since_release`;
- first-person and third-person image paths;
- automated result and human review decision;
- failed captures and failed index attempts.

A numeric pass is not visual acceptance. Keep the failed batches and bind each
review to a run.

## What this directory does not contain

- No GASP assets or derived animations.
- No Pose Search database, Chooser, Blueprint, mesh, skeleton, map, or packaged
  build.
- No production screenshots, logs, traces, or private absolute paths.
- No public UE asset scanner or automatic project editor.

Do not add real screenshots, logs, or asset paths to this directory without a
separate privacy, provenance, and license review.
