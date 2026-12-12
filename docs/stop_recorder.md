# Install and use GASP Stop Recorder 0.1

[简体中文](stop_recorder.zh-CN.md) · [Stock sample acceptance](recorder_install_acceptance.md) · [Telemetry and supported graphs](recorder_validation.md)

## Before you start

- Use Windows and Unreal Engine **5.4.4**. Create a writable copy of Epic's Game Animation Sample for UE 5.4. Keep its default level and character for the first test.
- Install the Visual Studio 2022 **Game development with C++** workload, **MSVC v143 14.38** and **Windows SDK 10.0.22621**. The Build Tools edition with equivalent C++ components was tested. Install Python 3.11 with the Windows `py` launcher for CSV export and use a local browser for Stop Review.
- Extract the repository and open PowerShell in its root. Close the test editor before compiling. The standard Blueprint sample worked without a new C++ class, editing the project descriptor, generating a solution or manually enabling engine plugins. The recorder descriptor declares **PoseSearch, BlendStack and Enhanced Input**.

## Quick Start

**1. Install and compile.** Run this block and enter the UE installation folder and the writable sample project's `.uproject` file. To switch plugin versions, move the old project plugin out first.

```powershell
$UE = Get-Item -LiteralPath (Read-Host "UE 5.4.4 install folder containing Engine").Trim('"')
$Project = Get-Item -LiteralPath (Read-Host "Test copy .uproject path").Trim('"')
$UBT = Join-Path $UE.FullName 'Engine\Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.exe'
$VersionFile = Join-Path $UE.FullName 'Engine\Build\Build.version'
if (!(Test-Path -LiteralPath $UBT -PathType Leaf) -or !(Test-Path -LiteralPath $VersionFile -PathType Leaf)) {
    throw "Use the Unreal Engine install folder that contains Engine."
}
$Version = Get-Content -Raw -LiteralPath $VersionFile | ConvertFrom-Json
if ("$($Version.MajorVersion).$($Version.MinorVersion).$($Version.PatchVersion)" -ne '5.4.4') {
    throw "This guide is validated with Unreal Engine 5.4.4."
}
if ($Project.Extension -ne '.uproject' -or $Project.PSIsContainer) {
    throw "Select the .uproject file in your writable test copy."
}
$Source = Get-Item -LiteralPath '.\Plugins\GASPStopRecorder' -ErrorAction Stop
$Descriptor = Join-Path $Source.FullName 'GASPStopRecorder.uplugin'
if (!(Test-Path -LiteralPath $Descriptor -PathType Leaf)) {
    throw "Open PowerShell in the extracted HorrorFirstPersonGASP folder."
}
$Plugins = Join-Path $Project.DirectoryName 'Plugins'
$Installed = Join-Path $Plugins 'GASPStopRecorder'
if (!(Test-Path -LiteralPath $Installed)) {
    New-Item -ItemType Directory -Path $Plugins -Force | Out-Null
    Copy-Item -LiteralPath $Source.FullName -Destination $Plugins -Recurse -ErrorAction Stop
} else {
    throw "A Recorder plugin already exists at $Installed. Identify its version before reusing or replacing it."
}
$BuildLog = Join-Path $Project.DirectoryName 'StopRecorder-Build.log'
& $UBT UnrealEditor Win64 Development "-Project=$($Project.FullName)" -gather -NoHotReloadFromIDE -NoEngineChanges -MaxParallelActions=3 -NoUBA "-Log=$BuildLog"
if ($LASTEXITCODE -ne 0) {
    throw "UnrealBuildTool exited with code $LASTEXITCODE. Read the first error in $BuildLog."
}
```

**2. Open and play.** Open that `.uproject`, load the sample's default level and start single-player **Play In Editor (PIE)**. Use **Play**, then focus the game viewport. Open the game console with the configured key (Tilde in stock GASP). If the key differs, see **Project Settings → Input → Console Keys**. Open **Window → Output Log** separately to monitor `LogStopRecorder`.

**3. Record two releases.** Enter `GSR.Start` in the game console and close it. On flat ground, hold **W** for about a second, release it and give the game at least two unpaused seconds. Repeat once. Stock GASP defaults to Run. Tap **Left Ctrl** once to toggle Walk before the second movement. Use the mouse in the game viewport to pitch down if desired. Enter `GSR.Stop` in the game console and wait for the **Saved** messages.

**4. Find and convert.** Open the test project's `Saved/GASPStopRecorder/Sessions`. The **Started** log gives the run folder, and **Saved** gives each file. The folder itself contains `T0001.json`, `T0002.json`, etc. Use the same PowerShell session as in step 1 and paste that folder when prompted.

