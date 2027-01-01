# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for the Windows build of Knilist.

Intended to be run from an MSYS2 UCRT64 shell with the mingw-w64 UCRT64
PySide6 / Kirigami / PyInstaller packages installed (see
.github/workflows/build-windows.yml).
"""
import glob
import os
import shutil
import sys

BASE = os.path.abspath(SPECPATH)
PROJECT_ROOT = os.path.dirname(BASE)
BUILD_ROOT = os.path.join(PROJECT_ROOT, "build-win")
STAGE_ROOT = os.path.join(BUILD_ROOT, "stage")
STAGE = os.path.join(STAGE_ROOT, "knilist")

# MSYS2 UCRT64 prefix - derived from the running MSYS2 Python interpreter.
MSYS = os.path.dirname(os.path.dirname(os.path.abspath(sys.executable)))
PY_VER = f"{sys.version_info.major}.{sys.version_info.minor}"
SITE_PACKAGES = os.path.join(MSYS, "lib", f"python{PY_VER}", "site-packages")

# Include the Windows runtime DLLs (Qt, KDE Frameworks, MinGW runtime, ICU, OpenSSL...)
binaries = []
for dll in glob.glob(os.path.join(MSYS, "bin", "*.dll")):
    name = os.path.basename(dll).lower()
    if name.startswith("libclang"):
        continue
    binaries.append((dll, "."))

datas = [
    (os.path.join(STAGE, "qml"), "knilist/qml"),
    (os.path.join(STAGE, "color-schemes"), "knilist/color-schemes"),
    (os.path.join(PROJECT_ROOT, "icon", "knilist.png"), "knilist/icon"),
    (os.path.join(MSYS, "share", "qt6", "qml"), "qt6/qml"),
    (os.path.join(MSYS, "share", "qt6", "plugins"), "qt6/plugins"),
]

# Breeze icon theme compiled Qt resources
icons_dest = os.path.join(BUILD_ROOT, "bundle_icons")
os.makedirs(icons_dest, exist_ok=True)
for src, name in [
    (os.path.join(MSYS, "bin", "data", "icons", "breeze", "breeze-icons.rcc"), "breeze-icons.rcc"),
    (os.path.join(MSYS, "bin", "data", "icontheme.rcc"), "icontheme.rcc"),
]:
    if os.path.isfile(src):
        shutil.copyfile(src, os.path.join(icons_dest, name))
datas.append((icons_dest, "share/icons"))

# certifi CA bundle (requests HTTPS)
cacert = os.path.join(SITE_PACKAGES, "certifi", "cacert.pem")
if os.path.isfile(cacert):
    datas.append((cacert, "certifi"))

from PyInstaller.utils.hooks import copy_metadata

datas += copy_metadata("keyring")

hiddenimports = [
    "keyring.backends.Windows",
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


# Drop files the app doesn't use. This runs after Analysis so that
# PyInstaller's dependency scan can't add them back.
def keep(entry):
    dest = entry[0].replace("\\", "/")
    name = dest.rsplit("/", 1)[-1].lower()
    if name.startswith(("libllvm", "libclang")):  # compiler libraries
        return False
    if dest == "share/icons/breeze-icons.rcc":  # same file as icontheme.rcc
        return False
    if name in ("tcl86.dll", "tk86.dll"):  # only needed by Tkinter
        return False
    return not dest.startswith((
        "PySide6/qml/",  # second copy of qt6/qml, which app.py uses
        "qt6/plugins/qmlls/",  # developer tools
        "qt6/plugins/qmllint/",
        "qt6/plugins/qmltooling/",
        "qt6/plugins/designer/",
    ))


a.binaries = [entry for entry in a.binaries if keep(entry)]
a.datas = [entry for entry in a.datas if keep(entry)]

pyz = PYZ(a.pure)

# The installer sets KNILIST_ONEDIR=1 to get a folder build, which starts faster.
# Without it you get the single-file portable exe.
ONEDIR = os.environ.get("KNILIST_ONEDIR") == "1"

exe = EXE(
    pyz,
    a.scripts,
    [] if ONEDIR else a.binaries,
    [] if ONEDIR else a.datas,
    [],
    exclude_binaries=ONEDIR,
    name="Knilist",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(BASE, "knilist.ico"),
)

if ONEDIR:
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        name="Knilist",
    )
