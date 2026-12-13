from pathlib import Path

from PyInstaller.utils.hooks import collect_all

root = Path(SPECPATH)
data_extensions = {".png", ".wav", ".mp3", ".ogg", ".json"}
asset_data = [
    (str(path), ".")
    for path in root.iterdir()
    if path.is_file() and path.suffix.lower() in data_extensions
]

collected_data = []
collected_binaries = []
hidden_imports = []
for package in ("pico2d", "sdl2", "sdl2dll"):
    package_data, package_binaries, package_hidden = collect_all(package)
    collected_data.extend(package_data)
    collected_binaries.extend(package_binaries)
    hidden_imports.extend(package_hidden)

a = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    binaries=collected_binaries,
    datas=asset_data + collected_data,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="ForestSurvivor",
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
