# Stop Recorder 0.1 · UE 5.4.4

[English setup](stop_recorder.md) · [中文接入](stop_recorder.zh-CN.md) · [Converter](../tools/stop_recorder.py)

## Choice of integration

The target is one local Character, the main mesh AnimInstance and one Motion Matching node. **A** is implemented. The other rows are design assessments for this engine build. No Epic assets, editor harnesses, compiled modules or captures are distributed.

| Route | Installation and asset changes | Data and timing | PIE, packaging, cost and upkeep |
| --- | --- | --- | --- |
| A · Runtime C++ plugin | Copy, compile, enable and use console commands. No sample asset edits. Requires a compiler even for Blueprint projects. | At world tick end read the current search state, player clocks and view. Skip parallel evaluation. | Tested in PIE and Development. Reads the graph on each sampled tick. Ship source only. Recheck public node layout and tick order after engine changes. |
| B · Blueprint library and Actor Component | Compile the module, add a component to a test child and configure input. A library alone has no tick. | Easy access to movement. A normal component tick can precede animation and camera updates. Still needs graph access. | Runtime-capable. Small component overhead. Maintaining tick prerequisites and the Blueprint API adds work. Distribute source and wiring instructions. |
| C · Existing Post Selection callback | Modify a local AnimBP copy and preserve the sample function's behavior. Requires animation graph experience. | Precise selection point. The new player may start later in the same update. A worker thread must hand off plain data safely. | Can cook with the graph. Small callback cost. Instructions must track sample revisions. Keep modified Blueprints private. |
| D · Component plus minimal AnimBP wiring | Add a component and forward node data from a test AnimBP. More steps, useful with several nodes. | Explicit node identity. Requires safe transfer from animation update and a separate post-tick read for playback and view. | Potentially usable in both targets. Extra synchronization and two interfaces to maintain. Ship code and instructions only. |
| E · Editor helper | Install editor code to inspect graphs or assist setup. No asset edits needed for inspection. | Helpful for validation. Editor polling alone misses game timing. | Editor only. Separate maintenance and editor API churn. Kept outside the runtime distribution. |

Epic's [5.4 sample guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-animation-sample-project-in-unreal-engine?application_version=5.4) describes `Update_MotionMatching_PostSelection` and the selected database. See also [Motion Matching in 5.4](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine?application_version=5.4).

The installed 5.4.4 source provides the implementation details. In PoseSearch's `AnimNode_MotionMatching.cpp`, state update precedes the callback, blend request and player update. `MotionMatchingAnimNodeLibrary.cpp` exposes the selected database, asset and time from the current search result. In `AnimNode_BlendStack.cpp` the front player has its own accumulated time. `LevelTick.cpp` updates the camera before broadcasting `OnWorldTickEnd`.

## Sampling contract

- While active, read local player 0 once per unpaused full game tick on the game thread. Check the graph update counter, find a unique main-graph node, convert a short-lived `FAnimNodeReference` and require an ungrouped tick matching both front asset and the player’s clock storage. Never carry a node pointer to another frame or worker. A different mesh, linked graph, multiple nodes, grouped tick or deferred update may leave motion unavailable.
- `forward` and `right` are the effective Enhanced Input Axis2D Y and X. Arm at Y ≥ 0.2 and release at Y ≤ 0.1. Reversal counts as leaving forward, lateral movement alone does not. A release is a candidate even if the character keeps moving. Missing input and pause disarm. Sub-frame taps may be missed. No physical keyboard timestamp is claimed.
- Each run gets a GUID. Each release gets a separate window. A time-based ring holds recent history. Re-entry shares immutable frame values across overlapping windows. A worker serializes JSON to a temporary file and renames it. Module exit drains pending jobs. The stop command can return before writing finishes.
- Limits are 2,048 history frames, 4,096 samples per window, 16 concurrent windows per world and 16 pending writes. Monitor the stop counters and write errors. History can be shorter just after start. Complete windows include the first sampled tick at or beyond the post duration. Pauses skip frames. A pawn change flushes open windows and resets history. An early stop or PIE exit can yield a short window.

## Reading gsr/1

| Field | Meaning |
| --- | --- |
| `run`, `trial`, `engine`, `action`, `pre_s`, `post_s` | Session, integer trial number, engine build, action object path and window settings. Snapshots lack a trial and anchor. |
| `release_frame`, `end_reason`, `frames[]` | Engine frame at release, completion status and samples. End reasons include complete, stopped, pawn_changed, sample_limit and snapshot. |
| `frame`, `monotonic_s`, `game_s`, `delta_s` | Global engine frame, monotonic sample time, world time and actual world tick delta. Time dilation affects world time. The monotonic origin is arbitrary. |
| `release_trial`, `since_release_s` | Event ID on that tick, otherwise null. Signed world time relative to this window's own release. Overlapping windows can contain other releases. |
| `velocity_cm_s`, `accel_cm_s2`, `mode`, `custom_mode` | World XYZ velocity and CharacterMovement's current input acceleration, not a derivative of velocity. Numeric movement mode plus custom mode when applicable. |
| `camera_cm`, `pitch_deg`, `yaw_deg`, `roll_deg` | Player view location and rotation in world space when viewing the possessed character. No renderer, VR late-update or pixel measurement. |
| `motion_status`, `search` | Status and nullable search state. `database`, `asset`, `time_s`, `pose_index`, `jumped`, `mirrored`. A jump indicates a newly adopted pose. Continuing state can carry the previous playback clock. Pose index is meaningful only with its database revision. |
| `players[]` | Ordered stack of player asset paths and accumulated times. First is the newest player. Entries can include stored poses with missing data. Only sequence clocks are emitted in seconds. Normalized BlendSpace time is omitted. |

