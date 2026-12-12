# Security and Privacy

This repository should not contain credentials, access tokens, private keys,
machine names, user names, absolute local paths, or production logs.

The release checker looks for common indicators, but it is not a substitute for
human review. Before publishing:

1. Run `python tools/check_release.py`.
2. Inspect every added file, including images and JSON.
3. Confirm that no screenshot or log exposes a private path, account, token, or
   third-party asset.
4. Keep uncertain material private. Review all branches, tags, messages,
   historical files and author/committer metadata separately. Deleting a file
   in a later commit leaves the original in Git history.

Report a suspected leak privately to the repository owner. Do not open a public
issue containing the sensitive content.
