# HorrorFirstPersonGASP

**English** · [简体中文](README.zh-CN.md) · **v0.4.0-alpha.1**

When you release forward input in UE5, the first-person camera can briefly see the inside of the character’s body. Record the stop, locate the relevant frame on two time axes, and compare trials during manual review. Clipping labels come from a person reviewing footage. The tools cannot detect or repair clipping automatically.

I’m a high school student building a first-person horror game in UE5. After **149 stop-diagnosis trials in my private game project**, I started turning the review process into tools and guides. I use AI to assist with programming, testing and technical analysis. The demo below uses synthetic data.

**UE5 → Stop Recorder → JSON → CSV → Stop Review → Manual review**

**[Try Online Demo](https://bruce-xzzx.github.io/HorrorFirstPersonGASP-Tools/)** · [Download Stop Review](tools/stop-review/GASP-Stop-Review.html) · [Try synthetic JSON](examples/stop-recorder-synthetic/README.md) · [Install Recorder](docs/stop_recorder.md) · [Guides](docs/TUTORIALS.md)

![Synthetic demo comparing T04 and T08 on the playback and release axes in Stop Review.](docs/media/stop-review-demo.gif)

In the synthetic demo, T04 and T08 were both observed **0.350 s after release**, at **−80°** camera pitch. Playback is **0.910 s** versus **1.550 s**, a **0.640 s** difference. The manual labels differ too. These observations help choose frames to review. A time difference alone cannot establish a cause.

## Quick Start

| You have | Start here |
| --- | --- |
| A browser | Open the [online demo](https://bruce-xzzx.github.io/HorrorFirstPersonGASP-Tools/) and choose **Try Guided Demo**. CSV files are processed in your browser. For offline use, save the [standalone HTML](tools/stop-review/GASP-Stop-Review.html) via **Download raw file** and open it locally. |
| Python 3.11 and a browser | [Convert the two synthetic JSON trials](examples/stop-recorder-synthetic/README.md) and import the resulting seven-column CSV using **Open CSV…**. |
| Windows, UE 5.4.4 and a C++ toolchain | [Build Recorder 0.1 from source](docs/stop_recorder.md) in a writable copy of the official GASP 5.4 sample. The verified stock setup required no AnimBP wiring. Record a stop, convert the JSON, and review footage and CSV together. |

## Two clocks and one observation per stop

- **Search time** is recorded as `search.time_s` in raw JSON. Retain it in the local source mapping for diagnosis.
- **Playback** is the actual front-player time, `players[0].time_s`. The seven-column CSV stores it under the legacy name `selected_time_s`.
- **After release** is elapsed game time for the selected frame. Stop Review keeps missing measurements and `unknown` results visible, and lets you compare two trials without mixing their clocks. [Field mapping](docs/recorder_time_semantics.md) · [Stop Review guide](tools/stop-review/README.md)

## Verified compatibility

| Path | Scope |
| --- | --- |
| Recorder installation and PIE | Windows, UE **5.4.4**, official stock GASP 5.4. Source build with Visual Studio C++ tools, with no AnimBP wiring in the tested stock setup. [Installation acceptance](docs/recorder_install_acceptance.md) |
| Recorder Win64 Development | Verified in the separate Plan A build on UE **5.4.4**. Compile locally. [Recorder validation](docs/recorder_validation.md) |
| Stop Review | Offline single-file HTML tested in Chrome on Windows, with two time axes, an exact-time indicator, and two-trial comparison. [Test coverage](TESTING.md) |

Recorder support is scoped to one main-graph Motion Matching node with ungrouped sequence playback. Multiple nodes, complex AnimBPs, long sessions, complete independent Forward Stop safety and runtime DLL hot unload remain outside validated coverage. The crash during a Profiler-triggered editor exit has an unknown root cause. The investigation found no evidence of a Recorder defect, and the normal PIE exit and recording-stop regression passed. Abnormal exit paths remain outside that result. [Known limitations](KNOWN_LIMITATIONS.md) · [Reproduction matrix](docs/REPRODUCIBILITY_MATRIX.md)

## Contributing and license

For a [bug report](.github/ISSUE_TEMPLATE/bug_report.md), include the engine or browser version, reproduction steps and a minimal synthetic fixture. Use the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md) for enhancements. [Contribution guide](CONTRIBUTING.md)

The original project materials are released under the [MIT License](LICENSE), © 2026 Bruce-xzzx. [File scope](ASSET_LICENSES.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
