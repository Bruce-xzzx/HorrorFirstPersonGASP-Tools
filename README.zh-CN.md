# HorrorFirstPersonGASP

[English](README.md) · **简体中文** · **v0.4.0-alpha.1**

在 UE5 中松开前进键后，第一人称镜头有时会短暂看到角色身体内部。用 Recorder 记录急停，通过两条时间轴定位相应帧，再对照试次和原始画面做人工复核。工具无法自动检测或修复穿模。

我是一名高中生，正在开发 UE5 第一人称恐怖游戏。在**私有游戏工程累计做过 149 次急停诊断试验**之后，我开始把排查方法整理成工具和指南。开发中使用 AI 辅助编程、测试与技术分析。下方演示使用合成数据。

**UE5 → Stop Recorder → JSON → CSV → Stop Review → 人工复核**

**[在线体验](https://bruce-xzzx.github.io/HorrorFirstPersonGASP-Tools/)** · [下载 Stop Review](tools/stop-review/GASP-Stop-Review.html) · [试用合成 JSON](examples/stop-recorder-synthetic/README.zh-CN.md) · [安装 Recorder](docs/stop_recorder.zh-CN.md) · [教程](docs/TUTORIALS.md)

![Stop Review 合成演示，使用动画播放和松键后两条时间轴对照 T04 和 T08。](docs/media/stop-review-demo.gif)

合成示例中的 T04 和 T08 都在**松键后 0.350 秒**观测，相机俯仰角均为 **−80°**。两次的动画播放位置分别是 **0.910 秒**和 **1.550 秒**，相差 **0.640 秒**，人工标签也不同。这些读数帮助定位值得回看的帧，穿模原因仍需结合画面判断。

## 快速开始

| 你已有 | 从这里开始 |
| --- | --- |
| 浏览器 | 打开[在线体验](https://bruce-xzzx.github.io/HorrorFirstPersonGASP-Tools/)，点击**体验引导演示**。CSV 在浏览器本地处理。离线使用时，在 [独立 HTML](tools/stop-review/GASP-Stop-Review.html) 页面选择 **Download raw file**，再打开下载的文件。若界面为英文，可点击右上角的 **中文**。 |
| Python 3.11 和浏览器 | [将两条合成 JSON 转成七列 CSV](examples/stop-recorder-synthetic/README.zh-CN.md)，然后在查看器选择**打开 CSV…**。 |
| Windows、UE 5.4.4 和 C++ 工具链 | 在可写的官方 GASP 5.4 样例副本中[从源码编译 Recorder 0.1](docs/stop_recorder.zh-CN.md)。已验证的标准样例无需给 AnimBP 接线。采集后将 JSON 转成 CSV，结合录像人工复核。 |

## 两条时间轴，每次急停一条观察记录

- **搜索命中时间**记录在原始 JSON 的 `search.time_s` 中，来源映射留在本地供诊断。
- **动画播放**读取混合栈首播放器实际时间 `players[0].time_s`。七列 CSV 沿用 `selected_time_s` 存放这个值。
- **松键后**是所选帧距松键经过的游戏时间。Stop Review 保留缺失测量和 `unknown`，支持双试次对比。 [字段说明](docs/recorder_time_semantics.md) · [查看器指南](tools/stop-review/README.zh-CN.md)

## 已验证范围

| 路径 | 验证范围 |
| --- | --- |
| Recorder 安装与 PIE | Windows、UE **5.4.4**、官方标准 GASP 5.4。使用 Visual Studio C++ 工具链编译，已实测的标准样例无需 AnimBP 接线。 [安装验收](docs/recorder_install_acceptance.md) |
| Recorder Win64 Development | 在独立 Plan A 工程、UE **5.4.4** 下验证过。安装时需本地编译。 [Recorder 验证](docs/recorder_validation.md) |
| Stop Review | Windows Chrome 本地离线运行单个 HTML，支持双时间轴、精确时间指示线与双试次对比。 [测试覆盖](TESTING.md) |

采集范围为主动画图中的单个 Motion Matching 节点与非分组序列播放器。多节点、复杂 AnimBP、长时间稳定性、独立 Forward Stop 安全完整验收及运行时 DLL 热卸载仍待验证。CSV Profiler 触发编辑器退出时发生的崩溃，完整根因仍未知，调查未发现指向 Recorder 缺陷的证据，正常退出 PIE 和停止录制回归已通过，异常退出情形未获全面验证。 [已知限制](KNOWN_LIMITATIONS.md) · [复现矩阵](docs/REPRODUCIBILITY_MATRIX.md)

## 反馈与许可

提交[问题](.github/ISSUE_TEMPLATE/bug_report.md)时，请附浏览器或引擎版本、复现步骤和最小合成样例。改进想法可用[功能建议模板](.github/ISSUE_TEMPLATE/feature_request.md)。 [贡献指南](CONTRIBUTING.md)

项目原创内容采用 [MIT 许可证](LICENSE)，版权署名为 © 2026 Bruce-xzzx。 [文件范围](ASSET_LICENSES.md) · [第三方声明](THIRD_PARTY_NOTICES.md)
