# Clean-Project Reproduction Plan

## Execution status as of 2026-12-12

| Plan | Independent progress | Remaining work |
| --- | --- | --- |
| A · Camera and body | Minimum subset verified on 2026-11-28. UE 5.4.4 sample child, one local mesh, possession, final view, directional PIE movement, eight stops, save/reopen and Win64 Development launch. The initial packaged visual check failed and a real-time repeat passed. | Full retarget and shadow setup, repeated stop conditions, independent Sprint, paired views, packaged route, first-launch diagnosis and user feedback. |
| B · Chooser | The packaged sample logged the AnimBP referencing the possessed pawn and one Dense Run Starts selection. No independent binding audit or Sparse comparison. | Check the AnimBP input, Self, context and references, then compare both branches in PIE and cooked runs. |
| C · Stop safety | No independent before/after safety matrix. [Three partial records](reproducibility.md) tested the viewer only. | Record actual sequences, playback, mirror and paired views. Reproduce the failure, then evaluate a reversible change. |

Plan letters describe tasks. The separate [evidence grades](REPRODUCIBILITY_MATRIX.md)
describe verification. The steps below are the full protocol, including work
beyond the minimum Plan A sample.

## Purpose

The UE tutorials describe a private reference implementation. This plan
defines the smallest independent test project that could reproduce the three
core behaviors without copying the production project:

- A. True First Person camera and visible body.
- B. Chooser type binding and asset reference checks.
- C. Motion Matching Stop safety diagnosis.

The plan uses manual Unreal Editor steps. The public repository does not include
a UE plugin, Blueprint installer, map, capture probe, or packaged sample project.

## Global prerequisites

- Unreal Engine 5.4.4. A different engine version needs a new plan.
- A legally obtained Game Animation Sample (GASP) source, used under the terms
  that apply to the user's Epic account.
- A dedicated test project that is separate from any production project.
- A visible body mesh and skeleton that the user is allowed to use. The
  reference used Quinn; another licensed mesh is acceptable if it is retargeted
  and reviewed.
- A small test map with a flat floor, a player start, and fixed lighting.
- A way to capture first-person and third-person images. The capture probe is
  project-specific and is not distributed.
- Python 3.9 or newer only for the repository checker. Unreal does not need it.

Before opening the editor:

1. Record the engine build, GASP source, project revision, and starting asset
   hashes.
2. Confirm that the test project is not the production project.
3. Back up the assets that will be duplicated or modified.
4. Record the date and operator for every batch.

Do not commit `Content`, `Config`, `Saved`, `Intermediate`, `Binaries`, packaged
builds, screenshots, logs, or traces to the public repository.

## Evidence rules

Every plan uses the same evidence rules:

- Record metadata before reviewing images.
- Use the actual release time, not a filename label.
- Keep failed captures and failed index attempts.
- Review first-person and third-person images separately.
- Mark missing fields as `unknown`; do not infer them.
- Do not mark a plan as passed without a dated run ledger and reviewed images.
- Keep raw evidence private until a separate privacy, provenance, and license
  review clears it.

## Plan A: True First Person basic setup

### Required version and assets

- Unreal Engine 5.4.4.
- Legally obtained GASP animation and Chooser content.
- A licensed visible body mesh, skeleton, and retarget path.
- A test map with a flat floor and a player start.
- No production Blueprint, map, screenshot, log, or private asset.

### Minimal manual steps

1. Create a clean UE 5.4.4 project and a dedicated test map.
2. Record the engine build, GASP source, project revision, and asset hashes.
3. Create a character with this camera hierarchy:

   ```text
   Capsule
     CameraRoot at (26, 0, 76) cm
       CameraVisualOffset at (0, 0, 0) cm
         FirstPersonCamera
   ```

   The values are reference values, not universal defaults. Use a fixed FOV
   (the reference used 90 degrees), controller rotation, and a pitch limit of
   plus or minus 80 degrees. Do not add head bob or camera lag in the baseline.

4. Add a hidden source mesh running the GASP Motion Matching AnimBP.
5. Add a visible body mesh that reads the source pose through a retarget.
6. Hide the intended neck chain only. Keep the chest, shoulders, arms, waist,
   and legs visible. Recreate the neck seal on the intended spine bone if the
   body design needs one.
7. Add a third-person debug camera or shadow that keeps the head and neck.
8. First run without the local spine correction. Then add a bounded correction
   and record the actual range. Do not copy the reference range without checking
   the local bone axes.

### Preconditions

