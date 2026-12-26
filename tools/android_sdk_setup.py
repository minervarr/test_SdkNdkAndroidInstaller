#!/usr/bin/env python3
"""Install Android SDK components straight from Google's repository.

No AUR, no sdkmanager, no Java. Everything is resolved from Google's own
manifest (repository2-3.xml) and verified against the SHA-1 it publishes.

Usage:
    ./android_sdk_setup.py                 # cmdline-tools, platform-tools,
                                           # platforms;android-36, build-tools;36.0.0, NDK
    ./android_sdk_setup.py --list
    ./android_sdk_setup.py --api 37.2 --ndk r29
    ./android_sdk_setup.py --ndk none --build-tools none
"""

import argparse
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

# The core lives in the sibling repository src_AndroidSdkInstaller (or $SNI_SRC_DIR).
_SRC = Path(os.environ.get('SNI_SRC_DIR') or Path(__file__).resolve().parents[2] / 'src_AndroidSdkInstaller')
sys.path.insert(0, str(_SRC))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # installed package: core sits next to this file
from android_sdk_core import (Archive, DEFAULT_BUILD_TOOLS, DEFAULT_PLATFORM, DownloadError, MARKERS, MAX_JAVA, MIN_JAVA, RECOMMENDED_JAVA,  # noqa: E402
                              build_plan, download, family, fetch_manifest, human, install, is_installed,
                              java_details, load_archives, write_env)


def java_summary() -> None:
    """One-line status printed before anything is downloaded."""
    details = java_details()
    if details is None:
        print(f"java: not installed -> JDK {MIN_JAVA}+ required, JDK {RECOMMENDED_JAVA} recommended "
              f"(pacman -S jdk{RECOMMENDED_JAVA}-openjdk)")
        return
    exe, major = details
    ok = MIN_JAVA <= major <= MAX_JAVA
    print(f"java: {major or '?'} at {exe}{'' if ok else ' (unsupported, see the report at the end)'}")


def java_report() -> None:
    """sdkmanager/d8/apksigner are JAR wrappers; AGP 9.x requires JDK 17+."""
    print("\njava")
    details = java_details()
    if details is None:
        print(f"  not installed -> JDK {MIN_JAVA}+ required, JDK {RECOMMENDED_JAVA} recommended")
        print("  sdkmanager, avdmanager, d8 and apksigner are JAR wrappers and need a JDK.")
        print("  adb, aapt2, clang and ndk-build do not.")
        print(f"  install: pacman -S jdk{RECOMMENDED_JAVA}-openjdk")
        return

    exe, major = details
    ok = MIN_JAVA <= major <= MAX_JAVA
    print(f"  {exe} -> Java {major or '?'} ({'ok' if ok else 'unsupported'})")
    if not major:
        print("  could not parse the version; run `java -version` yourself")
    elif major < MIN_JAVA:
        print(f"  the Android Gradle plugin needs JDK {MIN_JAVA}+, so sdkmanager, d8 and apksigner fail.")
        print(f"  install: pacman -S jdk{RECOMMENDED_JAVA}-openjdk")
    elif major > MAX_JAVA:
        print(f"  Gradle runs on JVM {MIN_JAVA}-{MAX_JAVA}; Java {major} is past the supported range.")
        print(f"  AGP is only tested up to JDK {RECOMMENDED_JAVA}: pacman -S jdk{RECOMMENDED_JAVA}-openjdk")


def smoke_test(home: Path, ndk_version: str | None) -> None:
    checks: list[tuple[str, list[str]]] = []
    adb = home / "platform-tools" / "adb"
    if adb.exists():
        checks.append(("adb", [str(adb), "version"]))
    aapt2 = next(iter(sorted((home / "build-tools").glob("*/aapt2"), reverse=True)), None)
    if aapt2 and aapt2.exists():
        checks.append(("aapt2", [str(aapt2), "version"]))
    if ndk_version:
        prebuilt = home / "ndk" / ndk_version / "toolchains" / "llvm" / "prebuilt" / f"linux-{platform.machine().lower()}"
        clang = prebuilt / "bin" / "clang"
        if clang.exists():
            checks.append(("ndk clang", [str(clang), "--version"]))
    for label, cmd in checks:
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            first = (out.stdout or out.stderr).strip().splitlines()
            print(f"  {label:10} {first[0] if first else 'no output'}")
        except Exception as exc:  # noqa: BLE001 - smoke test must never abort the install
            print(f"  {label:10} FAILED: {exc}")


