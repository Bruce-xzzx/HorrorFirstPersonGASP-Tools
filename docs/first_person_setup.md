# True First Person Setup

This tutorial describes the reference camera and visible-body setup and how to
test it without confusing a camera problem with an animation problem. It is a
manual Blueprint workflow, not a script that edits your project.

The sections marked **Reference implementation** describe what was recorded in
the private reference project. The sections marked **Generic diagnostic
guidance** are reproducible engineering advice, not claims that the same values
or results apply to every character.

## 1. What 'True First Person' means here

In this project, True First Person means:

- the view camera is close to the character's head position;
- a local visible body remains in the scene;
- the camera is not parented to a head or neck bone;
- the visible body reads the same source pose through a retarget and may add a
  bounded local correction.

The reference uses a hidden UEFN mannequin as the Motion Matching source and a
visible Quinn mesh as the local body. The full-body debug shadow reads the same
source pose but keeps the head and neck for third-person comparison.

This is different from a camera-only first-person setup. A camera-only setup
can look correct while the visible body is absent, hidden, or driven by a
different pose.

## 2. Dependency chain

The view is the final result of several independent layers:

```text
Input and CharacterMovement
  -> GASP AnimBP and Chooser
    -> selected animation, database, and time
      -> source skeletal pose
        -> retarget and first-person body AnimBP
          -> visible body pose

Character Capsule
  -> CameraRoot
    -> CameraVisualOffset
      -> FirstPersonCamera
```

The camera hierarchy and the body pose meet only at render time. Changing the
camera does not change the selected pose, and changing the pose does not repair
a camera offset.

| Dependency | What it controls | What to verify |
| --- | --- | --- |
| `CameraRoot` | Nominal eye position relative to the capsule | Offset is intentional and recorded |
| `CameraVisualOffset` | Optional effect layer | Zero in the stable baseline unless separately tested |
| FOV | How much of the body and world enters the frame | Same value across compared runs |
| Skeleton and retarget | Bone axes, proportions, and pose transfer | Local axes and retarget direction are known |
| GASP AnimBP and Chooser | Which animation and time are selected | Selected database, sequence, and time are logged |
| Visible body AnimBP | Local spine correction and hidden-bone policy | Correction is bounded and does not lock translation |
| Neck seal | Visible attachment near the camera | Attached to the intended spine bone and reviewed at extreme pitch |

**Reference implementation:** the camera hierarchy was
`Capsule -> CameraRoot (26, 0, 76 cm) -> CameraVisualOffset (0, 0, 0 cm) ->
FirstPersonCamera`. The camera used controller rotation, a plus or minus 80
degree pitch limit, 90 degree FOV, and no head bob or camera lag.

The 90 degree FOV and the 26/0/76 cm offset are reference values, not universal
defaults. A different body, skeleton, or camera distance needs its own review.

### When possession restores a 225 cm camera arm

In the UE 5.4.4 Game Animation Sample, open `CBP_SandboxCharacter` and follow
`ReceivePossessed` through `SetupInput` to `UpdateCamera`. On possession this
call uses `Interpolate = false`. It selects a camera style and writes the spring
arm length and socket offset. The original Close preset specifies 225 cm.
Changing only the SpringArm component default leaves that write in place.

1. In your first-person child Blueprint, inspect the inherited `CamStyle_Far`,
   `CamStyle_Close`, and `CamStyle_Aim` defaults. For a zero-length rig, set
   each preset's `SpringArmLength` to 0 and `SocketOffset` to (0, 0, 0).
   Record FOV separately for each style. Compile and save the child.
2. Start **Play In Editor** at the player start. Read PlayerController 0's
   controlled pawn and verify the expected child class. Take samples before
   applying any runtime overrides. Simulate can produce a play world without
   a possessed local player.
3. In the same frames, record the arm length, active camera world location,
   and the controller's player view point. Compare the view to the intended
   capsule-local offset transformed by the pawn's current transform. In the
   independent sample copy that offset was (26, 0, 76) cm. Repeat while
   moving, turning and looking down, then close the editor and test again in
   a fresh process. Review the visible body in the resulting game images.

### When the capsule moves but the feet stay planted

The R0 test initially reached 500 cm/s with an active first-person camera.
During that run the left foot traveled less than 0.1 cm along the character's
local forward axis. Looking down revealed a stationary pose sliding across
the floor. The game mode spawned a duplicate Blueprint whose direct parent
was native Character. The stock sample AnimBP expected a subclass of
`CBP_SandboxCharacter`. Its pawn owner existed, but its cached character
and movement references were both empty.

Create an actual child of the sample character and choose its generated class
as the game mode's default pawn. Carry over the saved camera-style structures.
At runtime record the full class path, verify the AnimBP's cached character is
the possessed pawn, and verify its movement reference is that pawn's movement
component. Look for a second unpossessed test character at the player start.
The R0 map retained one from an earlier trial.

Look down during acceleration and after key release. A foot visible in a
standing screenshot establishes body visibility at that pose. Foot motion
relative to the capsule and the floor distinguishes stepping from sliding.
Use actual camera pitch to identify the image; the sample's look input sign
can reverse a capture label. The dated results are in the
[reproducibility matrix](REPRODUCIBILITY_MATRIX.md).

The corrected R0 mannequin exposed its own head during a Run stop. A local
mesh variant excluded surfaces weighted primarily to the head and two neck
bones and retained the sample skeleton. Moving that mesh 18 cm back relative
to the capsule kept more of the view clear in the tested stop. The camera
remained at its measured eye position throughout. Compare a standing frame
with the first few frames after release before choosing a mesh offset for
another body.

