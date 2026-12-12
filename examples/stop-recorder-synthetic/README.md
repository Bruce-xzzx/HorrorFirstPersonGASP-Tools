# Synthetic Recorder run

[简体中文](README.zh-CN.md)

Both JSON files were written by hand. They contain invented times, sequences, identifiers and movement. No Unreal project is required. From the repository root with Python 3.11:

Run each export to a fresh path outside the repository and keep its matching source map local.

```powershell
py -3.11 .\tools\stop_recorder.py .\examples\stop-recorder-synthetic -o ..\synthetic-review.csv
py -3.11 .\tools\stop_recorder.py .\examples\stop-recorder-synthetic --frames T0001
py -3.11 .\tools\stop_recorder.py .\examples\stop-recorder-synthetic -o ..\synthetic-picked.csv --pick T0001=102 --pick T0002=202
```

Open the local [Stop Review HTML](../../tools/stop-review/GASP-Stop-Review.html) and import `synthetic-review.csv`. In T0001 the raw selected search time is 0.40 s at release, while actual playback reads 0.55 s. The viewer displays 0.550 s for Playback and 0.000 s for After release. Later the front player switches to Synthetic Idle. In T0002 select **(Missing sequence)** to see blank release-frame playback and camera pitch. Import `synthetic-picked.csv` to see the later 0.250 s release offsets and recovered playback data. Both trials remain unknown. Delete the exported CSV and `.sources.json` or select fresh names before repeating the commands.
