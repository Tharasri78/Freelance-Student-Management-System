# -*- mode: python ; coding: utf-8 -*-
import os

base_dir = os.path.abspath(SPECPATH)

a = Analysis(
    [os.path.join(base_dir, 'src', 'receipt_app', 'receipt_app.py')],
    pathex=[base_dir],
    binaries=[],
    datas=[(os.path.join(base_dir, 'src', 'receipt_app', 'Receipt Final-Blue.png'), '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='NewPremierReceipt',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
