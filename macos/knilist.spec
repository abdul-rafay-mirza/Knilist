# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for the macOS (Apple Silicon) build of Knilist.

Intended to be run on macOS after building the required KDE Frameworks
(Kirigami, Kirigami Addons, etc.) into $HOME/kde - see
.github/workflows/build-macos.yml.
"""
import glob
import os
import sys

BASE = os.path.abspath(SPECPATH)
PROJECT_ROOT = os.path.dirname(BASE)
BUILD_ROOT = os.path.join(PROJECT_ROOT, "build-mac")
STAGE_ROOT = os.path.join(BUILD_ROOT, "stage")
STAGE = os.path.join(STAGE_ROOT, "knilist")
KDE_PREFIX = os.environ.get("KDE_PREFIX", os.path.join(os.path.expanduser("~"), "kde"))

# Locate the QML modules installed by Kirigami / Kirigami Addons / etc.
qml_candidates = [
    os.path.join(KDE_PREFIX, "lib", "qml", "org", "kde"),
    os.path.join(KDE_PREFIX, "share", "qt6", "qml", "org", "kde"),
    os.path.join(KDE_PREFIX, "lib", "qt6", "qml", "org", "kde"),
    os.path.join(KDE_PREFIX, "share", "qml", "org", "kde"),
]
qml_org_kde = next((p for p in qml_candidates if os.path.isdir(p)), None)
if qml_org_kde is None:
    raise RuntimeError("Could not find installed org/kde QML modules under " + KDE_PREFIX)

# Explicitly collect the built KDE Framework dylibs; plugin dylibs depend on these.
binaries = []
for dylib in glob.glob(os.path.join(KDE_PREFIX, "lib", "*.dylib")):
    binaries.append((dylib, "."))

datas = [
    (os.path.join(STAGE, "qml"), "knilist/qml"),
    (os.path.join(PROJECT_ROOT, "icon", "knilist.png"), "knilist/icon"),
    (qml_org_kde, "PySide6/Qt/qml/org/kde"),
]

# Compiled Breeze icon theme resource(s) placed here by the build workflow.
bundle_icons = os.path.join(BUILD_ROOT, "bundle_icons")
if os.path.isdir(bundle_icons) and os.listdir(bundle_icons):
    datas.append((bundle_icons, "share/icons"))

from PyInstaller.utils.hooks import collect_data_files, copy_metadata

datas += collect_data_files("certifi")
datas += copy_metadata("keyring")

hiddenimports = [
    "keyring.backends.macOS",
    "keyring.backends.null",
    "keyring.backends.fail",
]

excludes = [
    "tkinter",
    "pydoc_data",
]

a = Analysis(
    [os.path.join(BASE, "launcher.py")],
    pathex=[STAGE_ROOT],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Knilist",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch="arm64",
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Knilist",
)

app = BUNDLE(
    coll,
    name="Knilist.app",
    icon=os.path.join(BASE, "knilist.icns"),
    bundle_identifier="com.github.abdulrafaymirza.knilist",
    info_plist={
        "CFBundleDisplayName": "Knilist",
        "CFBundleName": "Knilist",
        "CFBundleShortVersionString": "0.1.1",
        "CFBundleVersion": "0.1.1",
        "NSHighResolutionCapable": True,
        "LSMinimumSystemVersion": "14.0",
    },
)
