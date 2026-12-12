# 合成 Recorder 演示

[English](README.md)

两个 JSON 全部为手工构造的 **Synthetic** 样例，时间、动画名和移动数据都是虚构的。无需安装 UE。在仓库根目录用 Python 3.11 运行：

请把 CSV 和来源映射输出到仓库外的本地目录。

```powershell
py -3.11 .\tools\stop_recorder.py .\examples\stop-recorder-synthetic -o ..\synthetic-review.csv
py -3.11 .\tools\stop_recorder.py .\examples\stop-recorder-synthetic --frames T0001
py -3.11 .\tools\stop_recorder.py .\examples\stop-recorder-synthetic -o ..\synthetic-picked.csv --pick T0001=102 --pick T0002=202
```

在本地打开 [Stop Review HTML](../../tools/stop-review/GASP-Stop-Review.html) 并导入 `synthetic-review.csv`。T0001 的松键帧搜索时间是 0.40 秒，实际播放是 0.55 秒。查看器显示动画播放 0.550 秒、松键后 0.000 秒，后续帧切到虚构的待机动画。T0002 选“未记录动画”，可见松键帧的播放时间和镜头俯仰留空。导入 `synthetic-picked.csv` 后，两条试次都能查看松键后 0.250 秒的播放值。两次结果均为 unknown。重复运行时换个输出文件名。