- The skeleton and retarget direction are known.
- The visible body and source mesh use the intended pose relationship.
- The camera offset, FOV, pitch limit, near clip, lighting, and exposure are
  fixed across compared runs.
- The test project is not the production project.

### Test operations

1. Idle at neutral pitch for several seconds.
2. Look down to pitch -80 and return to neutral.
3. Turn 90 degrees left and right in place.
4. Walk forward for about two seconds and stop.
5. Jog forward for about two seconds and stop.
6. Sprint forward for about two seconds and stop.
7. Repeat each stop at least five times with different approach durations.
8. Repeat the core route at 30 and 60 FPS caps.
9. Repeat the core route in a packaged build.
10. Capture first-person and third-person images for the same trial.

### Expected result

- The camera view is stable and uses the recorded offset, FOV, and pitch limit.
- The visible body is present and follows the source pose through the retarget.
- The intended neck chain is hidden and the neck seal is correctly attached.
- No neck, back, shoulder, or chest interior surface enters the lens in the
  reviewed frames.
- The third-person view does not show a broken or unnatural pose.
- The packaged build agrees with the editor result.

### Failure diagnosis

| Symptom | First check |
| --- | --- |
| Whole view is wrong with the body disabled | Camera hierarchy, offset, FOV, pitch, near clip, capture path |
| Body is wrong in both first and third person | Skeleton, retarget, source AnimBP, body AnimBP |
| Body is wrong only in first person | Hidden bones, neck seal, local correction, camera distance |
| Failure appears only in some clips | Selected animation, database, time, and blend |
| Editor passes but packaged build fails | Chooser type binding, cooked references, asset redirectors |
| Failure changes with FPS or capture timing | Actual frame time, capture path, repeated trials |

### Evidence to save

- Run id, date, map, engine build, and project revision.
- Camera hierarchy, offset, FOV, pitch limit, and near clip.
- Source mesh, visible body, skeleton, retarget, and correction state.
- Gait, speed, input state, and actual release time.
- Selected database, sequence, time, and mirror flag.
- First-person and third-person image paths.
- Test result and human review decision.
- Failed captures and the reason they failed.

### Not reproducible without private assets

The exact Quinn/UEFN mesh setup, production Blueprint graphs, exact correction
range, test map, and private evidence are not available. A reader can reproduce
the design and test method with their own licensed body and skeleton; the result
will not be byte-identical.

## Plan B: Chooser type binding and asset references

### Required version and assets

- Unreal Engine 5.4.4.
- Legally obtained GASP Chooser, AnimBP, and Pose Search content.
- A test character and AnimBP that the user is allowed to modify.
- A packaged-build path for the test project.

### Minimal manual steps

1. Open the AnimBP that calls `EvaluateChooser`.
2. Inspect the input pin type. It must match the actual AnimBP class, not a
   different sample character class.
3. Confirm the input is connected to Self where the reference expects it.
4. Open the Chooser and confirm the context type matches the same AnimBP.
5. Use Reference Viewer or the asset registry to inspect the Chooser rows and
   Pose Search database references.
6. Check the Dense and Sparse branches separately. Record missing or broken
   references as `unknown` or `not_comparable`; do not auto-repair them during
   the inspection.
7. Cook and package the project.
8. In the packaged build, test stationary look, Walk/Jog/Sprint stops, strafing,
   diagonals, and the debug view.

### Preconditions

- The editor and packaged build use the same project revision.
- The actual AnimBP class is known.
- The Chooser context type is known.
- The test does not overwrite production assets.
- The packaged build is available for testing.

### Expected result

- Stationary look does not select Walk Loop or Jump/Fall while velocity is zero.
- Walk, Jog, Sprint, strafe, and diagonal inputs select the intended route.
- The packaged build matches the editor behavior.
- No missing Chooser or Pose Search database reference is silently ignored.

### Failure diagnosis

| Symptom | First check |
| --- | --- |
| Editor works, packaged build selects wrong poses | `EvaluateChooser` input type and Self connection |
| Stationary character plays Walk or Jump | Chooser context type or wrong branch |
| Wrong gait or direction | Chooser rows, filters, database references, trajectory |
| Missing or broken reference | Reference Viewer, redirectors, asset path, cooked package |
| Only one Dense/Sparse branch fails | Branch copy, nested object ownership, package boundary |

### Evidence to save

- AnimBP and Chooser asset names and hashes.
- Input pin type and Self connection.
- Chooser context type and Dense/Sparse branch status.
- Pose Search database references.
- Packaged build id and launch method.
- Selected database, sequence, time, and test result.
- Images or logs for stationary, Walk, Jog, Sprint, strafe, and diagonal cases.
- Failed references and the exact diagnostic message.

