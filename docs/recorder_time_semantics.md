# Search time and playback time in Stop Recorder 0.1

[Setup](stop_recorder.md) · [中文接入](stop_recorder.zh-CN.md) · [Synthetic exercise](../examples/stop-recorder-synthetic/README.md)

| Concept | Recorder JSON | Conversion and Stop Review |
| --- | --- | --- |
| Selected Database | `frames[].search.database` | Retained in raw JSON and the selected frame's private sidecar. |
| Selected Sequence | `frames[].search.asset` | Retained in JSON and sidecar. CSV `sequence` is the front player's asset alias. |
| Selected Time | `frames[].search.time_s` | A sequence time of the active search state. On `jumped: true`, it refers to the newly adopted pose. A continuing state can carry the preceding playback position. |
| Actual Playback Time | `frames[].players[0].time_s` | The front (newest) sequence player's accumulated time at the end of world tick. This populates the legacy CSV column `selected_time_s` and Stop Review's **Playback** axis. Missing playback stays blank. |
| Release time | `release_frame` and the release sample's `game_s` and `monotonic_s` | Release is the first effective Y ≤ 0.1 sample after arming at Y ≥ 0.2. The raw file holds the absolute anchors. The sidecar includes the release frame, selected frame, selected sample monotonic time and raw file hash. |
| Seconds Since Release | `frames[].since_release_s` | Signed world-game-time difference from the release frame. The selected frame is on or after release. Its value populates `release_elapsed_s` and the **After release** axis. |
| Pose Index | `frames[].search.pose_index` | Search-index row in a particular database revision. Visible in JSON and sidecar. |
| Blend Sources | `frames[].players[]` | Each accessible player has an asset and, when available, its own sequence clock. This ordered list lacks final weights, downstream IK and the displayed pose. |

The CSV retains the seven-column format. `pitch_deg` comes from the chosen frame. `result` defaults to `unknown`.

## The 0.666667 s and 0.699771 s example

In an earlier UE 5.4.4 Plan A run, a forward-release frame adopted a Run Stop pose with `jumped: true`. The recorder read a search time of **0.666667 s** and the same sequence's front player at **0.699771 s**. The frame also had an older Start source in the blend stack. The difference is **about 33.10 ms** and the measured world delta was **about 33.33 ms**. A separate Plan A test reproduced these rounded times. For that comparison, the pose index resolved to the same sequence and indexed time through the database, and the animation sync tick record agreed with the front player's asset and clock.

In 5.4.4, Motion Matching updates its search state and invokes the sample's Post Selection callback during the node update. That callback precedes the new blend request and the player update. The recorder itself reads both fields on the game thread at **end of world tick**. The stored search value describes the selected pose, while the blend-stack player can already have advanced. The observed difference is consistent with elapsed playback between selection and the later sample. Delta, play rate, sync and transitions may all affect the magnitude. The old source establishes that blending was present. End-of-tick data alone cannot isolate how much each factor contributed. This case establishes neither a universal one-frame delay nor an engine defect.

In the fresh stock-sample test, the Walk release had a null search state and a valid player time of about **1.016931 s**. Stop Review showed playback on that row. The independently read sample AnimBP database variable was null on the same frame. No search time was inferred.

Sources and code locations appear in the [UE 5.4.4 validation notes](recorder_validation.md). Epic documents the callback in the [UE 5.4 sample guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-animation-sample-project-in-unreal-engine?application_version=5.4).
