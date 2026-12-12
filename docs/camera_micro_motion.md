# Camera Micro-Motion

The reference camera micro-motion is a small, removable Pitch/Roll layer. It is
not head bob, camera lag, or a head-bone attachment.

The sections marked **Reference implementation** describe recorded values. The
sections marked **Generic comfort guidance** are suggestions for testing, not
medical advice or a universal comfort standard.

## 1. Modes and intended use

| Mode | Scale | Intended use |
| --- | --- | --- |
| Off | 0 | Baseline, debugging, and players who prefer no added motion |
| Low | 0.45 | Default reference mode; subtle movement cue |
| Standard | 1.0 | Comparison mode for evaluating the authored effect |

Low is the user's subjective preference in this project. It is not the best
setting for every player. Some players will prefer Off, and some may find any
added camera motion uncomfortable.

The effect is not a replacement for animation, footstep feedback, or weapon
motion. It should not be used to hide a broken body pose.

## 2. Why the motion should be restrained

The first-person camera is close to the chest, shoulders, and neck seal. A large
camera oscillation can:

- make existing body occlusion more noticeable;
- amplify a Stop transition that is already unsafe;
- reduce readability during interaction or aiming;
- increase the chance of motion discomfort;
- make small distant targets harder to track.

The reference therefore adds only a bounded Pitch/Roll oscillation. It has no
position offset, Yaw, FOV change, mouse delay, Control Rotation write-back, or
head-bone binding.

## 3. Reference parameters

| Parameter | Value |
| --- | --- |
| Walk Pitch | 0.12 degrees |
| Jog Pitch | 0.22 degrees |
| Sprint Pitch | 0.32 degrees |
| Walk Roll | 0.08 degrees |
| Jog Roll | 0.14 degrees |
| Sprint Roll | 0.20 degrees |
| Walk frequency | 1.35 Hz |
| Jog frequency | 1.50 Hz |
| Sprint frequency | 1.65 Hz |
| Total Pitch/Roll limit | 0.40 degrees |
| Amplitude smoothing time | 0.12 seconds |
| Pitch fade start | 55 degrees absolute |
| Pitch fade end | 78 degrees absolute |

Pitch uses twice the main phase; Roll uses the main phase. The horizontal speed
interpolates between 200, 350, and 500 cm/s reference speeds. Non-forward motion
is attenuated conservatively.

These are reference values, not universal defaults. A different body, camera
distance, FOV, or animation set needs its own review.

## 4. Minimal wiring

1. Create a `CameraModifier` Blueprint with a `BlueprintModifyCamera` graph.
2. Add initialization, cache, and mode-setting functions to the player
   component.
3. Register one modifier instance at BeginPlay.
4. Add Off/Low/Standard input branches to the character.
5. Keep the existing interaction and flashlight camera source unchanged.
6. Do not save the selected mode unless you have a separate persistence design.

The reference uses keys 1, 2, and 3 on the main keyboard row. The default is
Low. F8 third-person debug does not add the effect. Returning to first person
reuses the original instance.

Register one instance and reuse it. Creating a new modifier on every mode change
can stack effects and make the result difficult to reproduce.

## 5. Avoid over-shaking

Use this order when tuning:

1. Start with Off and verify the base camera.
2. Compare Low and Standard on the same route.
3. Change amplitude and frequency separately; do not tune both at once.
4. Keep the smoothing time long enough to avoid a step at gait changes.
5. Keep the pitch fade so extreme look-down does not add another moving layer.
6. Test Walk, Jog, Sprint, turns, and every Stop transition.
7. Remove any additional head bob or camera lag while measuring this layer.

If the view shakes during a stop, first check whether the base camera or the
selected animation is moving. The micro-motion can amplify a problem without
being its cause.

## 6. Check occlusion and clipping

Compare Off, Low, and Standard with the same trial, camera pitch, and body pose.
Do not compare a Low image from one run with an Off image from a different run.

Review:

- neutral idle and extreme look-down;
- Stop at pitch -80, -70, and 0;
- turns in place and while moving;
- flashlight and interaction states;
- first-person and third-person views;
- packaged build, if the project ships one.

If a body surface appears in Low but not Off, record whether it is caused by the
added angle or by the base view. The micro-motion is not a fix for an unsafe
pose. If the surface is already present in Off, fix the camera or body first.

## 7. Comfort testing

**Generic comfort guidance:** use a short, controlled protocol rather than a
single long session.

- Establish an Off baseline.
- Test Off, Low, and Standard in a randomized or counterbalanced order.
- Keep sessions short and include breaks.
- Ask about nausea, headache, eye strain, dizziness, and disorientation.
- Stop immediately if the tester feels unwell.
- Record the tester's preference separately from technical pass/fail.
- Re-test after changing FOV, camera offset, body mesh, or animation layers.

Low is not proven to be comfortable for all players. The recorded technical
checks do not replace a comfort study.

## 8. Recorded validation

- Standard 36-trial Forward Stop: 63 checks, 1,116 FP and 144 TP images.
- Direction cases: 33 cases, 132 images, 60 checks.
- Maximum combined Pitch/Roll angle: about 0.35125 degrees in the Stop batch and
  about 0.35042 degrees in the direction batch.
- Added Yaw: zero.
- Off mode: exact base-view restoration in the recorded checks.
- Steady Sprint: Off 0, Low about 0.15725 degrees, Standard about 0.35120
  degrees maximum combined angle.
- Interaction, flashlight, F8, and independent saved-load checks passed.

The test clips are about 22 frames over 3.3 seconds. They are useful for
ordering and amplitude comparison, not for a comfort decision.

The maximum measured angle is a specific test result, not a universal comfort
threshold.

## 9. Limits

- The technical pass does not prove comfort, naturalness, or absence of motion
  sickness.
- The uncapped median was about 93.6 FPS; stable 120 FPS was not demonstrated.
- Extreme look-down still shows existing external hands, forearms, and chest
  armor. The micro-motion does not remove that occlusion.
- The effect is specific to the tested camera and body. Re-test after changing
  FOV, camera offset, body mesh, or animation layers.
- A small final-view angular difference can affect very small targets at long
  range. The reference did not generalize a hit-rate guarantee.

See [evidence.md](evidence.md) and [../KNOWN_LIMITATIONS.md](../KNOWN_LIMITATIONS.md).
