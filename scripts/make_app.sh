#!/bin/bash
# Bangun Bangboo.app (macOS) yang menunjuk ke repo ini.
# Output di-.gitignore karena berisi path spesifik mesinmu — bukan untuk di-commit.
#
# Pakai:  bash scripts/make_app.sh
# Opsi env:  BANGBOO_BUNDLE_ID (default com.example.bangboo)
set -e

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP="$REPO/Bangboo.app"
BUNDLE_ID="${BANGBOO_BUNDLE_ID:-com.example.bangboo}"

rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key>            <string>Bangboo</string>
  <key>CFBundleDisplayName</key>     <string>Bangboo</string>
  <key>CFBundleExecutable</key>      <string>Bangboo</string>
  <key>CFBundleIdentifier</key>      <string>${BUNDLE_ID}</string>
  <key>CFBundleVersion</key>         <string>1.0.0</string>
  <key>CFBundleShortVersionString</key> <string>1.0.0</string>
  <key>CFBundlePackageType</key>     <string>APPL</string>
  <key>CFBundleIconFile</key>        <string>bangboo</string>
  <key>NSHighResolutionCapable</key> <true/>
  <key>LSUIElement</key>            <true/>
</dict>
</plist>
PLIST

printf 'APPL????' > "$APP/Contents/PkgInfo"

# ikon: generate .icns dari assets/icon.png (butuh sips + iconutil, bawaan macOS)
if [ -f "$REPO/assets/icon.png" ] && command -v iconutil >/dev/null 2>&1; then
  ICONSET="$(mktemp -d)/bangboo.iconset"
  mkdir -p "$ICONSET"
  for sz in 16 32 64 128 256 512; do
    sips -z $sz $sz "$REPO/assets/icon.png" --out "$ICONSET/icon_${sz}x${sz}.png" >/dev/null
    d=$((sz * 2))
    sips -z $d $d "$REPO/assets/icon.png" --out "$ICONSET/icon_${sz}x${sz}@2x.png" >/dev/null
  done
  iconutil -c icns "$ICONSET" -o "$APP/Contents/Resources/bangboo.icns"
fi

cat > "$APP/Contents/MacOS/Bangboo" <<SH
#!/bin/bash
cd "$REPO" || exit 1
for PY in \\
  /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \\
  /usr/local/bin/python3 /opt/homebrew/bin/python3 /usr/bin/python3; do
  [ -x "\$PY" ] && exec "\$PY" main.py
done
exec python3 main.py
SH
chmod +x "$APP/Contents/MacOS/Bangboo"

echo "Built: $APP"
echo "Tip: drag ke /Applications, atau double-click langsung."
