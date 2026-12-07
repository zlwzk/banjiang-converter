# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 单文件版配置
import os
import sys
from PyInstaller.utils.hooks import collect_data_files

# anaconda 环境的 Tcl/Tk 运行库位于 Library/bin，PyInstaller 钩子不会自动收集，
# 显式打入避免 _tkinter 加载时报 "DLL load failed，找不到指定的模块"。
_ANACONDA_BIN = os.path.join(os.path.dirname(sys.executable), "Library", "bin")
_TCLTK_BINARIES = [
    (os.path.join(_ANACONDA_BIN, dll), ".")
    for dll in ("tcl86t.dll", "tk86t.dll")
]

datas = collect_data_files("pypinyin") + [
    ("assets/app.ico", "."),
    ("assets/app.png", "."),
    ("assets/stickers", "assets/stickers"),
]

a = Analysis(
    ["app/main.py"],
    pathex=["app"],
    binaries=_TCLTK_BINARIES,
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
    a.binaries,
    a.zipfiles,
    a.datas,
    name="BanJiangConverter",
    console=False,
    disable_windowed_traceback=False,
    icon="assets/app.ico",
)
