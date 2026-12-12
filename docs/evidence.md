# Evidence Index

This index summarizes evidence held privately. Dates distinguish the original
reference runs from the independent R0 sample reproduction.

For the A-E status of each capability, see
[REPRODUCIBILITY_MATRIX.md](REPRODUCIBILITY_MATRIX.md).

## Independent R0 evidence, 2026-11-28

The dated private ledger contains the isolated editor process identity,
engine build, frame-by-frame camera and possession traces, input schedule,
gait and bone samples, game-viewport PNGs, save results and fresh-process
reload traces. The final route ran with a 30 FPS cap and recorded actual
game times. Its 218 captures sampled gameplay at 758 × 402. Slow turns and
stops showed foot and arm movement against the floor. At a −76.5° pitch,
exterior shoulders and forearms briefly entered the lower part of the frame.

The first camera-correct run exposed a sliding idle pose. The original
duplicate failed the AnimBP's character cast. After fixing inheritance, a
full-head mannequin obscured the view in a Run stop. The independent local
body retains the original skeleton, arms, torso and legs and excludes the
head and neck surfaces. This mannequin used a local mesh setback of 18 cm.
Its shadow uses the same body geometry. These are sample-specific choices.
The failed images and comparison runs were retained privately.

The Win64 Development cook, stage and archive completed. Both launches
loaded the default map and exited with code 0. Six images from the first,
fixed-timestep run showed the background and level labels with the floor and
mannequin missing. A second launch used real-time pacing with a 30 FPS cap,
the default texture pool, and a longer capture window. Its eight 960 × 540
images show the obstacles, floor, a foot and hand on look-down, limb motion
during forward input and both legs at deep pitch. The controller and pawn
referenced each other, the cooked AnimBP referenced that pawn, and the active
mesh was the local body variant. The pawn's arm read zero before and after
movement. The two runs do not isolate the cause of the first capture failure.

## Evidence table

| Claim | Private evidence reference | Date | Recorded scope | Public material | Restricted dependency |
| --- | --- | --- | --- | --- | --- |
| Stable camera and visible first-person body | Private first-person setup archive | 2026-09-13 | 57 checks, 1,142 samples, 90 images; 18 interaction, input, and F8 checks | This documentation | GASP, Quinn/UEFN meshes, project Blueprints |
| Bounded chest correction | Private chest-correction archive | 2026-09-13 | 463 audited files; 6 persisted checks; 0 errors/warnings | This documentation | GASP, FP body AnimBP, skeleton |
| Forward Stop diagnosis and safe ranges | Private Stop acceptance archive (formal configuration and run ledger retained privately) | 2026-09-19 | 36 formal trials; 1,116 FP and 144 TP images; 0 confirmed clipping | This documentation | GASP clips, derived databases, Choosers |
| Stop regression suites | Private Stop regression archive | 2026-09-19 | Regular, Stop -80, Stop 0; 250 images reviewed | This documentation | Project map, capture scripts, assets |
| Horror Jog/Sprint and Start | Private horror-locomotion archive (continuation status and production manifest retained privately) | 2026-10-17 | 60 checks, 5,990 samples, 1,260 images; five batches 277 checks, 11,616 samples, 1,630 images | This documentation | Derived animations, databases, Choosers, Blueprints |
| Camera micro-motion | Private camera micro-motion archive (technical review and delivery checks retained privately) | 2026-10-18 | 63 checks; 1,116 FP and 144 TP images; max combined angle about 0.35125 degrees | This documentation and parameter table | Camera modifier and player component Blueprints |
| Packaged chooser repair | Private packaged-build repair archive (repair report and manifests retained privately) | 2026-10-22/23 | 363 checks; packaged Dense and Sparse 33 checks each | This documentation | Derived Choosers, AnimBP, cooked package |
| HLA limits | Private HLA handoff and analyzer reports | 2026-10-18 | F1/F2/F3 unfixed; real-data thresholds uncalibrated | This documentation | HLA source not copied |

## Forward Stop detail

The main pre-fix baseline recorded 8 confirmed clipping trials out of 36. A
separate reliable replay of the original database added 4 confirmed abnormal
trials out of 7. The report counts 12 traceable abnormal trials across those two
groups and does not mix other diagnostic batches into the rate.

