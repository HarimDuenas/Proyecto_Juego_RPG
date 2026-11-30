# Receta de PyInstaller para armar el juego como un solo .exe. Se arma con:
#   .venv\Scripts\python -m PyInstaller BladeRunner2049.spec
# y queda en dist\BladeRunner2049.exe. Las partidas se guardan junto al .exe.

a = Analysis(
    ["main.py"],
    datas=[("assets", "assets"), ("historia", "historia")],
    excludes=["pytest"],
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="BladeRunner2049",
    console=False,   # sin la ventana negra de la consola
    upx=False,
)
