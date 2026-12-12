# GASP Stop Review

[简体中文](README.zh-CN.md)

When you release forward input, does your first-person camera sometimes see the inside of your character? Use this offline viewer to find the stop trials you want to replay. It groups your **manual observations** by animation, batch and playback time.

## Try the example

Start **Try Guided Demo** for the synthetic T04/T08 walkthrough. It can be
replayed and leaves your CSV and trial selection in place.

1. Save [GASP-Stop-Review.html](GASP-Stop-Review.html) via GitHub’s **Download raw file** and open the saved file in a modern browser. The file contains all source code and example data. No server, package manager or Unreal installation is required.
2. Choose `Demo_Stop_Right`, then batch A. Three trials have a clipping annotation. Select T04 in the trial log or click the matching red dot. If dots overlap, click the numbered group to cycle through them. The animation is at **0.910 s**, while **0.350 s** have elapsed since the input was released. Change **Time axis** to **After release** to find the same observation in gameplay footage. The highlighted trial stays selected.
3. Switch to batch B. There are zero confirmed clips **and one unknown** for this sequence. The sampled times also differ, so this is insufficient evidence that a change fixed the problem.
4. Select `Demo_Stop_Left` to see a trial without a timestamp. It remains in the counts and table. Click a numbered dot repeatedly to visit overlapping records.

All 24 example rows are fictional. The scale stays fixed across batches for one sequence and time axis. No game assets, runtime captures or plug-ins are included.

## Compare two trials

Select a dot or trial ID, then choose **Add to comparison** in the detail card.
Select a second trial and add it. T04 and T08 have the same release time and
camera pitch, while their playback times differ by **0.640 s**. Δ is the absolute
difference and stays blank when either measurement is missing. The result
column shows manual labels. Use **Clear comparison** to start another pair.

The gold line and label follow the selected trial’s recorded time. A numbered
dot can represent several times, so its center can differ from the gold line.
Missing values on the current axis have no line.

## Record your own trials

Download the [blank template](template.csv) or edit a copy of the [synthetic sample](example.csv). Open the resulting CSV with **Open CSV**. Everything runs locally. Reloading restores the demo. Keep your input file separately.

| Column | Meaning |
| --- | --- |
| batch | Study or build ID. Required. |
| trial | Unique stop ID within the batch. Required. |
| sequence | Active animation at the reviewed frame. Leave empty if unavailable. |
| selected_time_s | Actual animation playback seconds in that sequence. Recorder exports take this from the front player, `players[0].time_s`. Requires a sequence name. |
| release_elapsed_s | Seconds from release of forward input to the reviewed frame. |
| pitch_deg | Camera pitch in degrees, from −90 to 90. |
| result | Required lowercase label. Use clip, clear or unknown. |

Use one row per stop and a consistent review window. Label **clip** when the body interior is visible. For this outcome record the first confirmed bad frame. Label **clear** when you reviewed the window and saw no intrusion. Label **unknown** when coverage or the view cannot support a conclusion. For clear and unknown rows use a consistent reference frame if possible. Leave unmeasured fields blank. Document your frame policy alongside your study.

Use UTF-8 CSV with the seven headers above. Maximum 2 MiB and 2,500 trials. Fields are limited to 128 UTF-16 code units. Both time fields accept 0 to 86,400 seconds. Invalid files leave the previous dataset visible.

### Importing from Recorder

Stop Recorder exports one row per stop. The legacy CSV name `selected_time_s`
holds actual front-player playback, while the search timestamp
`search.time_s` stays in raw JSON and the local source mapping. A different
frame pick replaces the observation of that trial in the next export.
Compare across sequence filters by pinning the first trial before changing the
sequence. See the [field mapping](../../docs/recorder_time_semantics.md).

### When timing is incomplete

If the entire file lacks playback times but contains release times, the tool opens on **After release**. Switch axes manually at any time. Missing values appear as dashes. A row without a value for the current axis still counts and stays in the log. Zero is a measured value. Displayed seconds are rounded to milliseconds, with extra precision for positive sub-millisecond times.

Use a stable anonymized sequence ID for each distinct animation. A database name or an AnimBP class cannot identify the active sequence. If you only have input and camera samples, leave both sequence and playback blank. For example, this **synthetic** row has a reference sample 0.250 s after release and insufficient visual coverage.

```csv
batch,trial,sequence,selected_time_s,release_elapsed_s,pitch_deg,result
Test,F01,,,0.250,-75,unknown
```

## Interpretation

A group of red dots is a reason to review footage. A single frame may be part of a blend. Playback can continue past the last indexed pose. Confirm actual search selections and transitions separately before changing a Pose Search database. The viewer cannot detect clipping, infer a causal asset, choose exclusion windows, read .utrace files or change your UE project. The outcome filter affects only the table. Selecting a dot clears that filter and opens the matching page. Choose a trial ID in the log to select it without clearing the filter.

## Contributing

To report a problem, share a minimal synthetic CSV, expected behavior, actual behavior and browser version. Remove private paths, names and game data. No footage is needed for a parser issue.

Developers can run `node --test tests.cjs smoke.cjs` with Node.js 18 or later. The tests extract scripts from the shipped HTML. They cover parsing and simulated UI behavior. For optional Chrome tests, see [Testing](../../TESTING.md).
