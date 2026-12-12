# Motion Matching Stop Safety

This tutorial describes the reference diagnosis and safe-range policy for
probabilistic Forward Stop clipping. It is not a universal Pose Search recipe.

The sections marked **Reference implementation** describe recorded results.
The sections marked **Generic diagnostic guidance** are engineering advice for
building your own evidence, not claims that the same ranges apply to another
skeleton, body, camera, or GASP revision.

## 1. Failure model

The camera can be stable while the selected Stop pose moves the pelvis and
spine so that the visible upper body enters the lens. The failure depends on:

- the selected animation, database, and selected time;
- the previous and next pose in the blend;
- release phase and movement speed;
- camera pitch, especially a strong look-down angle;
- frame rate and capture timing;
- the local body's spine correction and hidden-bone setup.

The reference investigation found the strongest repeatable source in
`M_Neutral_Run_Stop_F_Rfoot`, around 0.95 to 1.33 seconds. A smaller mixed case
involved `M_Neutral_Run_Stop_F_Lfoot` around 0.89 seconds after a transition from
Rfoot. The Lfoot case was treated conservatively because the blend could not be
fully separated from the source clip.

The visible problem was the neck seal and upper-body interior entering the
camera, not the camera being attached to the head.

## 2. Why a Stop Pose can expose the neck, back, or body interior

**Generic diagnostic guidance:** a full-body Stop animation is authored to look
correct from outside the character. It can include pelvis translation, spine
flexion, shoulder rotation, and a recovery step that are valid in third person
but unsafe for a camera close to the chest and neck.

The first-person view adds three risks:

1. **Pose distance:** the chest, neck seal, and shoulders are close to the near
   view, so a small pose change can cross the camera.
2. **Blend history:** the selected Stop sample is blended with the previous Run
   pose. A safe sample can still produce an unsafe transition.
3. **Local body adaptation:** a hidden neck chain, a spine correction, or a
   retarget can change which surface is visible even when the source pose is
   unchanged.

This is why a single settled screenshot is not enough. The failure is often
probabilistic and may appear only at one release phase or frame rate.

## 3. Record the actual selection

Build a probe that uses the same production Chooser route. Do not create a
separate debug route that selects different poses.

Record at least:

| Field | Why it is needed |
| --- | --- |
| `run_id`, `trial_id` | Bind the image to the exact trial |
| `selected_database` | Distinguish Dense, Sparse, or fallback route |
| `selected_sequence` | Identify the animation clip |
| `selected_time_s` | Locate the sample inside the clip |
| `seconds_since_release` | Compare the actual release phase, not the filename label |
| `gait`, `speed` | Separate Walk, Jog, and Sprint behavior |
| `camera_pitch_deg` | Detect look-down-dependent failures |
| `mirror` | Detect left/right or mirrored selection differences |
| `fps_cap` | Detect timing-sensitive failures |
| FP and TP image paths | Review the same trial from both views |
| `test_result` | Preserve the automated result |
| `review_priority` | Mark failure, state change, forced, or representative frames |

The synthetic schema in
[../examples/evidence_record.schema.json](../examples/evidence_record.schema.json)
shows the minimum shape. It is a documentation example, not a production
capture plugin.

If a field is missing, mark it `unknown`. Do not infer the selected time from a
filename, and do not assume that a screenshot label is exact.

### Review the timeline

After reviewing footage, [map a reference frame to CSV](reproducibility.md)
and open [GASP Stop Review](../tools/stop-review/README.md). Check each batch
on both clocks. Playback at a reviewed frame can differ from the last search
hit. Check the selection and blend history in UE before testing a database
change. Preserve unknown outcomes when comparing coverage.

## 4. Build repeatable trials

Use a fixed map, character, camera, FOV, and body setup. Change one variable at a
time.

1. Reproduce the failure with the production Chooser route.
2. Repeat the same trial several times. A probabilistic failure may not appear
   on the first attempt.
3. Vary approach duration and release phase.
4. Cover Walk, Jog, and Sprint.
5. Cover camera pitch -80, -70, and 0 degrees.
6. Cover 30, 60, and 120 FPS caps where the hardware can sustain them.
7. Capture first-person and third-person images for the same trial.
8. Keep failed captures and failed index attempts. They are evidence about the
   pipeline, not noise to delete.

The formal reference batch used 36 independent trials:

- Walk, Jog, and Sprint: 12 each.
- 30, 60, and 120 FPS caps: 12 each.
- Pitch -80, -70, and 0 degrees: 12 each.
- Approach durations around 0.5, 1, 2, and 3 seconds.

