# Reproducibility Matrix

## Recorder and offline integration scope

| Path | Evidence and boundary |
| --- | --- |
| Standalone Stop Review | Chrome opened the rc.2 HTML alone and verified the guide and manual comparison. |
| Recorder JSON to CSV to viewer | Python 3.11 and offline Chrome verified the two synthetic handoff trials. Search time and playback time stayed separate. |
| Standard GASP 5.4 installation | Prior Windows UE 5.4.4 source build and PIE run in the official sample. The stock setup required no AnimBP wiring. [Stock-sample acceptance](recorder_install_acceptance.md) |
| Editor shutdown | A Profiler-triggered editor exit with active PIE crashed. Full cause unknown. No evidence of a Recorder defect surfaced. Normal PIE exit and recording-stop regression passed. Profiler auto-exit and runtime DLL hot unload remain out of scope. |
| Win64 Development | Prior separate Plan A run on UE 5.4.4. See [Recorder validation](recorder_validation.md). No new UE run during release integration. |
| Open verification | Other engine versions, multi-node or complex AnimBPs, long-duration stability, and independent Forward Stop safety acceptance remain unverified. |

This matrix separates recorded reference evidence from public, step-by-step
reproduction. It is a scope statement, not a quality score.

## Status legend

| Status | Meaning |
| --- | --- |
| A | Recorded in the private production reference project. Not re-run during this release task. |
| B | Actually verified in an independent test project. |
| C | Concrete manual steps exist, but the workflow has not been reproduced in a clean project. |
| D | Design description or concept only. |
| E | Not reproducible here because of third-party asset licensing, missing test environment, or unavailable evidence. |

**The R0 first-person camera, visible moving body and basic inputs have B evidence
in one licensed UE 5.4.4 sample copy.** The A rows retain the scope of the
private reference project. R0 used the sample mannequin.

Plan A, B and C refer to workflows, independently of evidence grades A–E.
The execution status and full protocol are in
[CLEAN_PROJECT_REPRO_PLAN.md](CLEAN_PROJECT_REPRO_PLAN.md).

## Independent Plan A checkpoint (reviewed 2026-11-28)

| Check | Evidence from the UE 5.4.4 sample copy | Outcome |
| --- | --- | --- |
| Player possession and displacement before the fix (2026-10-29) | PIE logged the local PlayerController and the same first-person pawn at both positions. Horizontal displacement between observations was 138.65 cm, including 111.49 cm along X. The arm read 225 cm. | Historical runtime observation. Gait and release timing were not measured for this displacement. |
| Saved camera presets (2026-10-30) | The package save log identifies the original first-person Blueprint. The same editor session read back zero arm length and zero socket offset in Far, Close and Aim. | Asset save and class-default readback confirmed. |
| First PIE after the camera fix | The first-person pawn was possessed and the arm stayed at zero. The inherited animation contract failed on the historical duplicate character. Its AnimBP had empty character and movement references. | Camera fix confirmed. The initial moving-body trial failed. |
| Corrected character and reload | The actual sample child had valid animation references. PlayerController 0's final view equaled the transformed capsule-local eye on 2,699 consecutive frames and 1,069 more after closing and reopening the editor. | B for this pawn, map and camera configuration. |
| Visible-body and input route | 218 first-person captures cover the final run. Slow yaw reached about ±60°, upward pitch +35.1° and downward pitch −76.5°. Local-body geometry excludes head and neck surfaces. Forward gait peaks were 200 cm/s for Walk and 500 cm/s for Run. | B for the sampled first-person body, movement directions and release to rest. User acceptance is pending. |

## Matrix