# --------------------------------------------------------------------------- #

def print_list(pkgs: dict[str, Archive]) -> None:
    for prefix, title in (
        ("cmdline-tools;", "command-line tools"),
        ("platform-tools", "platform-tools"),
        ("platforms;", "platforms"),
        ("build-tools;", "build-tools"),
        ("ndk;", "ndk"),
    ):
        items = family(pkgs, prefix)
        print(f"\n{title}")
        for archive in items[:8]:
            print(f"  {archive.version:<20} {human(archive.size):>9}  {archive.url.rsplit('/', 1)[-1]}")


JAVA_HELP = f"""
java:
  sdkmanager, avdmanager, d8 and apksigner are JAR wrappers. The Android Gradle
  plugin 9.x needs JDK {MIN_JAVA}+, and Gradle runs on JVM {MIN_JAVA}-{MAX_JAVA}. JDK {RECOMMENDED_JAVA} (LTS)
  is the safe choice:

      pacman -S jdk{RECOMMENDED_JAVA}-openjdk

  adb, aapt2, clang and ndk-build need no Java at all.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     epilog=JAVA_HELP,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--home", default=os.environ.get("ANDROID_HOME") or "~/Android/Sdk",
                        help="install root (default: $ANDROID_HOME or ~/Android/Sdk)")
    parser.add_argument("--api", metavar="N", help="shortcut for --platform android-N")
    parser.add_argument("--platform", help=f"platforms; version (default: {DEFAULT_PLATFORM})")
    parser.add_argument("--build-tools", default=DEFAULT_BUILD_TOOLS, help=f"version or 'none' (default: {DEFAULT_BUILD_TOOLS})")
    parser.add_argument("--ndk", default="latest", help="version, rNN, 'latest' or 'none' (default: latest)")
    parser.add_argument("--tools", default="latest", help="cmdline-tools version or 'none' (default: latest)")
    parser.add_argument("--no-platform-tools", action="store_true", help="skip platform-tools (adb, fastboot)")
    parser.add_argument("--list", action="store_true", help="show available versions and exit")
    parser.add_argument("--force", action="store_true", help="re-download and re-extract")
    parser.add_argument("--dry-run", action="store_true", help="show the plan without downloading")
    parser.add_argument("--refresh", action="store_true", help="ignore the cached manifest")
    args = parser.parse_args()

    java_summary()

    home = Path(args.home).expanduser().resolve()
    cache = home.parent / "downloads"
    pkgs = load_archives(fetch_manifest(cache / "repository2-3.xml", args.refresh))

    if args.list:
        print_list(pkgs)
        return 0

    plan = build_plan(args, pkgs)
    if not plan:
        print("nothing to install")
        java_report()
        return 0

    print(f"target: {home}")
    for step in plan:
        state = "installed" if is_installed(step) and not args.force else "pending"
        print(f"  {step.kind:14} {step.dest.relative_to(home)!s:<28} {step.archive.version:<18} "
              f"{human(step.archive.size):>9}  {state}")

    if args.dry_run:
        for step in plan:
            print(f"\n{step.archive.url}\n  sha1 {step.archive.sha1}")
        return 0

    ndk_version = next((s.archive.version for s in plan if s.kind == "ndk"), None)
    if ndk_version is None:
        existing = sorted((home / "ndk").glob("*")) if (home / "ndk").is_dir() else []
        ndk_version = existing[-1].name if existing else None

    try:
        for step in plan:
            if is_installed(step) and not args.force:
                print(f"\n{step.kind}: already installed at {step.dest}")
                continue
            print(f"\n{step.kind} {step.archive.version}")
            zipped = download(step.archive.url, cache / step.archive.url.rsplit("/", 1)[-1],
                              step.archive.sha1, step.archive.size, args.force)
            install(zipped, step.dest)
            print(f"  -> {step.dest}")
    except (DownloadError, subprocess.CalledProcessError) as exc:
        print(f"\nerror: {exc}", file=sys.stderr)
        return 1

    env = write_env(home, ndk_version)
    print(f"\nenv: {env}")
    print("\nsmoke test")
    smoke_test(home, ndk_version)

    java_report()

    print("\nnext:")
    print(f"  echo 'source {env}' >> ~/.bashrc")
    return 0


if __name__ == "__main__":
    sys.exit(main())