Missing data is null or an empty player list. A player may still exist when the search state is absent. Multiple sources can contribute to one displayed pose. Player order gives neither final weights nor the final body pose after blending, IK and other graph operations. Bone transforms, camera-to-bone offsets, root offset and final pose are outside this version.

## Independent verification · 2026-12-12

UE 5.4.4 build 35576357, one Windows machine, one licensed Plan A copy with the existing first-person child, map and mannequin. Offscreen game input commands exercised the real controller. The private validation harness is separate from the recorder. No screenshots, trace capture or automatic visual verdicts were used.

- Two PIE processes, separated by a successful save of the test child and editor exit, produced **15 settled forward stops** (7 Walk, 8 Run). Hold schedules were 15, 25 and 40 frames at a 30 FPS cap. Actual pitch was 0° or −63.75°. Peak speeds reached 200 and 500 cm/s respectively. Every window ended at zero speed. Gait was read from the pawn because Ctrl toggled it.
- Across these windows and one idle snapshot, **1,130 of 1,132** distinct sampled frames had a search state. Two release frames had null database in both the AnimBP and the recorder. The front player still existed. Those two playback samples lack the separate clock check.
- On the 1,130 comparable frames, AnimBP `CurrentSelectedDatabase`, the Pose Search index asset and the ungrouped sync tick's source and time matched. All 29 jumps matched indexed pose times. Continuing times matched the previous sync clock. Time tolerance was 0.000001 s. Camera manager location and pitch, pawn velocity and world delta also matched on comparable frames. This checks consistency within UE using separate reads. It cannot establish which surface was visible. One release jumped at 0.666667 s with the new sequence already playing at 0.699771 s.
- A separate 310-frame check covered A/D, W+A/W+D, short taps, repeated key-up, re-entry, reversal, pause and 8 FPS. Six windows, up to three overlapping, and no extra release for lateral-only input or the paused key-up. The low-rate release had a 0.125 s delta. An unavailable action yielded 34 missing samples and zero trials. Exiting PIE during a window retained a partial file marked stopped.
- With the validation module removed, a clean plugin copy on an existing warm project took 9.6 s to install and build, about 50 s total to the first saved trial. The initial QA script failed on an unsupported Python vector method. Its corrected version read components directly.
- Initial packaging stopped before cook because the project editor target receipt was missing. Building both targets resolved it. Win64 Development cook reported zero errors and warnings. The staged executable possessed the expected pawn, wrote eight complete windows with 600 observed frames, and exited with code 0. Each run reached rest about 0.267 s after release and reversed around 1.3 s. The independent animation probe ran only in PIE.
- Chrome 158, offline, opened the real trial exports including explicit frame choices, early termination and both packaged sessions. Counts, aliases and both clocks matched the CSV. All labels remained unknown. No paired views or new 36-trial safety acceptance.

## Measured cost

One packaged process, 800×450, real-time 30 FPS cap. After warm-up the UE CSV profiler measured four 501-frame blocks in off/on/on/off order, each with the same four forward and reverse input cycles. Off means loaded but idle. The profiler was enabled for both conditions. The recorder itself does not start profiling.

| Metric | Off | On |
| --- | ---: | ---: |
| Mean frame time | 33.373 ms | 33.370 ms |
| 95th percentile frame time | 33.977 ms | 34.010 ms |
| Mean game thread time | 1.722 ms | 1.773 ms |
| Process physical memory change by block | +9.80 / +8.97 MiB | +6.22 / −29.59 MiB |
| Process virtual memory change by block | +10.04 / +9.12 MiB | +1.82 / −29.57 MiB |

The game thread mean rose about 0.05 ms. The two sampler means were 12.8 and 13.1 µs per tick, with a peak of 399.5 µs. This local timer excludes worker serialization. Peak history was 15 frames with one active window and no drops. Eight raw files totaled 568,427 bytes in 33.44 s of enabled time, about **71 kB per trial or 1.02 MB/min** at this cadence. Higher frame rates, denser stops and longer windows increase output. The frame cap, allocator and engine activity limit comparisons. Process memory includes the whole game. No long-duration leak or uncapped performance claim is supported.
