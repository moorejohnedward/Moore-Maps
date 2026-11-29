"""Updater safety test: an update is installed only when its SHA-256 fingerprint is present and matches.
Runs offline (the network calls are replaced with fakes). Usage: python tests/updater_test.py"""
import hashlib
import io
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mooremaps import updater  # noqa: E402

errors = []
GOOD = b"MZ pretend new MooreMaps.exe"


class Resp(io.BytesIO):
    headers = {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def fake_release(with_sha: bool):
    assets = [{"name": updater.EXE_ASSET, "browser_download_url": "https://x/exe", "size": len(GOOD)}]
    if with_sha:
        assets.append({"name": updater.SHA_ASSET, "browser_download_url": "https://x/sha"})
    return {"tag_name": "v999.0.0", "assets": assets, "body": "", "html_url": "https://x"}


def run_check(with_sha):
    updater._get = lambda url, timeout=20: Resp(json.dumps(fake_release(with_sha)).encode())
    return updater.check(quiet=True)


# 1) A release with no fingerprint is never offered.
if run_check(False) is not None:
    errors.append("offered an update that has no .sha256 fingerprint")
info = run_check(True)
if info is None:
    errors.append("did not offer a normal update that has a fingerprint")


def run_install(sha_text):
    d = tempfile.mkdtemp()
    exe = os.path.join(d, "MooreMaps.exe")
    with open(exe, "wb") as f:
        f.write(b"MZ old")
    updater.is_frozen = lambda: True
    updater.current_exe = lambda: exe
    started = []
    updater.subprocess.Popen = lambda *a, **k: started.append(a)

    def get(url, timeout=20):
        return Resp(GOOD if url.endswith("/exe") else sha_text)

    updater._get = get
    try:
        updater.download_and_install(info)
        ok = True
    except IOError:
        ok = False
    with open(exe, "rb") as f:
        now = f.read()
    return ok, now, os.path.exists(exe + ".new")


good_sha = hashlib.sha256(GOOD).hexdigest().encode() + b"  MooreMaps.exe\n"
for label, sha in [("empty fingerprint", b""), ("wrong fingerprint", b"0" * 64), ("short fingerprint", b"abc123")]:
    ok, now, leftover = run_install(sha)
    if ok or now != b"MZ old" or leftover:
        errors.append(f"{label}: update was installed or left a file behind")

if info is not None:
    ok, now, leftover = run_install(good_sha)
    if not ok or now != GOOD:
        errors.append("a correct fingerprint did not install the update")

print("errors:", errors)
sys.exit(1 if errors else 0)