| Capability | Status | Evidence and prerequisites | Limits |
| --- | --- | --- | --- |
| R0 sample pawn possession, zero-length camera and persistence | B | Two fresh PIE processes used the map's game mode and player start. The active camera and controller saw the intended (26, 0, 76) cm eye. | UE 5.4.4 sample child, one map, 90° FOV. |
| R0 first-person body while looking down and turning | B | The local sample mesh uses the stock skeleton and AnimBP. The reviewed first-person frames show the feet, animated limbs and exterior shoulders at the lower edge during some stops. | One local mannequin. The local body's shadow lacks a head. Multiplayer body presentation and human comfort remain untested. |
| R0 Walk, Run, directional movement and basic stopping | B | Logged W/S/A/D and W+A/W+D input, displacement, gait, foot motion and velocity returning to zero on release. | Flat sample route with input delivered to the local player. Dedicated Sprint, Stop selection safety and horror styling require separate evidence. |
| R0 Win64 Development startup and first-person smoke test | B | The archived build loaded the default map and possessed the configured pawn. Eight game-viewport images from a real-time run show the scene and the moving local body. The sampled forward speed reached 266.67 cm/s and returned to zero after release. | One machine, offscreen rendering, injected in-game input. The first fixed-timestep run had incomplete visuals. Full packaged direction coverage and desktop mouse input remain untested. |
| True First Person camera and visible body | A | Recorded private first-person batch: 57 checks, 1,142 samples, 90 images. Requires GASP, the project character, retarget, body mesh, and test map. | One character, skeleton, body, map, and camera setup. |
| Bounded first-person chest/spine correction | A | Recorded chest-correction audit: 463 files audited, 6 persisted checks, 0 errors/warnings. Requires the same skeleton and body AnimBP. | Captured poses, not every continuous frame. Local axes must be rechecked on another skeleton. |
| Forward Stop diagnosis and safe ranges | A | Recorded 36-trial acceptance: 1,116 FP and 144 TP images, 0 confirmed target clipping. Requires derived Stop databases and an isolated Chooser route. | Not a proof for every continuous frame, character, or camera angle. |
| Horror forward Jog/Sprint and Start/Loop | A | Recorded final batch: 60 checks, 5,990 samples, 1,260 images; five-batch regression: 277 checks, 11,616 samples, 1,630 images. Requires derived loops, Starts, databases, and Choosers. | Forward domain only; legacy directions keep different speeds and style. |
| Camera micro-motion Off/Low/Standard | A | Recorded 63 checks; maximum combined angle about 0.35125 degrees in the Stop batch. Requires the camera modifier and player component. | Technical validation only; comfort and motion sickness were not validated. |
| Packaged Chooser type-binding repair | A | Recorded 363 checks; packaged Dense and Sparse runs passed 33 checks each. Requires a cooked build and the project-specific Chooser. | One cooked package and project; not a universal Blueprint recipe. |
| Clean-room reproduction from public documentation | C | R0 verified the minimum camera, mannequin body and input route in an existing licensed sample copy, including a fresh editor process and a packaged smoke test. | Rebuilding the full published workflow from instructions alone, including its separate retargeted body and Stop matrix, still requires an independent run. |
| Comfort and motion-sickness acceptance | C | The camera tutorial defines a manual test protocol. | No human comfort result is recorded. Low is a subjective preference. |
| Complete OS-level packaged mouse-flow acceptance | D | No complete OS-level mouse protocol is documented. The packaged test covered the recorded in-game checks. | The test did not operate the OS mouse or window focus. |
| Public UE sample project or installer | E | No public Unreal project, Blueprint, map, or installer is included. | GASP and derived assets cannot be redistributed here. |
| GASP and derived asset redistribution | E | The proposed MIT scope awaits owner confirmation. | GASP, modified animations, Pose Search databases, Choosers, Blueprints, meshes, skeletons, maps, screenshots, logs, and packaged builds are excluded. |
| Public screenshots or raw evidence | E | Raw evidence is retained privately. | Privacy, provenance, and asset-license review are incomplete. |
| Full directional horror locomotion style | D | The forward domain is documented; other directions use the legacy route. | Side, diagonal, and backward horror styling were not implemented. |
| Final female character | D | The reference character is not a final female character. | Not implemented or validated. |
| Overlay, breathing, panic, and flashlight animation layers | D | The project describes the boundary but does not implement these layers. | No evidence for these layers. |
| Vault, climb, crouch, and aim | D | These are listed as future or out-of-scope behavior. | Not implemented or validated. |
| HLA-assisted screening | D | An optional integration note exists. | HLA thresholds are uncalibrated; F1/F2/F3 remain unfixed in the recorded state. HLA cannot replace visual acceptance. |
| Stable 120 FPS | D | The uncapped median was about 93.6 FPS. | Stable 120 FPS was not demonstrated. |
| Token or cost savings | D | No measured model-token or cost comparison exists. | Fewer images do not automatically mean a proportional token reduction. |

## Repository tooling

The A–E grades cover Unreal behavior. The repository tools have separate tests.

| Tooling | Verification | Boundary |
| --- | --- | --- |
| [Stop Review](../tools/stop-review/README.md) | Offline CSV and browser tests, including [partial UE telemetry](reproducibility.md). | Manual labels only. No automated pose or visibility verdict. |
| `tools/check_release.py` | Standard-library checks for required files, forbidden extensions, paths, secrets, links, and manifest hashes. | A guardrail, not a legal or privacy review. |
| Unit tests | `python -m unittest discover -s tests -v` | Tests the checker, not Unreal behavior. |
| Other examples | Synthetic JSON in `examples/` | Documentation inputs. Use the viewer’s separate CSV template for imports. |

## How to use the matrix

- Use A to understand what the private reference project recorded.
- Use B for the specific independent run and coverage listed on that row.
- Use C to plan a manual reproduction and record new evidence.
- Use D to identify design-only or future work.
- Use E to identify work blocked by assets, licensing, or missing evidence.
- Do not upgrade a status without a new test batch, date, scope, and evidence
  record.

See [TUTORIALS.md](TUTORIALS.md), [evidence.md](evidence.md), and
[../KNOWN_LIMITATIONS.md](../KNOWN_LIMITATIONS.md).