```powershell
$Saved = Join-Path $Project.DirectoryName 'Saved\GASPStopRecorder\Sessions'
Get-ChildItem -LiteralPath $Saved -Directory | Sort-Object CreationTime -Descending | Select-Object Name, FullName
$Run = (Read-Host "Paste the run folder that contains T0001.json").Trim('"')
py -3.11 .\tools\stop_recorder.py "$Run" -o "$Run\review.csv"
if ($LASTEXITCODE -ne 0) { throw "Read the converter error above and retry." }
Start-Process -FilePath (Resolve-Path -LiteralPath '.\tools\stop-review\GASP-Stop-Review.html').Path
```

**5. Inspect in Stop Review.** Choose **Open CSV** in the local page and pick `review.csv` in the run folder. Select a sequence and click a trial ID. Switch **Time axis** between **Playback** and **After release**. The default row uses the release frame, so the release axis reads 0.000 s. Try a later frame for a different elapsed time. See the [viewer guide](../tools/stop-review/README.md).

## Choose a reviewed frame

List the recorded frames and enter one of those numeric frame IDs when exporting to a new file.

```powershell
py -3.11 .\tools\stop_recorder.py "$Run" --frames T0001
$Frame = [long](Read-Host "Enter a listed frame number")
py -3.11 .\tools\stop_recorder.py "$Run" -o "$Run\review-selected.csv" --pick "T0001=$Frame"
```

The seven-column CSV keeps the legacy name `selected_time_s` for **actual playback seconds from `players[0].time_s`**. The search timestamp stays in `search.time_s` within raw JSON and the private `.sources.json` mapping. See [the field mapping and measured case](recorder_time_semantics.md). Repeat `--pick` for other trials. Only append `:clip` after confirming the first clipping frame, or `:clear` after visually reviewing the entire intended window. The converter rejects clear for an interrupted window. Keep real JSON and source mappings private.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Plugin fails to load | Confirm the editor uses 5.4.4, and look for `Plugins/GASPStopRecorder/GASPStopRecorder.uplugin` directly inside the project plugin folder. Build with the editor closed. In **Edit → Plugins**, check the recorder and its three declared engine dependencies. |
| Compile fails | Read the first UnrealBuildTool error and `StopRecorder-Build.log` beside the project. Check the MSVC and SDK versions above. If the toolchain was just installed, reopen PowerShell. Retry the same build block once the cause is addressed. A source C++ project generally uses its own editor target instead of `UnrealEditor`. This guide tested the standard content-only target. |
| GSR command unknown, or “Start in a game world” | Enter it in the focused PIE game console. The editor Output Log command box may target the editor world. If the game console also reports an unknown command, check that the module built and the plugin is enabled, then restart. |
| No trial JSON | Check for **Started** and **Saved** in the log. Hold forward long enough to sample it, release and let two seconds of game time elapse. `GSR.Snapshot` can save recent samples and confirm the recorder is active. The converter skips snapshots. |
| No Axis2D sample | Stock GASP uses `/Game/Input/IA_Move.IA_Move`. A custom project needs an active Enhanced Input Axis2D action with positive Y for forward. Use the Content Browser's **Copy Reference** and take the object path inside the quotes. For example, `GSR.Start Sessions 0.5 2 /Game/Input/IA_Move.IA_Move`. |
| Database or animation blank | Check `motion_status`, `search` and `players` in JSON. A release can have playback with an empty search state. If there is no supported current player, CSV playback stays blank. The recorder supports one main-graph Motion Matching node with ungrouped sequence playback. |
| CSV import fails | Select the generated `review.csv`, keeping the seven headers and UTF-8 encoding. The run folder must contain complete or partial trial JSON files. Use a fresh output filename each time and keep below 2,500 trials per CSV. |
| All results show unknown | This is the initial state before visual review. Telemetry alone cannot determine clipping. Keep the label unknown when evidence is insufficient. |

## End an editor session

After `GSR.Stop` reports saves, end PIE and then close the editor normally.
An earlier Profiler-triggered editor exit with active PIE crashed. The follow-up
found no evidence of a Recorder defect and normal PIE exit and recording-stop
regression passed. The full cause is unknown. Profiler-driven exit and runtime
DLL hot unload remain outside validation.
See [installation acceptance](recorder_install_acceptance.md).

## Disable or uninstall

Stop recording and wait for saves. In **Edit → Plugins**, disable GASP Stop Recorder and restart, or close UE and move `Plugins/GASPStopRecorder` out of the project. If the project descriptor contains an explicit recorder entry, remove that entry when uninstalling. Test by reopening the same level and entering PIE. Recordings stay under `Saved/GASPStopRecorder`. Keep your data before cleaning a test project.

To try the conversion without Unreal, use the [synthetic example](../examples/stop-recorder-synthetic/README.md).
