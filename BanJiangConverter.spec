# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 打包配置：散装英语转换器 桌面软件
from PyInstaller.utils.hooks import collect_data_files

# pypinyin 自带拼音字典数据 + 应用图标资源
datas = collect_data_files("pypinyin") + [
    ("assets/app.ico", "."),
    ("assets/app.png", "."),
    ("assets/stickers", "assets/stickers"),
]

a = Analysis(
    ["app/main.py"],
    pathex=["app"],
    binaries=[],
    datas=datas,
    hiddenimports=["pypinyin", "win32com", "win32com.client"],
    hookspath=[],
    runtime_hooks=[],
    excludes=[
        "numpy", "scipy", "pandas", "matplotlib", "sympy", "numexpr",
        "PyQt5", "PyQt6", "PySide2", "PySide6", "wx", "gtk",
        "PIL.ImageQt", "PIL.ImageTk", "tkinter.test", "setuptools",
        "pkg_resources", "IPython", "jupyter", "notebook",
    ],
)
pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="BanJiangConverter",
    console=False,
    disable_windowed_traceback=False,
    icon="assets/app.ico",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    name="BanJiangConverter",
)