For the packaged smoke test, launch the archived Development build on its
default map and capture the actual game viewport at neutral pitch, looking
down, moving and after release. In R0 the initial fixed-timestep run reported
the correct pawn and velocity while its images showed little beyond the
background and level labels. A real-time run of the same binary showed the
floor, obstacles and animated limbs. Both sets are recorded in the
[evidence index](evidence.md).

## 3. Why moving the camera alone does not fix body clipping

A camera transform changes the projection of the scene. It does not change the
pelvis, spine, neck, or arm pose. Moving the camera forward, backward, or
changing FOV can make one screenshot look better while leaving the underlying
pose unsafe.

Use the following first-pass classification before changing assets:

| Symptom | More likely class | Evidence to collect first |
| --- | --- | --- |
| The whole view shifts, but the body silhouette is consistent | Camera or lens setup | Camera offset, FOV, pitch, near clip, and a no-body baseline |
| The neck, chest, or back enters the lens only in some poses | Body pose or retarget | First-person and third-person images of the same pose |
| The failure appears only after certain approaches or release phases | Animation selection or blend | Selected database, sequence, time, mirror flag, and release time |
| The body looks wrong in both first and third person | Skeleton, retarget, or animation content | Source pose, retarget chain, and a neutral-pose comparison |
| The failure changes with frame rate or capture timing | Sampling, blend, or capture path | Actual frame time, FPS cap, and repeated trials |

**Generic diagnostic guidance:** do not use a screenshot label as a substitute
for the selected time. A filename such as `0480ms` is a request label; the
actual `seconds_since_release` can differ.

## 4. Build a reproducible test scene

Use a fixed scene so a later image can be compared with an earlier one:

- one map and one known start position;
- flat ground for the primary test, with ramps and steps in a separate route;
- the same character, skeleton, retarget, body mesh, and neck seal;
- the same FOV, camera offset, pitch limits, and near clip;
- no head bob, camera lag, or micro-motion during the baseline;
- fixed lighting and exposure;
- first-person and third-person captures of the same trial;
- the engine build, GASP source, project revision, and asset hashes recorded.

If any of these conditions change, mark the comparison as not directly
comparable. Do not interpret a difference score as an animation-quality change
when the camera or lighting changed at the same time.

### Test sequence

Run the following sequence once with the visible body disabled and once with it
enabled. Keep both sets.

1. Idle at neutral pitch for several seconds.
2. Look down to the tested extreme, then return to neutral.
3. Turn 90 degrees left and right in place.
4. Walk forward for about two seconds and stop.
5. Jog forward for about two seconds and stop.
6. Sprint forward for about two seconds and stop.
7. Repeat each stop at least five times with different approach durations.
8. Repeat the core route at 30 and 60 FPS caps.
9. Repeat the core route in a packaged build.

For each trial, record:

- run id, map, engine version, and project revision;
- gait, speed, input state, and actual release time;
- selected database, sequence, time, and mirror flag;
- camera pitch, FOV, and camera offset;
- first-person and third-person image paths;
- test result and human review decision.

## 5. Isolate the failure before tuning

Use this order so that one change does not hide another:

1. **Camera-only baseline:** no visible body, no correction, no micro-motion.
   Verify the view direction, pitch limit, FOV, and capture path.
2. **Visible body baseline:** enable the body with no correction. Check whether
   the same pose is wrong in first and third person.
3. **Bounded correction:** add the local spine correction and re-run the same
   route. A correction that fixes one pose but makes the body stiff is not a
   pass.
4. **Animation selection:** change only the database or Chooser route. Keep the
   camera and body correction fixed so the selected pose is the variable.
5. **Packaged build:** repeat the core route after cooking. Editor-only dynamic
   resolution can hide a type or binding problem.

**Reference implementation:** the local body hides the `neck_01` chain but
keeps the chest, shoulders, arms, waist, and legs. The neck seal remains
attached to `spine_05`. The first-person body uses a bounded `spine_05` local
additive correction; the recorded captured range was about 6.1 to 12.8 degrees.
The full shadow does not use that correction.

Do not copy the recorded degree range to another skeleton without checking the
local axis. A different retarget can change both the sign and the scale.

## 6. Acceptance criteria

A trial is not accepted only because the JSON says `pass`. Review the images
and record what was actually seen:

- no neck, back, shoulder, or chest interior surface enters the lens;
- the neck seal is present and correctly attached;
- the visible body remains stable during look-down and turn;
- the third-person view does not show a broken or unnatural pose;
- the same trial does not fail only at one frame rate;
- the packaged build agrees with the editor result;
- the camera offset and FOV are the same as the compared baseline.

External hands, forearms, chest armor, or other intentional body surfaces may
still appear at the lower edge during extreme look-down. Record them separately
from interior clipping.

## 7. Common mistakes

- Attaching the camera to `head` or `neck_01` and then treating the result as a
  stable first-person camera.
- Hiding the whole upper body instead of fixing the pose.
- Hard-locking chest translation; the reference rejected this as stiff.
- Increasing FOV or moving the camera to hide a pose problem.
- Comparing images with different FOV, camera offset, exposure, or lighting.
- Reviewing only a settled screenshot and missing the transition frame.
- Treating a third-person image as sufficient evidence for a first-person view.

## 8. Limits

The recorded evidence covers one character, skeleton, retarget, body mesh, map,
camera setup, and GASP revision. It does not prove that the same offsets,
correction range, hidden-bone policy, or FOV are safe for another project.

The 57-check, 1,142-sample, 90-image first-person batch is evidence for the
recorded configuration, not a proof for every continuous frame or every camera
angle. See [evidence.md](evidence.md) and
[../KNOWN_LIMITATIONS.md](../KNOWN_LIMITATIONS.md).