### Not reproducible without private assets

The exact private Chooser tree, runtime binding repair subtrees, class names, and
cooked package are not available. A reader can reproduce the type-check pattern
and the packaged-build test, but not the private asset graph.

## Plan C: Motion Matching Stop safety diagnosis

### Required version and assets

- Unreal Engine 5.4.4.
- Legally obtained GASP Run Stop clips, Pose Search databases, and Chooser.
- The Plan A camera and visible body, or an equivalent reviewed setup.
- A test map and a project-specific capture probe. The probe is not distributed.

### Minimal manual steps

1. Build a diagnostic probe that uses the same production Chooser route. Do not
   create a debug route that selects different poses.
2. Record the selected database, sequence, time, mirror flag, gait, speed,
   camera pitch, FPS cap, and actual `seconds_since_release`.
3. Capture first-person and third-person images for the same trial.
4. Reproduce the failure with repeated trials. Use the 36-trial matrix as a
   starting point: Walk/Jog/Sprint, 30/60/120 FPS caps, pitch -80/-70/0, and
   approach durations around 0.5, 1, 2, and 3 seconds.
5. Keep failed captures and failed index attempts.
6. Identify confirmed visual failures by sequence and selected time.
7. After human review, test candidate ranges in project-owned copies of the Dense
   and Sparse databases, and create an isolated Chooser route.
8. Keep the original clips and original databases available for rollback.
9. Re-run the same matrix and review the images again.
10. Repeat the core route in a packaged build.

### Preconditions

- The camera, body, FOV, lighting, and capture method are fixed.
- The original Stop clips are intact.
- The selected-time data is available.
- The test project is separate from production.
- The user accepts that a safe range is a sampling policy, not a frame-by-frame
  proof.

### Expected result

- The pre-fix route reproduces the target failure in at least one reviewed
  trial, or the absence of a failure is recorded as an unknown result rather
  than a pass.
- The post-fix route does not show target interior clipping in the reviewed
  matrix.
- The new route still selects the intended gait and direction.
- The Stop transition does not become stiff, miss a support phase, or select an
  unrelated animation.
- The packaged build agrees with the editor result.
- The original route remains available for rollback.

### Failure diagnosis

| Symptom | First check |
| --- | --- |
| Failure never appears | Wrong Chooser route, camera, body, or release phase |
| Failure is intermittent | Release phase, FPS cap, blend history, sample count |
| Safe range still fails | Blend margin, retarget, body correction, database rows |
| New route selects wrong gait | Chooser rows, filters, database references |
| Editor passes but packaged build fails | Chooser type binding or cooked references |
| No image but JSON says pass | Capture path, viewport selection, review ledger |

### Evidence to save

- Run id, date, map, engine build, and project revision.
- Camera, body, FOV, lighting, and capture configuration.
- Original and modified asset hashes.
- Selected database, sequence, time, mirror flag, gait, speed, and pitch.
- Actual `seconds_since_release` and FPS cap.
- First-person and third-person images.
- Confirmed failure, capture failure, index failure, or not-reviewed decision.
- Before/after selected-time distribution.
- Packaged-build result.

### Not reproducible without private assets

The exact clips, databases, Chooser, safe ranges, body correction, map, and
36-trial evidence are not available. A reader can reproduce the diagnosis and
range-selection method with their own legally obtained GASP content, but the
resulting ranges will differ.

## Execution order and exit criteria

1. Execute Plan A first. A broken camera or body makes Plan C uninterpretable.
2. Execute Plan B before trusting a packaged Plan C result.
3. Execute Plan C with the same camera, body, map, and capture method as Plan A.
4. Keep a dated ledger for each run. Summarize only reviewed outcomes above.
5. Update the reproducibility matrix only after a dated run ledger and reviewed
   images exist.

A plan is complete only when:

- the required assets were legally obtained;
- the test project and asset hashes are recorded;
- the test operations were executed;
- the expected result was checked against images, not only numeric output;
- failures and unknowns are preserved;
- the evidence has passed a separate privacy and license review.

## What this plan does not authorize

- Redistributing GASP, derived animations, Pose Search databases, Choosers,
  Blueprints, meshes, skeletons, maps, screenshots, logs, or packaged builds.
- Downloading or copying restricted assets into the public repository.
- Creating a public UE sample project from restricted or unreviewed assets.
- Copying the private production project.
- Changing the MIT scope.
- Publishing a Release or changing repository visibility.
- Treating this plan as a substitute for a clean-project execution.
