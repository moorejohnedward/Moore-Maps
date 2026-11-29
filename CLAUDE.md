# Working on Moore Maps

Moore Maps turns any picture into a military-style topographic training map (Python, Tkinter, built into `MooreMaps.exe` with PyInstaller). This repo is **public**: anything committed here can be read by anyone.

Security rules for every change (Claude reads these first; same rules as kht-checkin, 11/29/2026):
- Never put a key, token, password, phone number or personal email in code, tests, logs, commits or chat. A key that was ever pasted into a chat counts as leaked: revoke it and make a new one. Every push is scanned (`.github/workflows/secret-scan.yml`).
- Pictures people open are untrusted. Open them only with Pillow, keep Pillow's decompression-bomb limit on, and never pass a file name or picture text to a shell.
- No `eval`, `exec`, `pickle`, `yaml.load` or `shell=True`. `subprocess` only with a list of arguments.
- The updater (`mooremaps/updater.py`) installs a release only when its `MooreMaps.exe.sha256` is present and matches. Never make that check optional. `tests/updater_test.py` must show `errors: []`.
- New packages: check the package on pypi.org first (real project, known maintainer, recent release: AI tools invent package names), pin it in `requirements.txt`, and let Dependabot keep it current.
- `.claude/settings.json` blocks reading key files, force pushes, `--no-verify` and `sudo`. Don't work around a blocked action; ask John.

Working rules:
- Every version gets a `CHANGELOG.md` line and a `DEVLOG.md` entry (oldest first, new entries at the end).
