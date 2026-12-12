# Installation and Reproduction

## Recorder 0.1

Use the [Recorder setup on Windows with UE 5.4.4](docs/stop_recorder.md) or
the [Chinese setup](docs/stop_recorder.zh-CN.md) for the source plugin.
The first-person reference setup below is a separate workflow. Try the
[synthetic converter exercise](examples/stop-recorder-synthetic/README.md)
before installing UE if you only need to review the CSV workflow.

For the [offline viewer](tools/stop-review/README.md), open the HTML directly.
The prerequisites below apply to rebuilding the UE reference setup manually.
See [the sample checkpoint](docs/REPRODUCIBILITY_MATRIX.md) for the verified subset.

## Prerequisites

- Unreal Engine 5.4.4.
- A legally obtained Game Animation Sample (GASP) project.
- A separate character project that you can back up and test.
- A fixed regression map with flat ground, ramps, stairs, small steps, and a
  drop.
- A packaged-build test path if your project ships a cooked build.
- Python 3.9 or newer only for the repository checker. Unreal does not need it.

Record the engine build, GASP source version, project revision, and starting
asset hashes before changing anything. Keep failed test batches.

## Step 0: create a rollback point

1. Close the editor normally.
2. Back up the project files you will touch.
3. Record SHA-256 hashes for the original assets.
4. Confirm that no Play-In-Editor session is running.
5. Keep the backup outside the future public repository.

Do not overwrite a loaded asset on disk while the editor is running. Do not
delete original GASP clips to make a test pass.

## Step 1: import GASP

Import GASP through the supported Epic Games distribution path. Keep the
original sample project separate from your production project.

Before proceeding, verify:

- the GASP animation, Pose Search, and Chooser assets load;
- the engine version is 5.4.4;
- you can open the sample character and play its locomotion;
- you have not copied the entire sample project into the public release folder.

The reference project used a hidden UEFN mannequin as the Motion Matching
source and a visible Quinn mesh as the local first-person body. A different
character requires a new retarget and a new safety review.

## Step 2: build the stable camera and visible body

Create the camera hierarchy on the character capsule:

```text
Capsule
  CameraRoot at (26, 0, 76) cm
    CameraVisualOffset at (0, 0, 0) cm
      FirstPersonCamera
```

Use controller rotation. Limit pitch to plus or minus 80 degrees. Do not attach
the camera to a head or neck bone. Do not add head bob or camera lag during the
baseline reproduction.

Set up two views of the same source pose:

- The hidden source mesh runs the GASP Motion Matching AnimBP.
- The visible local body reads the source pose through the retarget path.
- The full-body debug mesh keeps the head and neck.
- The local visible body hides the `neck_01` chain.
- Keep the chest, shoulders, arms, waist, and legs visible.
- Keep or recreate the neck seal on the `spine_05` attachment.

The reference body uses a component-space `spine_01` rotation correction before
returning to local space. It does not lock chest translation. A hard chest lock
made the upper body look stiff and was rejected.

## Step 3: add the bounded first-person chest correction

The reference project uses a bounded local additive correction on `spine_05` in
the first-person body AnimBP. It reads the current input pose relative to a
reference pose and limits the local rotation contribution. The recorded
captured range was about 6.1 to 12.8 degrees.

Do not copy a numeric limit from another skeleton without checking the local
axis. Do not hide the whole upper body to avoid clipping. Do not move the
camera or increase FOV as a substitute for fixing the pose.

Verify the correction in both first-person and third-person debug views. The
first-person body and the full shadow are intentionally different; that is not
automatically a bug.

## Step 4: reproduce and isolate the Stop failure

Do not start by deleting clips. First make the failure observable.

1. Create a diagnostic probe that uses the same production Chooser route.
2. Record the selected animation, selected time, database, gait, speed, input
   release time, camera pitch, and actual `seconds_since_release`.
