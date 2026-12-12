# Troubleshooting

## The character walks in place while stationary

Check the Chooser context type in a packaged build. The editor may resolve a
property dynamically even when the declared class does not match the actual
AnimBP. In the reference case, the cooked build declared
`ABP_SandboxCharacter` while the actual instance was `ABP_RuntimeExample`.

Verify the `EvaluateChooser` input type and its Self connection. Then test the
cooked build, not only PIE.

## The packaged build opens but the floor or body is missing

Keep the failed run. Check the loaded map, possessed pawn, active camera and
a real gameplay capture. Compare after warm-up in the same archive. Change one
of time step, capture window and streaming settings at a time. In the independent
sample multiple settings changed together, so the successful repeat could
not isolate the cause. See [evidence](evidence.md).

## Forward Stop clips only sometimes

Do not test only a settled screenshot. Record the selected animation, selected
time, database, release phase, speed, and camera pitch. Repeat the same trial
several times. The reference failure was probabilistic and depended on the
selected pose and blend.

## The first Pose Search run fails

The reference project saw a transient empty database reference on the first
asynchronous index load. A warmed rerun passed. Keep the failed run as evidence;
do not delete the log or relax the assertion. If the failure persists after a
warm cache, investigate the database and index path.

## The camera view is wrong in screenshots

UE 5.4 AutomationLibrary can capture the first active level viewport instead of
the PIE player view. Use the PIE PlayerController capture path and verify that
first-person and third-person images are not the same view. Keep a copy that
cannot be overwritten by a later write.

## The filename time does not match the image

The filename is a request label. Use the recorded `seconds_since_release` and
the capture integrity data. A screenshot request can read back on the next
rendered frame.

## The body looks different in first person and third person

The reference first-person body has a bounded spine correction and hides the
neck chain. The full shadow keeps the head and neck and uses the generic
retarget. A visible difference is expected. Compare the same source pose before
assuming a bug.

## The chest correction makes the body stiff

A hard lock is not the same as a bounded additive correction. The rejected hard
lock produced a stiff upper body. Use a bounded local rotation and check the
local axis on your skeleton.

## Sprint uses the wrong animations

UE 5.4 GASP returns Run for a Sprint request. The reference compatibility path
changes `MaxWalkSpeed` but keeps the GASP Run animation selection. If you want a
separate Sprint animation set, that is a different implementation and needs its
own data and regression.

## The camera micro-motion is too strong

Start with Off. Compare Low and Standard on the same route and speed. Do not
increase the total angle limit without re-running the Stop and direction
matrices. The reference did not validate comfort.

## A screenshot or log cannot be published

Exclude it. Do not add it to the repository just because the file extension
looks harmless. Check for private paths, account names, tokens, third-party
assets, and restricted animation content. Review the [asset boundaries](../ASSET_LICENSES.md).
