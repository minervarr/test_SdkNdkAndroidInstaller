"""Compile both programs in memory (writes nothing into src_)."""
import pathlib
import sys

src = pathlib.Path(sys.argv[1])
for name in ("android_sdk_gui.py", "android_sdk_setup.py"):
    compile((src / name).read_text(), name, "exec")
    print("compiled", name)
print("compile ok")