3. Capture both first-person and third-person views.
4. Repeat across Walk, Jog, Sprint, several approach durations, several release
   phases, and at least pitch -80, -70, and 0.
5. Keep every failed attempt, including capture or indexing failures.

In the reference data, the Forward Stop failure was most repeatable on
`M_Neutral_Run_Stop_F_Rfoot` around 0.95 to 1.33 seconds. A smaller mixed case
involved `M_Neutral_Run_Stop_F_Lfoot`. The camera was stable; the pelvis and
spine moved the visible body into the view.

Create separate Dense and Sparse Stop databases and an isolated Chooser route.
Retain the original clips and original databases. Index only the selected
ranges described in [docs/motion_matching_stop_safety.md](docs/motion_matching_stop_safety.md).

## Step 5: add Horror Jog/Sprint and Start

Start with contact and continuity, not style. The reference structure is:

- two forward Horror loops;
- four contact-aware forward Start clips;
- a Horror Chooser route for the forward domain;
- a fallback to the existing compatible GASP route outside that domain.

Check foot contact, loop seams, start-to-loop continuity, early stop, and gait
interruptions. The recorded forward-domain target speeds were 350 cm/s for
Horror Jog and 500 cm/s for Horror Sprint. Do not silently change legacy
side/diagonal/backward speeds and call the result a unified style.

For UE 5.4, keep the GASP Sprint compatibility path if your character uses it:
GASP returns Run, and the character Tick sets `MaxWalkSpeed` to 700 while
sprint is requested. Releasing sprint returns control to GASP `UpdateMovement`.

## Step 6: add camera micro-motion as a removable layer

Create a `CameraModifier` that reads the incoming base view and adds only a
small Pitch/Roll oscillation. Do not add position, Yaw, FOV, mouse delay, or
head-bone binding.

Register one modifier instance from the player component. Add a small input
switch for Off, Low, and Standard. The reference default is Low and is not saved
between sessions. Use the parameters and test method in
[docs/camera_micro_motion.md](docs/camera_micro_motion.md).

## Step 7: run the regression matrix

At minimum, test:

- Idle, Walk, Jog, Sprint, strafe, diagonals, backward, pivots, and turns.
- Forward Stop at pitch -80 and pitch 0, with early and settled frames.
- Walk/Jog/Sprint, short and long approach, and several release phases.
- 30 and 60 FPS caps, plus an uncapped run if your hardware can measure it.
- Interaction, flashlight, debug view, and input mappings if you touched them.
- A fresh index or cache-clear run, because Pose Search can fail on first load.

Review the actual images, not just the JSON. Use actual release timestamps, not
the planned milliseconds in a filename.

## Step 8: validate the packaged build

Editor-only dynamic resolution can hide a Chooser type mismatch. Package the
project and repeat the core locomotion checks in the cooked build.

In the reference case, the cooked build declared the original
`ABP_SandboxCharacter` context while the actual animation instance was
`ABP_RuntimeExample`. The editor resolved the property dynamically; the cooked
build did not. The fix typed the `EvaluateChooser` input as the actual AnimBP
class and connected it to Self. The packaged Dense and Sparse checks then
passed.

## What is automated and what is manual

| Area | Status |
| --- | --- |
| Release file, link, path, secret, and manifest checks | Automated by `tools/check_release.py` |
| UE asset creation and Blueprint wiring | Manual |
| Pose Search range authoring | Manual or project-specific editor scripting |
| Chooser context repair | Manual, with a project-specific editor helper in the reference |
| PIE capture and visual review | Project-specific scripts plus human review |
| Packaged-build validation | Manual launch and project-specific probes |
| Comfort and motion-sickness acceptance | Human play test; not automated |

## Rollback

Restore only the assets you changed, after a normal editor shutdown. Do not
overwrite loaded assets. Keep the original GASP clips and databases available.
If you added a separate Chooser route, restoring the previous route reference
is usually enough to disable the policy without deleting the new assets.

The public repository does not provide a rollback script for your project.