The strongest source was `M_Neutral_Run_Stop_F_Rfoot`. The reliable replay
confirmed abnormal selected times from 0.950149 to 1.326962 seconds. A smaller
case involved `M_Neutral_Run_Stop_F_Lfoot` at 0.893368 seconds after a transition
from Rfoot; the blend contribution could not be fully separated.

The post-fix formal batch recorded:

- 36 independent trials;
- 57 checks and 5,701 samples;
- 1,260 images, including 1,116 first-person and 144 third-person;
- 0 confirmed target interior clipping;
- 0 errors and 84 `LogHttp` network warnings.

The three required suites added 250 reviewed images. The report does not claim
that every continuous frame is safe.

## Safe-range detail

| Animation | Retained ranges | Excluded middle |
| --- | --- | --- |
| `M_Neutral_Run_Stop_F_Rfoot` | 0 to 0.8; 1.55 to 3.166667 | 0.8 to 1.55 |
| `M_Neutral_Run_Stop_F_Lfoot` | 0 to 0.65; 1.15 to 3.166667 | 0.65 to 1.15 |

The report recorded 21 continuous playback times briefly above 0.8 seconds, with
a maximum of about 0.81503 seconds. They mapped to the retained 0.8-second
sample under the 30 Hz sampling rule. The excluded-index check recorded zero
violations. This is not a claim that continuous playback never crosses the
nominal boundary.

## Horror Run detail

The final delivery status was recorded as
`forward-domain validation with documented limits`. The final batch had 60
checks, 5,990 samples, and 1,260 images, with 0 runtime errors and 0 warnings.
The review covered 93 first-person pages and 12 third-person pages.

The five formal regression batches recorded 277 checks, 11,616 samples, and
1,630 reviewed images. The protection audit recorded 1,639 frozen files
unchanged, 9 intentional modifications, and 14 new hashes.

The recorded limits are:

- final female character and full directional styling not implemented;
- legacy side/diagonal/backward movement retains 500/700 speed rules;
- strict stance drift maximum about 3.084 cm;
- 120 FPS request measured a median of about 93 to 95 FPS, not stable 120;
- natural Start samples mainly Rfoot, with Lfoot covered by a constrained path;
- external arm/chest occlusion remains at extreme look-down;
- numeric pass is not a substitute for visual review.

## Camera micro-motion detail

The Standard 36-trial Stop batch recorded 63 checks, 1,116 first-person and 144
third-person images, and a maximum combined Pitch/Roll angle of about 0.35125
degrees. The direction batch recorded 60 checks, 132 images, and a maximum of
about 0.35042 degrees. Added Yaw was zero.

The steady Sprint comparison recorded maximum combined angles of 0 for Off,
about 0.15725 degrees for Low, and about 0.35120 degrees for Standard. The
uncapped median was about 93.597 FPS. The project did not claim stable 120 FPS
or human comfort.

## Packaged chooser repair detail

The cooked build exposed a context type mismatch. The editor resolved the
property dynamically; the cooked build did not. The recorded symptoms were
stationary Walk Loop and Jump/Fall selections while movement velocity was zero.

The repair changed four existing assets:

- `CHT_Horror_Run_Ranges`;
- `CHT_Horror_Run_Ranges_Dense`;
- `CHT_Horror_Run_Ranges_Sparse`;
- one `EvaluateChooser` input pin in `ABP_RuntimeExample`.

Five old Walk/InAir/Sparse subtrees were copied into a correctly typed runtime
binding context. The filters, row order, and database references were preserved.
The animation sequences, Pose Search database content, Pawn, movement policy,
camera, Low parameters, and safe Stop ranges were not changed.

The delivery manifest recorded 363 checks. The packaged Dense and Sparse runs
each recorded 33 checks. The package covered stationary look, small and large
mouse input, temporary look ignore, Walk/Jog/Sprint stops, strafing, diagonals,
debug view, Off/Low camera modes, and Jump-disabled behavior.

## Evidence rules

- Use actual release time, not the planned filename label.
- Keep failed runs and failed capture attempts.
- Bind visual review decisions to the run.
- Do not infer missing metadata.
- Do not treat an error-free log as visual acceptance.
- Do not publish a raw screenshot or log without a separate privacy and license
  review.
