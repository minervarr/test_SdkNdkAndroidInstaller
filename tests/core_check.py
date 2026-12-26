"""Offline checks of the core (android_sdk_core.py): synthetic manifest, no network."""
import pathlib
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, sys.argv[1])
import android_sdk_core as core  # noqa: E402

XML = """<r>
<remotePackage path="ndk;30.0.1"><archives><archive><host-os>linux</host-os><complete>
<size>10</size><checksum type="sha1">aa</checksum><url>android-ndk-r30-linux.zip</url></complete></archive></archives></remotePackage>
<remotePackage path="ndk;31.0.1"><archives><archive><host-os>linux</host-os><complete>
<size>10</size><checksum type="sha1">bb</checksum><url>android-ndk-r31-beta1-linux.zip</url></complete></archive></archives></remotePackage>
<remotePackage path="platforms;android-36"><archives><archive><host-os>linux</host-os><complete>
<size>5</size><checksum type="sha1">cc</checksum><url>p36.zip</url></complete></archive></archives></remotePackage>
<remotePackage path="ndk;29.0.1" obsolete="true"><archives><archive><complete>
<size>1</size><checksum type="sha1">dd</checksum><url>x.zip</url></complete></archive></archives></remotePackage>
</r>"""
pkgs = core.load_archives(ET.fromstring(XML))
assert set(pkgs) == {"ndk;30.0.1", "ndk;31.0.1", "platforms;android-36"}, pkgs
assert core.resolve(pkgs, "ndk;", "latest").version == "30.0.1"      # beta skipped
assert core.resolve(pkgs, "ndk;", "r30").sha1 == "aa"
assert core.resolve(pkgs, "platforms;", "36").version == "android-36"
assert core.resolve(pkgs, "ndk;", "none") is None
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    f = d / "f"
    f.write_bytes(b"abc")
    assert core.sha1_file(f) == "a9993e364706816aba3e25717850c26c9cd0d89d"
    env = core.write_env(d, "30.0.1")
    assert "ANDROID_NDK_HOME" in env.read_text()
print("core ok")
