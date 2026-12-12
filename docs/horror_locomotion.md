# Horror Locomotion

This tutorial describes the reference Horror Jog/Sprint and Start/Loop
structure and how to validate it. It is not a generic locomotion package.

The sections marked **Reference implementation** describe recorded values. The
sections marked **Generic tuning guidance** are suggestions for building your
own test plan, not universal settings.

## 1. Design goal

The reference implements a forward Horror domain:

- two forward loops;
- four contact-aware forward Start clips;
- a Horror Chooser route and Dense/Sparse Pose Search databases;
- a fallback to the compatible GASP route outside the forward domain.

The intended result is a controlled, deliberate forward jog and sprint with
clear starts, not a generic faster walk. The project does not claim a unified
all-direction horror style.

The recorded forward-domain target speeds are 350 cm/s for Horror Jog and
500 cm/s for Horror Sprint. Legacy side, diagonal, and backward movement keeps
the original GASP rules at 500 and 700 cm/s. A transition between the two
domains can change speed and style; this is a known limitation.

## 2. Loops, Starts, and actual speed

A locomotion loop has an authored cadence and stride. The character also has a
world velocity. If those two are not compatible, the result can look like
walking in place, sliding, or over-striding even when the animation itself is
clean.

The reference Start clips use contact-aware support windows:

- the first part keeps the original foot contacts and left/right startup choice;
- a transition window blends into the corresponding loop;
- the tail continues at the same phase and speed.

The loop clips were checked for:

- all-key continuity, including pelvis, thighs, calves, feet, and balls;
- loop endpoint continuity;
- foot contact and support drift;
- start-to-loop transition continuity;
- early stop and gait interruption.

The recorded strict stance drift maximum was about 3.084 cm. This is not zero
foot sliding.

### Reference speed table

| Direction | Speed |
| --- | --- |
| Walk forward | 200 cm/s |
| Jog forward | 500 cm/s |
| Sprint forward | 700 cm/s |
| Strafe | 350 cm/s |
| Backward | 300 cm/s |

The Horror forward animation domain uses its own 350/500 target speeds. Outside
that domain, the legacy GASP direction rules remain. Do not silently change the
legacy speeds and call the result a unified style.

## 3. UE 5.4 Sprint compatibility

The UE 5.4 GASP character marks Sprint as coming in 5.5. Its `GetDesiredGait`
still returns Run when Sprint is requested. The reference keeps that behavior and
adds a compatibility path:

1. The character Tick checks whether Sprint is wanted.
2. While wanted, it sets `MaxWalkSpeed` to 700.
3. On release, it returns control to GASP `UpdateMovement`.

This is not a separate 5.5 Sprint animation set. Do not describe it as one.

## 4. Movement, acceleration, braking, and trajectory

**Generic tuning guidance:** treat the following as one system:

- `MaxWalkSpeed` and the requested gait;
- acceleration and braking deceleration;
- ground friction and rotation rate;
- the Motion Matching trajectory input;
- the animation selection and its target speed;
- the actual foot contact in the rendered result.

The public evidence records the speed table above, but it does not publish a
complete acceleration, braking, friction, or trajectory-parameter table. Do not
copy unknown values from another project and expect the same result.

A practical tuning order is:

1. Set a speed that matches the authored stride and cadence.
2. Tune acceleration and braking so the character reaches and leaves that speed
   without a visible snap.
3. Check that the trajectory passed to Motion Matching matches the actual
   velocity.
4. Check that the selected animation belongs to the intended gait and
   direction.
5. Review foot contact, support drift, and the stop transition in images.

If the trajectory says one thing and the character velocity says another, the
selector can choose a pose that looks correct in isolation but wrong in motion.

## 5. Why changing Play Rate alone is not enough

Changing Play Rate changes the playback cadence. It does not automatically
change:

- stride length;
- foot contact position;
- support phase;
- pelvis height;
- upper-body lean;
- the Stop transition;
- the trajectory used for selection.

A faster Play Rate can therefore make a walk cycle look hurried while the feet
still slide, or make a jog look weightless while the support foot travels. Use
Play Rate only after the speed, stride, and contact relationship is understood.

## 6. Validation plan

Run the same route before and after a locomotion change. Record the engine
build, GASP source, project revision, map, character, camera, and asset hashes.

At minimum, review:

- loop seam at the start and end of each loop;
- Start-to-loop transition;
- left and right support phases;
- foot contact and stance drift;
- early stop from each gait;
- gait interruption and re-entry;
- forward lean and upper-body stability;
- camera behavior during the transition;
- the same route in a packaged build.

The final reference Horror Run batch recorded:

- 60 checks, 5,990 samples, 1,260 images;
- 0 runtime errors and 0 warnings;
- 93 first-person pages and 12 third-person pages reviewed;
- five formal regression batches with 277 checks, 11,616 samples, and 1,630
  reviewed images;
- a protection audit with 1,639 frozen files unchanged, 9 intentional
  modifications, and 14 new hashes.

The packaged chooser repair recorded 363 checks. The packaged Dense and Sparse
runs each passed 33 checks. The cooked build covered stationary look, small and
large mouse input, temporary look ignore, Walk/Jog/Sprint stops, strafing,
diagonals, debug view, Off/Low camera modes, and Jump-disabled behavior.

These numbers describe the recorded project and map. They are not a claim that
the same animation set is safe for another skeleton or game.

## 7. Reproduce the structure

1. Obtain GASP through the supported Epic distribution path.
2. Back up the project and record asset hashes.
3. Build the stable first-person camera and visible body first.
4. Add the forward loops and verify loop seams and foot contact.
5. Add the contact-aware Starts and verify Start-to-loop continuity.
6. Create the Horror Chooser route and Dense/Sparse databases.
7. Set the forward-domain speeds and keep the legacy fallback explicit.
8. Add the UE 5.4 Sprint compatibility path if your character uses it.
9. Run the editor and packaged regressions.
10. Keep failed batches and record the exact scope of every pass.

Do not add a new direction or gait to the style claim until it has its own
contact, transition, and packaged-build evidence.

## 8. Common mistakes

- Changing only Play Rate and assuming the stride and contact are fixed.
- Copying speed values without checking the authored cadence.
- Ignoring the trajectory input and tuning only the animation.
- Testing only forward motion and calling the whole locomotion set complete.
- Treating a numeric pass as visual acceptance.
- Testing only in the editor and missing a cooked-build Chooser mismatch.
- Deleting a failed batch to make the final report look cleaner.

## 9. Limits

- The final female character was not implemented.
- Full directional horror styling was not implemented.
- The natural Start sample was mainly Rfoot; Lfoot used a constrained real
  Motion Matching path.
- The 120 FPS request was not a stable 120 FPS result; the uncapped median was
  about 93.6 FPS.
- The packaged test did not operate the OS mouse or window focus. It does not
  claim a complete manual mouse-flow acceptance.
- Numeric passes do not replace image review.

See [evidence.md](evidence.md) and [../KNOWN_LIMITATIONS.md](../KNOWN_LIMITATIONS.md).