The final recorded batch had 1,116 first-person and 144 third-person images, all
reviewed. No target interior clipping was confirmed in that batch. The three
additional regression suites contributed 250 reviewed images.

Keep the difference between these outcomes explicit:

- **capture failure:** the image or metadata was not produced correctly;
- **index failure:** the Pose Search route did not load or select as expected;
- **visual failure:** the image was captured correctly and a human confirmed the
  target clipping;
- **not reviewed:** no human decision is recorded yet.

Do not convert a capture failure into a pass by deleting the row.

## 5. Choose a safe range from evidence

Start with the selected-time distribution, not with a guessed clip length.

1. Plot or tabulate confirmed visual failures by sequence and selected time.
2. Separate a single-clip failure from a blend-dependent failure.
3. Identify the smallest interval that contains the repeatable failures.
4. Add a margin for sampling, blend, and retarget differences.
5. Create a dedicated database that indexes only the retained ranges.
6. Keep the original clip and original database available.
7. Re-run the full matrix and review the images again.

The reference retained these ranges:

| Animation | Indexed ranges in seconds | Not indexed in the middle |
| --- | --- | --- |
| `M_Neutral_Run_Stop_F_Rfoot` | 0 to 0.8; 1.55 to 3.166667 | 0.8 to 1.55 |
| `M_Neutral_Run_Stop_F_Lfoot` | 0 to 0.65; 1.15 to 3.166667 | 0.65 to 1.15 |

The excluded interval is a sampling policy, not a frame-by-frame proof. Do not
describe the whole excluded interval as confirmed dangerous. The Lfoot range was
a conservative response to a mixed transition case.

### Sampling-time caveat

UE 5.4 resolves a selected time to a sample with
`RoundToInt(SchemaSampleRate * Time)`. The reference schema is 30 Hz. A selected
sample at 0.8 seconds can correspond to a continuous playback time slightly
above 0.8 seconds. The recorded maximum was about 0.81503 seconds, still mapping
to the retained 0.8-second sample.

Keep both the selected sample and the continuous time in the evidence. Do not
claim that playback never crosses the nominal boundary, and do not treat an
index check as a substitute for visual review.

## 6. Protect the original data and keep a rollback route

Do not delete or edit the original GASP clips to make a test pass.

Use this sequence:

1. Close the editor normally and back up the assets you will touch.
2. Record SHA-256 hashes for the original clips and databases.
3. Duplicate the Stop data into project-owned Dense and Sparse databases.
4. Create an isolated Chooser route for the Horror first-person Stop policy.
5. Keep the original GASP route available as the fallback.
6. Record which assets changed and which references point to the new route.
7. Test the new route in the editor and in a packaged build.

The reference route is:

```text
ABP_LocomotionExample
  Update_MotionMatching
    CHT_FirstPersonRangesExample
      Dense/Sparse branches
        PSDB_FirstPersonStopExample
```

The Dense and Sparse branches were copied into an isolated Chooser because UE
5.4 private nested objects could not be shared across packages in the required
way.

To roll back, restore the previous Chooser reference first. Keep the new assets
until the rollback is verified, then remove them only after a normal editor
shutdown. Do not overwrite a loaded asset on disk.

## 7. Design the before/after regression

The before and after runs must differ only in the Stop data route. Keep the map,
character, body, camera, FOV, movement values, and capture method fixed.

Run:

- the same 36-trial matrix;
- the same early and settled frame review;
- the same first-person and third-person capture paths;
- the same pitch and FPS caps;
- a fresh index or cache-clear run;
- a packaged-build check.

Compare:

- the selected sequence and time distribution before and after;
- the number of confirmed visual failures;
- the transition quality, not only the settled pose;
- whether the new route still selects the intended gait and direction;
- whether the original route remains available for rollback.

A reduction in failures is not enough if the new route produces a stiff stop,
misses a support phase, or selects an unrelated animation. Review the images.

## 8. Rejected alternatives

- Hard-locking the upper chest to zero: stiff and unnatural.
- Replacing Run Stop with Walk Stop: still produced forward lean and an early
  third-person walk-stop pose.
- Hiding the whole upper body: does not fix the underlying pose.
- Moving the camera or increasing FOV: changes the symptom, not the animation.
- Deleting the original clips: destroys evidence and is not necessary.

## 9. Limits

The policy is specific to the recorded skeleton, body, camera, and GASP
revision. A new retarget, Overlay, FOV, body mesh, or database needs a new
regression.

The 36-trial result is strong evidence for the tested matrix, not a proof for
every continuous frame, every character, or every camera angle. See
[evidence.md](evidence.md) and [../KNOWN_LIMITATIONS.md](../KNOWN_LIMITATIONS.md).
