# Reproducing a stop review

Run the [viewer demo](../tools/stop-review/README.md) locally with the included
synthetic data. To use your own UE observations, keep your original capture ledger
private and prepare one CSV row per reviewed stop.

| Ledger field | Stop Review column | Rule |
| --- | --- | --- |
| Run and stop IDs | `batch`, `trial` | Assign anonymous IDs. Each pair must be unique. |
| Active animation | `sequence` | Use a stable alias. A database or AnimBP name is insufficient. |
| Playback at the reference frame | `selected_time_s` | Enter seconds only when the active sequence and playback position are known. A last search hit may differ. |
| Actual seconds since key release | `release_elapsed_s` | Subtract release time from reference time on the same clock. Avoid frame-rate estimates and filenames. |
| Final camera pitch | `pitch_deg` | Use the reference frame, in degrees. |
| Human observation | `result` | Use `clip` for confirmed interior visibility, `clear` for a reviewed unobstructed window, or `unknown` for insufficient coverage. |

For a clip, choose the first confirmed frame. Otherwise use a consistent reference
point. Leave unavailable telemetry blank. Retain blend, mirror, input and camera
conditions separately. The [evidence schema](../examples/evidence_record.schema.json)
can describe multiple captures per trial. The viewer takes only the chosen row.

## Independent sample check

On 2026-12-12 three forward stops without lateral input from the 2026-11-28 PIE route
were imported locally using anonymous IDs. The reference for each was the first
camera sample at a screenshot request in the release phase. Game time matched
the input ledger at each frame. A request does not establish the actual rendered
frame. All three had elapsed time and camera pitch, but no verified sequence,
playback position or complete visual review window. The release axis showed three
unknowns. The playback axis showed no dots and the table retained all three.

The real rows stay private. This exercises partial input handling only.
[Plan A, B and C](CLEAN_PROJECT_REPRO_PLAN.md) describe the UE work still needed
for broader claims. See [independent coverage](REPRODUCIBILITY_MATRIX.md).
