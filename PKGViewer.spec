# -*- mode: python ; coding: utf-8 -*-
# PKG Viewer onedir (installer layout) build:
#   python -m PyInstaller --noconfirm --clean PKGViewer.spec
# Portable onefile build: Build-Release.bat (same hardening: optimize=2, no
# loose Python source data files, worker bundled as a compiled module).
import sys

from PyInstaller.utils.hooks import collect_all, collect_submodules

datas = [('assets', 'assets'), ('assets_about.png', '.')]
binaries = []
hiddenimports = ['orbis_worker_blob']
hiddenimports += collect_submodules('PIL')
for _pkg in ('tkinterdnd2', 'pytsk3'):
    # include_py_files=False: ship tkdnd data/modules, never loose .py source.
    _d, _b, _h = collect_all(_pkg, include_py_files=False)
    datas += _d
    binaries += _b
    hiddenimports += _h

# Strip symbol tables where PyInstaller supports it safely (not Windows).
_strip = sys.platform != 'win32'

a = Analysis(
    ['pkgviewer.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=2,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='PKGViewer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=_strip,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/logo.ico'] if sys.platform == 'win32' else [],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=_strip,
    upx=True,
    upx_exclude=[],
    name='PKGViewer',
)
