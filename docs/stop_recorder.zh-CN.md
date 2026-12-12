# 安装与使用 GASP Stop Recorder 0.1

[English](stop_recorder.md) · [标准样例验收](recorder_install_acceptance.md) · [遥测范围](recorder_validation.md)

## 准备工作

- 使用 Windows 和虚幻引擎 **5.4.4**。把 Epic 提供的 UE 5.4 Game Animation Sample 复制到可写位置，初次测试使用默认地图和角色。
- 在 Visual Studio 2022 安装 **使用 C++ 的游戏开发**工作负载、**MSVC v143 14.38** 和 **Windows SDK 10.0.22621**。本次实测用的是安装了等效 C++ 组件的 Build Tools。导出 CSV 需要 Python 3.11 和 Windows 的 `py` 启动器，Stop Review 用浏览器本地打开。
- 解压仓库，在根目录打开 PowerShell。编译前关闭测试编辑器。标准蓝图样例可直接安装，无需新增 C++ 类、修改项目描述文件、生成解决方案或手动启用引擎插件。插件描述文件声明了 **PoseSearch、BlendStack 和 Enhanced Input**。

## 快速开始

**1. 安装和编译。** 复制执行下面的代码，按提示输入 UE 安装目录和测试副本的 `.uproject` 路径。更换插件版本前，先移走工程里的旧插件目录。

```powershell
$UE = Get-Item -LiteralPath (Read-Host "输入包含 Engine 的 UE 5.4.4 安装目录").Trim('"')
$Project = Get-Item -LiteralPath (Read-Host "输入测试副本的 .uproject 路径").Trim('"')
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
    throw "工程中已存在 Recorder：$Installed。请先确认其版本，再决定复用或更换。"
}
$BuildLog = Join-Path $Project.DirectoryName 'StopRecorder-Build.log'
& $UBT UnrealEditor Win64 Development "-Project=$($Project.FullName)" -gather -NoHotReloadFromIDE -NoEngineChanges -MaxParallelActions=3 -NoUBA "-Log=$BuildLog"
if ($LASTEXITCODE -ne 0) {
    throw "UnrealBuildTool exited with code $LASTEXITCODE. Read the first error in $BuildLog."
}
```

**2. 进入 PIE。** 打开该 `.uproject`，进入样例默认地图，启动单人 **Play**，让游戏视口获得焦点。按样例的游戏控制台键（默认配置为 Tilde）。键位不一致时看**项目设置 → 输入 → 控制台按键**。可另开**窗口 → 输出日志**查看 `LogStopRecorder`。

**3. 录制两次急停。** 在游戏控制台输入 `GSR.Start`，关闭控制台。在平地按住 **W** 约一秒并松开，等至少两秒游戏时间，再做一次。标准样例初始为 Run，第二次前轻按一次**左 Ctrl** 可切换到 Walk，需要低头时在游戏视口移动鼠标。回到游戏控制台输入 `GSR.Stop`，等待出现 **Saved**。

**4. 找到并转换记录。** 进入测试工程的 `Saved/GASPStopRecorder/Sessions`。日志 **Started** 给出运行目录，**Saved** 给出试次文件。选择直接包含 `T0001.json` 等文件的那一级目录。在第 1 步的 PowerShell 窗口里运行下面的命令。

```powershell
$Saved = Join-Path $Project.DirectoryName 'Saved\GASPStopRecorder\Sessions'
Get-ChildItem -LiteralPath $Saved -Directory | Sort-Object CreationTime -Descending | Select-Object Name, FullName
$Run = (Read-Host "粘贴含 T0001.json 的运行目录").Trim('"')
py -3.11 .\tools\stop_recorder.py "$Run" -o "$Run\review.csv"
if ($LASTEXITCODE -ne 0) { throw "Read the converter error above and retry." }
Start-Process -FilePath (Resolve-Path -LiteralPath '.\tools\stop-review\GASP-Stop-Review.html').Path
```

**5. 在 Stop Review 复核。** 页面本地打开后点击“打开 CSV”，选中刚生成的 `review.csv`。选择动画，再点试次编号，切换“动画播放”和“松键后”时间轴。默认使用松键帧，松键后为 0.000 秒。要看后续时刻，请另选帧。[查看器说明](../tools/stop-review/README.zh-CN.md)

