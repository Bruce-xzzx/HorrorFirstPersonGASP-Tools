# HorrorFirstPersonGASP v0.4.0-alpha.1

**First public pre-release · Source only**

This candidate integrates **GASP Stop Recorder 0.1.0** with **Stop Review 0.3.0-rc.2**. Capture a forward release in UE5, export raw JSON, choose one frame per trial and convert to CSV, then use the offline viewer to compare playback and time since release.

- The stock GASP 5.4 installation and PIE workflow were verified on Windows with UE **5.4.4** and a local C++ toolchain. The tested stock setup required no AnimBP wiring. A separate Plan A run verified Win64 Development on the same engine version.
- Recorder JSON distinguishes `search.time_s` from actual front-player playback at `players[0].time_s`. CSV `selected_time_s` carries the latter. Missing telemetry stays blank and visual labels remain manual.
- The converter rejects duplicate JSON fields, including nested player times. It stages the CSV and mapping, then uses exclusive creation and cleans up files from a failed write.
- The single-file viewer retains the two clocks, exact-time indicator, Guided Demo and two-trial comparison. The synthetic JSON exercise works without Unreal.
- Normal PIE exit and recording-stop regression passed in the separate shutdown investigation. The original crash occurred during a Profiler-triggered editor exit while PIE was active. Full root cause remains unknown, and the investigation found no evidence of a Recorder defect. Profiler-driven exit and runtime DLL unload are outside this verification.

### Downloads

- **A** · Complete source, including both tools, docs, tests and synthetic exercises.
- **B** · Recorder plugin source for a local C++ build on Windows with UE 5.4.4.
- **C** · Offline Stop Review HTML, blank CSV template and synthetic example.

Each ZIP includes usage notes, its inventory and SHA-256 checksums. Original project material is MIT-licensed.
