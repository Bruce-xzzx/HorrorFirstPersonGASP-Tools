# Contributing to HorrorFirstPersonGASP

English and Chinese reports are welcome. Choose [Bug report](.github/ISSUE_TEMPLATE/bug_report.md)
or [Feature request](.github/ISSUE_TEMPLATE/feature_request.md) in **Issues → New issue**.
Report potential leaks [privately](SECURITY.md).

## Good first contributions

- Reduce a CSV problem to a synthetic example and add a regression test.
- Check the same trial in both languages or improve a narrow-screen interaction.
- Clarify a tutorial step. State the UE build, which steps you ran, and what remains unknown.

## Pull requests

1. Keep changes focused and explain how to reproduce the original problem.
2. Keep Stop Review self-contained. Update the English and Chinese help together.
   Retain missing values and distinguish manual results from automated checks.
3. Follow [Testing](TESTING.md). Run the relevant tests, regenerate the manifest after
   intentional edits, and review the diff including new files.
4. Submit only material you have permission to share. Exclude Epic assets, derived
   data, Blueprints, builds, private captures, logs, machine paths and credentials.
   Use a public-safe Git identity and check both author and committer metadata.

Describe attribution and licensing for contributed work. The candidate’s MIT scope
awaits owner confirmation. See [asset boundaries](ASSET_LICENSES.md).