## 选择实际复核帧

先列出帧号，然后使用其中一个真实帧号导出到新文件。

```powershell
py -3.11 .\tools\stop_recorder.py "$Run" --frames T0001
$Frame = [long](Read-Host "输入列表中的帧号")
py -3.11 .\tools\stop_recorder.py "$Run" -o "$Run\review-selected.csv" --pick "T0001=$Frame"
```

CSV 保留七列。旧列名 `selected_time_s` 存放 **`players[0].time_s` 的实际动画播放秒数**。搜索时间保存在原始 JSON 和私有 `.sources.json` 的 `search.time_s` 中。可重复使用 `--pick` 选择其他试次。若确实在某帧看到穿模，可在首次确认的帧后追加 `:clip`。完整看完目标范围且未见异常，才用 `:clear`。中途结束的窗口不能在转换器里标为 clear。证据不足时保留 unknown。真实 JSON 与来源映射请留在本地。[字段对照与实测案例](recorder_time_semantics.md)

## 排错

| 现象 | 检查项 |
| --- | --- |
| 插件无法加载 | 确认编辑器版本为 5.4.4，检查工程里是否直接存在 `Plugins/GASPStopRecorder/GASPStopRecorder.uplugin`。关闭编辑器后编译，在“编辑 → 插件”检查记录器及三个引擎依赖。 |
| 编译失败 | 在工程根目录打开 `StopRecorder-Build.log`，找第一条 UnrealBuildTool 错误，核对 MSVC 和 SDK。刚装好工具链时重开 PowerShell，解决错误后可重新执行编译命令。已有 C++ 工程通常要用自己的编辑器目标名，本教程实测的是纯内容样例。 |
| 找不到 GSR，或提示 “Start in a game world” | 聚焦 PIE 游戏视口，从游戏控制台输入。编辑器输出日志的命令框可能把命令发到编辑器世界。游戏控制台也报未知命令时，检查是否编译成功、插件是否启用，然后重启。 |
| 未生成试次 JSON | 检查日志的 **Started** 和 **Saved**。按住前进够长，松开后等两秒游戏时间。可用 `GSR.Snapshot` 确认有帧在采样，转换器会跳过快照。 |
| 找不到 Axis2D 输入 | 标准 GASP 使用 `/Game/Input/IA_Move.IA_Move`。自定义工程要使用已激活、Y 正方向表示前进的 Enhanced Input Axis2D 动作。在内容浏览器用“复制引用”，取引号内的对象路径。示例命令为 `GSR.Start Sessions 0.5 2 /Game/Input/IA_Move.IA_Move`。 |
| 数据库或动画缺失 | 检查 JSON 的 `motion_status`、`search` 和 `players`。松键时可能缺少搜索状态但仍有播放值。取不到当前播放器时，CSV 播放时间留空。支持范围为主图中一个运动匹配节点及未分组的序列播放。 |
| CSV 导入失败 | 选择生成的 `review.csv`，保留七列和 UTF-8 编码。运行目录须含试次 JSON，完整或中途结束的试次均可导出。输出文件名应为新的，每份 CSV 最多 2,500 行试次。 |
| 全部显示 unknown | 尚未人工复核时这是预期结果。遥测无法判断有没有穿模，证据不够时继续保留 unknown。 |

## 结束编辑器会话

`GSR.Stop` 完成保存后先退出 PIE，再正常关闭编辑器。此前 CSV Profiler 在 PIE 活动期间触发编辑器退出，关闭时发生崩溃。专项调查未发现证据表明崩溃由 Recorder 缺陷引起，完整根因仍未知。正常退出 PIE 和停止录制回归已通过。Profiler 自动退出和运行时 DLL 热卸载不在本次验证范围。[安装验收](recorder_install_acceptance.md)

## 禁用与卸载

停止录制并等写盘。可以在“编辑 → 插件”禁用 GASP Stop Recorder 后重启，也可以关闭 UE，把 `Plugins/GASPStopRecorder` 移出工程。彻底移除时，如果项目描述文件显式列出了记录器，一并删掉对应条目。重开同一地图并进入 PIE 检查。需要保留的记录在 `Saved/GASPStopRecorder`，清理测试工程前请先备份。

没有安装 UE 也可以试用[合成示例](../examples/stop-recorder-synthetic/README.zh-CN.md)。
