# Independent installation acceptance

Windows, installed UE 5.4.4 (35576357), VS 2022 Build Tools with MSVC 14.38.33145 and Windows SDK 10.0.22621.0, Python 3.11 and Chrome 158. The test used a writable copy of the local official GASP 5.4 project with only the original project descriptor, Config and Content. It began with no project binaries or intermediates, no recorder artifacts and no previous validation module. The installed engine and shared derived data cache were already available. Pose Search logged cache hits.

| Check | Result |
| --- | --- |
| Original English build instructions | Source copied into the prescribed folder. UnrealBuildTool compiled and linked against the installed engine. The Blueprint-only project remained content-only in source. UBT generated temporary target files in Intermediate. |
| Project descriptor, IDE files, engine dependencies | The descriptor was byte-identical to the stock descriptor during the successful run. No solution regeneration, manual plugin enablement, added C++ source or AnimBP wiring. The descriptor declares PoseSearch, BlendStack and Enhanced Input. |
| Default sample differences | Default third-person sample pawn and camera instead of the Plan A first-person child. The stock input action fits the default recorder path. The recorder reads player 0, an ACharacter and the main animation graph. It contains no Plan A asset path. |
| Commands and input | Used an offscreen harness to send the documented game console commands and key events through the actual PIE player controller. The harness used engine Python only to automate the run. No Python Editor plugin or harness is required for interactive recording. |
| Stock Run, then Walk | One recording session produced two complete windows. The normal view Run was 0° with 500 cm/s peak and the down-view Walk was −42.5° with 200 cm/s peak. Both settled at 0 cm/s. The stock pawn confirmed the two gaits. |
| Telemetry | Across the two windows, 146 of 147 frames exposed search state. At the Walk release the recorder and sample AnimBP database were both empty, while front playback remained measurable. A deliberate missing-action session registered 57 missing input samples and zero releases. A snapshot retained null input. |
| Disable and remove | Both tests reopened the same stock map and possessed the stock pawn. An explicit project disable entry prevented mounting. After moving out the recorder and restoring the stock descriptor, the engine again reached PIE. Both returned “Command not recognized” for `GSR.Start`. Existing captures remained on disk. |
| Failure diagnostics | A deliberately invalid UBT target returned a nonzero exit and a target-rules error in the selected log. During the first unattended attempt, the CSV profiler's console dispatcher selected the editor world and `GSR.Start` rejected it. A Profiler-triggered editor exit occurred while PIE was active, and this first attempt crashed during editor shutdown. The log is retained privately. The corrected run ended PIE before quitting and did not reproduce the crash. Cause of the shutdown fault was not established. |
| CSV and viewer | After `GSR.Stop`, the converter exported both stock trials as unknown. Offline Chrome loaded the unmodified Stop Review from the fixed commit. Both trials, playback and after-release axes agreed with CSV. The synthetic exercise also passed with the default and explicitly picked frames. |

## Shutdown investigation follow-up

The earlier crash occurred when CSV Profiler requested editor exit while PIE
was active. The follow-up found no evidence of a Recorder defect. The full
root cause is unknown. Normal PIE exit and recording-stop regression passed
with the same Recorder source. Profiler-driven automatic exit and runtime
DLL hot unload remain outside the validation scope.

## Measured time

- Copy and clean plugin build took **41.49 s**, with **41.26 s** reported by UnrealBuildTool.
- The successful editor launch reached PIE in **26.26 s**. Conversion of the two-trial run completed **43.63 s** after that launch, including in-game waits and `GSR.Stop`.
- Observed wall time from copying the plugin through the first usable one-trial CSV was **165.86 s**. The complete two-trial CSV after stopping was ready at **172.13 s**. These totals include the failed test dispatch and time preparing its replacement. The original copy/build plus the successful launch-to-export segment total about **85 s**. This is a sum of measured segments. Acquiring GASP, copying the stock project and installing the toolchain were outside the timing window.

This is a local stock-sample installation test. The earlier [verification report](recorder_validation.md) covers the Plan A comparison and a Development package. This round used PIE and did not rebuild the package.
