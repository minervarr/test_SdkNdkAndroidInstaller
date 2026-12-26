"""Offline command-line checks: --help of both programs (no download, no GTK window)."""
import pathlib
import subprocess
import sys

src = pathlib.Path(sys.argv[2])  # tools/ of test_ (argv[1] = core, unused here)
for name, word in (("android_sdk_setup.py", "--ndk"), ("android_sdk_gui.py", "--self-test")):
    r = subprocess.run([sys.executable, "-B", str(src / name), "--help"], capture_output=True, text=True, timeout=60)
    print("$", name, "--help ->", r.returncode)
    assert r.returncode == 0 and "usage:" in r.stdout and word in r.stdout, r
print("cli ok")
