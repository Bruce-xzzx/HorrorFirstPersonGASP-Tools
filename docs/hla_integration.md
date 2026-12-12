# HLA Integration Notes

The Horror Locomotion Analyzer (HLA) is a separate tool. It is not copied into
this repository and is not a required dependency.

## What HLA can help with

- measuring applicable animation properties on exported data;
- comparing a candidate against a recorded baseline;
- highlighting suspect intervals for focused visual review;
- reducing the number of normal segments a human must inspect.

## What HLA cannot decide

- whether a first-person body is clipping;
- whether a pose is occluded by an arm, chest, or neck seal;
- whether the animation is stylistically appropriate;
- whether a Stop transition is formally accepted;
- whether a metric threshold is calibrated for a new character or asset set.

In the recorded state, HLA F1/F2/F3 issues remain unfixed and real-data
thresholds are uncalibrated. The workaround configuration is not proof that the
metrics are correct. HLA must not lower the visual acceptance standard or
trigger automatic animation edits.

## Optional integration contract

A future adapter should carry:

- run id and asset revision;
- selected animation and selected time;
- frame number and game time;
- action state and gait;
- camera pitch and test location;
- screenshot path and SHA-256;
- an explicit metadata status of complete, partial, or unknown.

If the HLA time range and the screenshot timestamp cannot be matched reliably,
mark the association unknown. Do not guess a screenshot from a nearby filename.

The adapter should be optional. The screenshot and visual-review workflow must
still run when HLA is absent.
