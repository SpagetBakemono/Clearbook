# PyInstaller build for the Clearbook Mac app.
#   ./.venv/bin/pyinstaller Clearbook.spec --noconfirm
# Output: dist/Clearbook.app (self-contained: Python and every library inside).
from PyInstaller.utils.hooks import collect_submodules

hiddenimports = (
    collect_submodules("uvicorn")
    + collect_submodules("plaid")          # Plaid's SDK imports its models lazily
    + collect_submodules("app")
    + ["sqlalchemy.dialects.sqlite", "itsdangerous", "multipart", "python_multipart"]
)

a = Analysis(
    ["clearbook_app.py"],
    pathex=["."],
    datas=[("app/templates", "app/templates"), ("app/static", "app/static")],
    hiddenimports=hiddenimports,
    excludes=["tkinter", "pytest", "psycopg", "psycopg_binary"],  # not needed on a Mac
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="Clearbook",
    console=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="Clearbook")
app = BUNDLE(
    coll,
    name="Clearbook.app",
    bundle_identifier="app.clearbook.local",
    info_plist={
        "CFBundleDisplayName": "Clearbook",
        "CFBundleShortVersionString": "1.0",
        # Runs in the background (no Dock icon); you use it in the browser
        # and stop it with the Quit button.
        "LSUIElement": True,
        "NSHumanReadableCopyright": "Clearbook -- your data stays on this Mac.",
    },
)
