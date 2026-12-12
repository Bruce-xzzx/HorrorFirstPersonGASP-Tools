# Architecture

The layers below describe the private UE reference implementation. The standalone
[review tool](tools/stop-review/README.md) reads manual CSV observations and runs
independently of these layers.

## Reference layers

```text
Input and movement
  Enhanced Input -> GASP character movement -> trajectory and gait state

Animation source
  Hidden UEFN mannequin -> GASP Motion Matching AnimBP
    -> Pose Search databases and Chooser route

Visible first-person body
  Source pose -> retarget -> FirstPersonBody AnimBP
    -> bounded spine correction -> visible chest/shoulders/arms/legs
    -> hidden neck chain + neck seal

Full-body debug
  Source pose -> generic retarget -> full Quinn shadow

Camera
  Capsule -> CameraRoot -> CameraVisualOffset -> FirstPersonCamera
    -> optional CameraModifier micro-motion -> final view

Evidence
  PIE probes -> selected animation/time + samples + FP/TP images
    -> visual review -> sanitized summary
```

## 1. Character and camera

The camera is deliberately independent of the animated head. The reference
hierarchy is `Capsule -> CameraRoot (26, 0, 76) -> CameraVisualOffset (0, 0, 0)
-> FirstPersonCamera`. It uses controller rotation, a plus or minus 80 degree
pitch limit, 90 degree FOV, and no head bob or camera lag.

The capsule, camera root, and visual offset are separate so a future camera
effect can be bounded and rolled back without changing the character's
animation source. In the accepted baseline, the visual offset is zero.

## 2. Two meshes, one pose

The hidden UEFN mannequin is the Motion Matching source. The visible Quinn mesh
reads that pose through a retarget path. The full-body shadow also reads the
source pose but keeps the head and neck for third-person debug.

The local first-person body hides the `neck_01` chain and keeps the chest,
shoulders, arms, waist, and legs. A neck seal remains attached to `spine_05`.
The first-person body has a bounded local spine correction; the full shadow does
not. This difference is intentional.

## 3. Motion Matching and Chooser route

The following route uses illustrative names:

```text
ABP_LocomotionExample
  -> Update_MotionMatching
    -> CHT_FirstPersonRangesExample
      -> Dense or Sparse Chooser branches
        -> Stop databases, including PSDB_FirstPersonStopExample
```

The Stop databases retain the original Run Stop entries but index only selected
time ranges for the two forward clips. The original GASP databases and clips
remain unchanged. The Dense and Sparse branches are duplicated into an isolated
Horror Chooser because UE 5.4 private nested objects cannot be shared across
packages in the required way.

The Horror Run route uses a separate Chooser family and its own Dense/Sparse
databases. A runtime binding repair copies the affected Walk/InAir/Sparse
subtrees into a correctly typed context. This is a structural fix, not an
animation edit.

## 4. Stop safety data flow

```text
Player releases forward input
  -> GASP selects a Stop pose
    -> selected animation + selected time
      -> database sampling range check
        -> FP/TP capture at actual seconds_since_release
          -> human review for interior clipping and transition quality
```

The database range check is necessary but not sufficient. A selected sample can
be valid while the blend, pelvis offset, or spine accumulation still produces an
unsafe image. The reference evidence therefore keeps both numeric selection
data and reviewed images.

UE 5.4 maps a time to a sample with `RoundToInt(SchemaSampleRate * Time)`. At
30 Hz, the selected sample and the continuous playback time are not the same
thing. The evidence records both and does not claim that playback stops exactly
at the nominal range boundary.

## 5. Horror forward locomotion

The forward domain has two loops and four starts. The route is isolated from
the legacy directional locomotion so the project can test a horror style
without claiming that every direction has been restyled.

The reference forward-domain speeds are 350 cm/s for Horror Jog and 500 cm/s
for Horror Sprint. Outside the forward cone, the legacy GASP direction rules
remain at 500 and 700 cm/s. This split is visible in the evidence and is a known
limitation, not a hidden behavior.

UE 5.4 GASP does not provide the 5.5 Sprint animation set. The compatibility
path keeps GASP's gait selection at Run and changes `MaxWalkSpeed` while sprint
is requested. The character returns control to GASP `UpdateMovement` on release.

## 6. Camera micro-motion

The micro-motion is a removable `CameraModifier` layered after the base camera.
It adds only a bounded Pitch/Roll oscillation. It has no position, Yaw, FOV, or
head-bone component. Off, Low, and Standard are runtime modes; Low is the
default. The total vector is clamped to 0.40 degrees and fades out at high
look-down angles.

## 7. Evidence architecture

The reference test pipeline records:

- run id, map, engine version, and project revision;
- gait, speed, input state, and camera pitch;
- selected animation, selected time, database, and mirror flag;
- actual `seconds_since_release`;
- first-person and third-person image paths;
- logs, capture integrity, and visual review decisions.

Failed runs and failed capture attempts are retained. A pass is not inferred
from the absence of an error. Images are reviewed by a human, and the review is
bound to the run.

## 8. Project-specific dependencies

The examples in these guides use aliases such as `BP_FirstPersonExample`,
`ABP_LocomotionExample`, `ABP_FirstPersonBodyExample`,
`ABP_RuntimeExample`, `PSDB_FirstPersonStopExample`, and the Horror Chooser family. These
are illustrative identifiers for equivalent assets in a local project.

The test map, capture probe, editor helper, and packaged-build diagnostic are
also project-specific. A reader must recreate equivalent assets and checks.

## 9. Public repository boundary

The repository supplies documentation, the [offline viewer](tools/stop-review/README.md),
the release checker, tests, and example data. It does not contain the reference
project, GASP content, derived assets, raw evidence, or the optional HLA and
screenshot-triage tools.
