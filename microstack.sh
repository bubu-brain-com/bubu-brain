#!/usr/bin/env bash
set -eu
case "${1:-status}" in
  install)
(
  set -eu
  umask 077
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) target=macos-arm64; hash=496f95d7af5761c1de5167145fe5cef7e432cb85301c0be62c2880aee1645908 ;;
    Darwin-x86_64) target=macos-x86_64; hash=cf1a37cd3057e99f19eefa2a15ca31f8be5cf1ad7eb44d8a721aa4c750cc9b77 ;;
    Linux-x86_64)
      if getconf GNU_LIBC_VERSION 2>/dev/null | grep -q glibc; then
        target=linux-x86_64; hash=ed45dafbd1658dcd2e6d38382de992be2c55a416e72f39dab37c1f68f06b8d62
      else
        target=linux-x86_64-musl-static; hash=94cfedec017ae5d513cf0bf355caafa6ab0ca7eeaaf4f2d928d2fd8a495521af
      fi ;;
    Linux-aarch64|Android-aarch64)
      [ -n "${ANDROID_ROOT:-}" ] || { echo 'Linux ARM64 is not built. This ARM64 target requires Android/Termux.'; exit 1; }
      target=android-aarch64; hash=2b70e9ea2233c76090ba802e29e77dd5b76ffc445bae78475ca19e4ee13a208b ;;
    *) echo 'Unsupported platform'; exit 1 ;;
  esac
  mkdir "$HOME/bubu-microstack"
  cd "$HOME/bubu-microstack"
  zip="BUBU-CTL-0.3.0-kernel-2.5.53-$target.zip"
  curl -fsS --proto "=https" -o "$zip" "https://download.bubu-brain.com/releases/bubu_ctl/$target/$zip"
  if command -v sha256sum >/dev/null; then
    actual=$(sha256sum "$zip")
  else
    actual=$(shasum -a 256 "$zip")
  fi
  [ "${actual%% *}" = "$hash" ] || { echo 'SHA-256 mismatch'; exit 1; }
  unzip -q "$zip"
  chmod 700 bubu-activate microstack/bubu-ctl microstack/umem-core
)
    ;;
  start)
(
  set -eu
  umask 077
  cd "$HOME/bubu-microstack"
  export BUBU_CTL_CONFIG="$PWD/ctl.env" UMEM_BASE_DIR="$PWD/data"
  export UMEM_HOST=127.0.0.1 UMEM_PORT=18920
  if [ ! -f "$BUBU_CTL_CONFIG" ]; then
    [ ! -e "$UMEM_BASE_DIR" ] || { echo 'Restore the original ctl.env first'; exit 1; }
    ./microstack/bubu-ctl init --port 18920 --json >/dev/null
  fi
  [ "$(grep -c '^BUBU_CTL_TOKEN=' "$BUBU_CTL_CONFIG")" = 1 ] || exit 1
  token=$(sed -n 's/^BUBU_CTL_TOKEN=//p' "$BUBU_CTL_CONFIG")
  [ -n "$token" ] || { echo 'Invalid ctl.env'; exit 1; }
  export UMEM_INTERNAL_TOKEN="$token"
  exec ./microstack/umem-core
)
    ;;
  status)
(
  cd "$HOME/bubu-microstack" || exit 1
  export BUBU_CTL_CONFIG="$PWD/ctl.env"
  ./microstack/bubu-ctl doctor --json && ./microstack/bubu-ctl info --json
)
    ;;
  *) echo 'Usage: bash microstack.sh install|start|status' >&2; exit 2 ;;
esac
