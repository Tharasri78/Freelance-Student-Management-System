import os
from PyInstaller.utils.hooks import collect_submodules
from PyInstaller.utils.hooks import collect_all

base_dir = os.path.abspath(SPECPATH)

datas = [
    (os.path.join(base_dir, 'assets', 'logo.png'), 'assets'),
    (os.path.join(base_dir, 'frontend', 'dist'), 'frontend'),
    (os.path.join(base_dir, 'src', 'receipt_app'), 'src/receipt_app')
]
binaries = []
hiddenimports = ['src', 'src.ui', 'src.ui.styles', 'src.ui.widgets', 'src.ui.main_window', 'src.ui.dashboard_view', 'src.ui.student_view', 'src.ui.student_form', 'src.ui.fees_view', 'src.ui.placement_view', 'src.ui.certificates_view', 'src.ui.reports_view', 'src.ui.backup_view', 'src.ui.settings_view', 'src.ui.react_window', 'src.web_bridge', 'src.utils', 'src.utils.file_manager', 'src.utils.pdf_generator', 'src.utils.printer', 'src.database', 'src.database.db_manager', 'src.receipt_app', 'src.receipt_app.receipt_app']
hiddenimports += collect_submodules('src')
tmp_ret = collect_all('PySide6.QtWebEngineCore')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('PySide6.QtWebEngineWidgets')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    [os.path.join(base_dir, 'main.py')],
    pathex=[base_dir],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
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
    [],
    exclude_binaries=True,
    name='NewPremierCNC_StudentManagement',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='NewPremierCNC_StudentManagement',
)
