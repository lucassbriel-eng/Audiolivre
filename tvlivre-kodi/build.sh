#!/usr/bin/env bash
set -euo pipefail
# Build from the original Kodi sources, not from a modified prebuilt APK.
ROOT="$(cd "$(dirname "$0")" && pwd)"
WORK="$HOME/tvlivre-kodi-work"
SRC="$WORK/kodi"
PIN=a3a448d26b8d560a65655dab2cd122994dc4e146
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
test -n "$SDK"
NDK="$SDK/ndk/21.4.7075529"
test -d "$NDK"
mkdir -p "$WORK" "$HOME/.android" "$WORK/tarballs" "$ROOT/dist"
git init "$SRC"
git -C "$SRC" remote add origin https://github.com/xbmc/xbmc.git
git -C "$SRC" fetch --depth=1 origin "$PIN"
git -C "$SRC" checkout --detach FETCH_HEAD
test "$(git -C "$SRC" rev-parse HEAD)" = "$PIN"
python3 "$ROOT/prepare.py" "$SRC"
# Preserve the exact source, original notices, scripts and reproducible branding diff.
git -C "$SRC" add -A
git -C "$SRC" diff --cached --binary > "$ROOT/dist/branding.patch"
tree="$(git -C "$SRC" write-tree)"
git -C "$SRC" archive --format=tar --prefix=kodi/ "$tree" | gzip -1 > "$ROOT/dist/TVLivre-Kodi-source.tar.gz"
cp "$ROOT/prepare.py" "$ROOT/build.sh" "$ROOT/README.md" "$ROOT/dist/"
printf 'Upstream Kodi source: https://github.com/xbmc/xbmc/tree/%s\n' "$PIN" > "$ROOT/dist/UPSTREAM.txt"
if [[ ! -s "$HOME/.android/debug.keystore" ]]; then
  keytool -genkeypair -keystore "$HOME/.android/debug.keystore" -alias androiddebugkey -dname "CN=Android Debug,O=Android,C=US" -keypass android -storepass android -keyalg RSA -keysize 2048 -validity 10000
fi
cd "$SRC/tools/depends"
./bootstrap
./configure --with-tarballs="$WORK/tarballs" --host=aarch64-linux-android --with-sdk-path="$SDK" --with-ndk-path="$NDK" --prefix="$WORK/depends" --enable-debug=no
make -j3
cd "$SRC"
# Kodi's Python environment and addon manager are core components. Optional
# binary add-ons are installed from the official compatible repository on device.
make -C tools/depends/target/cmakebuildsys BUILD_DIR="$WORK/build" Configuration=Release
make -C "$WORK/build" -j3
make -C "$WORK/build" apk -j1
APK="$(find "$WORK" -type f -name 'kodiapp-arm64-v8a-release.apk' -print -quit)"
if [[ -z "$APK" ]]; then
  APK="$(find "$WORK/build/tools/android/packaging/xbmc/build/outputs/apk/release" -name '*.apk' -type f -print -quit)"
fi
test -s "$APK"
cp "$APK" "$ROOT/dist/TVLivre-Kodi-arm64.apk"
APKSIGNER="$SDK/build-tools/33.0.1/apksigner"
"$APKSIGNER" verify --verbose --print-certs "$ROOT/dist/TVLivre-Kodi-arm64.apk"
"$SDK/build-tools/33.0.1/aapt" dump badging "$ROOT/dist/TVLivre-Kodi-arm64.apk" > "$ROOT/dist/apk-info.txt"
grep -q "package: name='br.com.tvlivre.kodi'" "$ROOT/dist/apk-info.txt"
grep -q "application-label:'TV Livre'" "$ROOT/dist/apk-info.txt"
unzip -tq "$ROOT/dist/TVLivre-Kodi-arm64.apk"
# Confirm runtime payload; this is not a playback/device test.
unzip -Z1 "$ROOT/dist/TVLivre-Kodi-arm64.apk" > "$WORK/apk-files.txt"
grep -q '^lib/arm64-v8a/libkodi.so$' "$WORK/apk-files.txt"
grep -q '^assets/python' "$WORK/apk-files.txt"
python3 "$ROOT/make-smoke-addon.py" "$ROOT/dist"
(cd "$ROOT/dist" && sha256sum TVLivre-Kodi-arm64.apk TVLivre-Kodi-source.tar.gz branding.patch plugin.video.tvlivre.smoke-1.0.0.zip > SHA256SUMS.txt)
