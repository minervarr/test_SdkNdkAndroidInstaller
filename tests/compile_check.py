"""Compile the core and both front ends in memory (writes nothing into src_)."""
import pathlib
import sys

src, tools = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
for base, name in ((src, "android_sdk_core.py"), (tools, "android_sdk_gui.py"), (tools, "android_sdk_setup.py")):
    compile((base / name).read_text(), name, "exec")
    print("compiled", name)
print("compile ok")
