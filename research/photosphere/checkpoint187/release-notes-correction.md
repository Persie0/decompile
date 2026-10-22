# Verified0.8.0 release notes correction

Public workflow6d78ea4bcc6217b0320d9272f5f2ea388613f906, run39766592418, passed. It checked out immutable private docs47ff8006 with the required private-token fallback, checked source830a8efc plus APK8,113,716bytes/SHA256a3ec1bf82db49c7b3629794782f7ec436e327932bb94954a9827fb41882f531b, updated only release-note wording from the corrected validation report, and verified the asset and source target stayed unchanged. A subsequent independent API read confirms the notes explicitly say the old raw logs were checked but not retained and future copies use ignore-checked.txt. No product code or test gate changed; no artifact upload action exists.

App feature branches both point to docs47ff8006, a child of successful evidencea45b69fd whose sole parent is tested source830a8efc. Its eight changed files are Markdown/validation JSON only. App main remainscbab4377 and decompile main remains62d9b5cc, with both PRs kept open/unmerged.
