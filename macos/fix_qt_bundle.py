#!/usr/bin/env python3
"""Remove duplicate Qt framework copies from a PyInstaller macOS app bundle.

The KDE Frameworks (Kirigami, Kirigami Addons, etc.) are compiled against
Homebrew's Qt 6.12.1, while PySide6 ships its own Qt 6.12.1 frameworks.
PyInstaller collects both sets, which makes dyld sometimes load Homebrew's
Qt framework copy while PySide6's own Qt libraries (and the app) expect the
PySide6 copy. That causes symbol lookup errors at runtime.

This script:
  1. Removes Homebrew Qt frameworks from Contents/Frameworks root (replacing
     any that are absent from PySide6 with the PySide6 wheel copy).
  2. Rewrites KDE Framework dylibs and QML plugin binaries to depend on
     @rpath/... and adds relative LC_RPATH entries pointing at PySide6's
     bundled Qt frameworks and at Contents/Frameworks.
  3. Re-signs the app bundle ad-hoc after modifications.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd, check=True):
    result = subprocess.run(cmd, text=True, capture_output=True)
    if check and result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{result.stderr}")
    return result


def otool_deps(path):
    out = run(["otool", "-L", str(path)]).stdout.splitlines()[1:]
    deps = []
    for line in out:
        line = line.strip()
        if not line:
            continue
        # Dependency path is everything before the first " (compatibility version"
        dep = line.split(" (compatibility version")[0].strip()
        if dep:
            deps.append(dep)
    return deps


def otool_id(path):
    out = run(["otool", "-D", str(path)]).stdout.splitlines()
    if len(out) > 1:
        return out[1].strip()
    return ""


def is_macho(path):
    try:
        with open(path, "rb") as fh:
            magic = fh.read(4)
        return magic in (
            b"\xcf\xfa\xed\xfe",  # Mach-O 64-bit, little-endian
            b"\xfe\xed\xfa\xcf",
            b"\xca\xfe\xba\xbe",  # fat/universal
            b"\xbe\xba\xfe\xca",
        )
    except OSError:
        return False


def rewrite_dep(dep, kde_prefix, frameworks_root):
    """Return replacement install name, or None to keep as-is."""
    if dep.startswith(("/usr/lib/", "/System/Library/", "@executable_path/", "@loader_path/")):
        return None
    if dep.startswith("@rpath/"):
        return None

    # Framework dependency -> @rpath/<Framework>.framework/<rest>
    m = re.search(r"([^/]+\.framework/.*)$", dep)
    if m:
        return "@rpath/" + m.group(1)

    # Absolute dylib dependency -> @rpath/<basename> if it is one of ours or a
    # bundled non-system dylib (or lives next to the app's frameworks).
    base = os.path.basename(dep)
    if dep.startswith(kde_prefix) or "/Frameworks/" in dep:
        return "@rpath/" + base

    # Any other absolute library (e.g. Homebrew gettext's libintl) is bundled
    # into Contents/Frameworks by PyInstaller; refer to it via @rpath.
    if dep.startswith("/opt/homebrew/") or dep.startswith("/usr/local/"):
        return "@rpath/" + base

    return None


def add_rpath(binary, rpath):
    run(["install_name_tool", "-add_rpath", rpath, str(binary)], check=False)


def main():
    if len(sys.argv) < 2:
        print("usage: fix_qt_bundle.py /path/to/Knilist.app", file=sys.stderr)
        sys.exit(2)

    app = Path(sys.argv[1]).resolve()
    contents = app / "Contents"
    frameworks = contents / "Frameworks"
    pyside_qt_lib = frameworks / "PySide6" / "Qt" / "lib"
    kde_prefix = os.environ.get("KDE_PREFIX", os.path.join(os.path.expanduser("~"), "kde"))

    import PySide6  # noqa: E402

    wheel_qt_lib = Path(PySide6.__file__).resolve().parent / "Qt" / "lib"

    # 1. Remove duplicate Homebrew Qt frameworks from the bundle root.
    removed = []
    for root_fw in sorted(frameworks.glob("Qt*.framework")):
        name = root_fw.name
        target = pyside_qt_lib / name
        if not target.exists():
            src = wheel_qt_lib / name
            if src.is_dir():
                print(f"Copying PySide6 {name} into bundle")
                shutil.copytree(src, target, symlinks=True)
            else:
                print(f"WARNING: {name} exists at bundle root but not in PySide6 wheel; keeping it")
                continue
        print(f"Removing duplicate framework from bundle root: {name}")
        if root_fw.is_symlink() or root_fw.is_file():
            root_fw.unlink()
        else:
            shutil.rmtree(root_fw)
        removed.append(name)

    # PyInstaller flattens dependency paths to @rpath/<basename> and places a
    # symlink at Contents/Frameworks/<basename> pointing at the actual nested
    # framework binary. Those symlinks may still point into the Homebrew
    # framework copies we just removed, so recreate them for every PySide6 Qt
    # framework in the bundle.
    relinked = 0
    for qt_lib in (pyside_qt_lib, wheel_qt_lib):
        if not qt_lib.is_dir():
            continue
        for fw_dir in sorted(qt_lib.glob("Qt*.framework")):
            stem = fw_dir.name[: -len(".framework")]
            # Framework binary is usually at Versions/Current/<stem>, with a
            # top-level symlink <stem> inside the .framework directory.
            candidates = [
                frameworks / "PySide6" / "Qt" / "lib" / fw_dir.name / "Versions" / "Current" / stem,
                pyside_qt_lib / fw_dir.name / "Versions" / "Current" / stem,
                pyside_qt_lib / fw_dir.name / stem,
            ]
            target = next((c for c in candidates if c.is_file() and not c.is_symlink()), None)
            if target is None:
                continue
            # Ensure a valid top-level Flattened symlink exists at Frameworks/<stem>.
            link = frameworks / stem
            if link.is_symlink() or link.is_file():
                # Only replace if it does not already point at the PySide6 framework.
                try:
                    current = link.resolve()
                except OSError:
                    current = None
                if current == target.resolve():
                    continue
                link.unlink()
            elif link.exists():
                continue
            rel_target = os.path.relpath(target, frameworks)
            link.symlink_to(rel_target)
            relinked += 1
    print(f"Recreated {relinked} top-level Qt framework symlinks")

    # 2. Find all real (non-symlink) Mach-O files in the bundle.
    macho_files = []
    seen_real = set()
    for root, dirs, files in os.walk(contents, followlinks=False):
        for fname in files:
            p = Path(root) / fname
            if p.is_symlink():
                continue
            real = p.resolve()
            if real in seen_real:
                continue
            if is_macho(real):
                seen_real.add(real)
                macho_files.append(real)

    deps_by_file = {p: otool_deps(p) for p in macho_files}

    def is_kde_binary(path, deps):
        s = str(path)
        base = path.name
        if "/org/kde/" in s:
            return True
        if base.startswith(("libKF6", "libKirigami", "libKF", "libKF6")):
            return True
        if base.startswith("lib") and str(path.parent) == str(frameworks):
            # Custom KDE dylibs are installed directly in Contents/Frameworks;
            # check whether they link any KDE library or kf6 Qt framework.
            if any("libKF6" in d or "libKirigami" in d for d in deps):
                return True
        return False

    kde_binaries = [p for p in macho_files if is_kde_binary(p, deps_by_file[p])]
    print(f"Found {len(kde_binaries)} KDE-related Mach-O binaries to fix")

    rel_qt_lib = os.path.relpath(pyside_qt_lib, frameworks)
    changed = 0
    for binary in kde_binaries:
        bdir = binary.parent
        deps = deps_by_file[binary]

        # Add rpath to PySide6's bundled Qt frameworks and to Contents/Frameworks.
        rel_from_bin_to_qt = os.path.relpath(pyside_qt_lib, bdir)
        add_rpath(binary, "@loader_path/" + rel_from_bin_to_qt)
        rel_from_bin_to_fw = os.path.relpath(frameworks, bdir)
        if rel_from_bin_to_fw == ".":
            add_rpath(binary, "@loader_path")
        else:
            add_rpath(binary, "@loader_path/" + rel_from_bin_to_fw)

        # Also add an rpath for the Qt lib folder next to the binary's own
        # PySide6/Qt tree (useful for QML plugin locations).
        if "PySide6" in str(binary):
            # Find the Qt/lib sibling of the PySide6 directory containing it.
            parts = binary.parts
            if "PySide6" in parts:
                idx = len(parts) - 1 - list(reversed(parts)).index("PySide6")
                pyside_root = Path(*parts[: idx + 1])
                qt_lib_rel = os.path.relpath(pyside_qt_lib, bdir)
                add_rpath(binary, "@loader_path/" + qt_lib_rel)

        # Rewrite absolute dependencies.
        for dep in deps:
            new = rewrite_dep(dep, kde_prefix, frameworks)
            if new and new != dep:
                print(f"  {binary.name}: {dep} -> {new}")
                r = run(["install_name_tool", "-change", dep, new, str(binary)], check=False)
                if r.returncode != 0:
                    print(f"    install_name_tool -change failed: {r.stderr.strip()}")
                changed += 1

        # Fix the dylib's own install name.
        if binary.suffix == ".dylib" or ".dylib." in binary.name:
            old_id = otool_id(binary)
            new_id = "@rpath/" + binary.name
            if old_id and old_id != new_id:
                run(["install_name_tool", "-id", new_id, str(binary)], check=False)

    print(f"Rewrote {changed} dependency paths across {len(kde_binaries)} binaries")

    # 3. Verify no remaining absolute references to our build prefix/Homebrew
    # inside KDE binaries, and report Qt framework location.
    problems = []
    for binary in kde_binaries:
        deps = otool_deps(binary)
        for dep in deps:
            if dep.startswith((kde_prefix, "/opt/homebrew/", "/usr/local/")):
                problems.append((binary, dep))
    for binary, dep in problems:
        print(f"WARNING unresolved absolute dependency: {binary}: {dep}")

    # 4. Re-sign the entire bundle ad-hoc.
    print("Re-signing app bundle ad-hoc...")
    run(["codesign", "--force", "--deep", "--sign", "-", str(app)])
    run(["codesign", "--verify", "--deep", "--strict", "--verbose=2", str(app)], check=False)

    print("Done. Removed duplicate frameworks:", removed)


if __name__ == "__main__":
    main()
