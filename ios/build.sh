#!/bin/bash
# Builds the iPhone app into ios/out/. Needs a Mac with Xcode.
#   bash ios/build.sh        LiarsWelcome-unsigned.ipa, to be signed with an Apple account when installing
#   bash ios/build.sh sim    LiarsWelcome.app for a virtual iPhone, with the test script inside
set -euo pipefail
cd "$(dirname "$0")/.."
if [ "${1:-}" = sim ]; then SDK=iphonesimulator; TARGET="$(uname -m)-apple-ios15.0-simulator"; FLAGS="-D TESTING"; else SDK=iphoneos; TARGET=arm64-apple-ios15.0; FLAGS=""; fi
version=$(sed -n 's/^VERSION = //p' android/build.py); tmp=$(mktemp -d); app="$tmp/Payload/LiarsWelcome.app"; icons="$tmp/Assets.xcassets"
mkdir -p ios/out "$app/www" "$icons/AppIcon.appiconset"
cp index.html core.js reason.js art.js tables.js secrets.js sound.js "$app/www/"; cp -R cast fonts "$app/www/"
cp ios/icon.png "$icons/AppIcon.appiconset/icon.png"
echo '{"info":{"author":"xcode","version":1}}' > "$icons/Contents.json"
echo '{"images":[{"filename":"icon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}' > "$icons/AppIcon.appiconset/Contents.json"
sed "s/@VERSION@/$version/" ios/Info.plist > "$app/Info.plist"
xcrun actool "$icons" --compile "$app" --platform "$SDK" --minimum-deployment-target 15.0 --target-device iphone --app-icon AppIcon --output-partial-info-plist "$tmp/icons.plist" > "$tmp/actool.log" || { cat "$tmp/actool.log"; exit 1; }
/usr/libexec/PlistBuddy -c "Merge $tmp/icons.plist" "$app/Info.plist"
xcrun -sdk "$SDK" swiftc -module-name LiarsWelcome -parse-as-library -O $FLAGS -target "$TARGET" -framework UIKit -framework WebKit -framework AVFoundation ios/App.swift -o "$app/LiarsWelcome"
plutil -convert binary1 "$app/Info.plist"
if [ "${1:-}" = sim ]; then
  cp tools/autoplay.js "$app/www/"
  python3 - "$app/www/index.html" <<'P'
import sys; p=sys.argv[1]; s=open(p,encoding='utf8').read(); assert '</body>' in s; open(p,'w',encoding='utf8').write(s.replace('</body>','<script src="autoplay.js"></script></body>'))
P
  codesign --force --sign - "$app"; rm -rf ios/out/LiarsWelcome.app; cp -R "$app" ios/out/; echo ios/out/LiarsWelcome.app
else
  (cd "$tmp" && zip -qry out.ipa Payload); mv "$tmp/out.ipa" ios/out/LiarsWelcome-unsigned.ipa; echo "ios/out/LiarsWelcome-unsigned.ipa, version 1.$version"
fi
rm -rf "$tmp"
