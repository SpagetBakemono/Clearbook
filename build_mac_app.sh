#!/bin/zsh
# Builds dist/Clearbook.app and a shareable dist/Clearbook-mac.zip.
# Run from the project folder:  ./build_mac_app.sh
set -e
cd "$(dirname "$0")"
./.venv/bin/python -m pytest -q
./.venv/bin/pyinstaller Clearbook.spec --noconfirm
cd dist
rm -f Clearbook-mac.zip
# ditto keeps the app bundle's structure and signature intact (zip -r doesn't).
ditto -c -k --keepParent Clearbook.app Clearbook-mac.zip
echo "Built: $(pwd)/Clearbook.app and Clearbook-mac.zip"
