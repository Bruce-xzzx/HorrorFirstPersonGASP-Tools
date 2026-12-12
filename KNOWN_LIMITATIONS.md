# Known limitations

## Recorder 0.1

- Prior installation and PIE acceptance used Windows and stock GASP 5.4
  in UE 5.4.4. A local C++ build is required. The documented telemetry scope
  is one main-graph Motion Matching node with ungrouped sequence playback.
  Multiple nodes, complex AnimBPs and long-duration stability need validation.
- In an earlier unattended run, CSV Profiler triggered editor exit with PIE
  active, and editor shutdown crashed. The investigation found no evidence of
  a Recorder defect. The complete cause remains unknown. Normal PIE exit and
  recording-stop regression passed. Profiler-driven exit and runtime DLL hot
  unload remain outside validated coverage. The normal regression does not
  establish coverage of other abnormal exits. See [installation acceptance](docs/recorder_install_acceptance.md).
- The CSV holds one selected frame per trial and uses the front player's
  actual playback clock. Search state can be missing independently.
  Neither telemetry nor the front player's clock establishes visual clipping.

The converter stages both files and cleans up its own outputs on handled write
failures. The CSV and source mapping are published individually. Sudden process
termination can leave one or both outputs, or a temporary directory. Inspect
any remnants before deciding whether to retry with the same name. Input JSON
stays untouched. The per-window size limit does not bound the aggregate memory
used by a conversion.

## Stop Review

- The viewer reads a seven-column UTF-8 CSV with one manual observation per
  stop. It cannot inspect assets, footage, traces or a running project.
- Missing playback and release times are independent. A blank time cannot
  establish a pose selection, and `unknown` never counts as `clear`.
- The graph groups nearby points according to available width. Use the table
  to inspect individual times. Filtering the table leaves chart counts intact.
- Current limits are 2 MiB, 2,500 trials and 128 UTF-16 code units per field.
  Reloading clears imported data. Only Chrome on Windows has been tested here.

## UE 5.4.4 independent sample

- One mannequin and map. The local mesh excludes head and neck surfaces. Its
  shadow lacks a head. Forearms and outer shoulders may enter the lower frame.
  A separate retargeted body, full shadow, multiplayer and other rigs need tests.
- Walk and Run were observed. The Shift combination still reported Run.
  Eight stops at zero speed do not establish visual safety across Stop selections.
- The initial fixed-step packaged capture missed the floor and body. Real-time
  capture of the same archive succeeded. Several settings changed, so the
  individual cause remains unknown.
- Packaged all-direction movement, system mouse and focus behavior, cold starts
  on other machines, and human comfort remain open. See the [matrix](docs/REPRODUCIBILITY_MATRIX.md).

## Private reference only

The [recorded batches](docs/evidence.md) cover a specific body and camera.
Independent Forward Stop safety acceptance remains incomplete. The private
36-trial Stop review cannot establish continuous safety. Forward horror locomotion
has different speeds from legacy directions and asymmetric Start coverage.
Strict stance drift reached about 3.084 cm. The uncapped median of 93.6 FPS
does not demonstrate stable 120 FPS. Technical checks of pitch and roll cannot
establish comfort or motion-sickness safety.

Separate analyzer thresholds remain uncalibrated in the recorded evidence.
The [manual guides](docs/TUTORIALS.md) require your own licensed assets.
See [asset boundaries](ASSET_LICENSES.md) for pending rights review.
