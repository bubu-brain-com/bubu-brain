#!/usr/bin/env bash
set -eu
case "${1:-status}" in
  install)
(
  set -eu
  umask 077
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) target=macos-arm64; hash=a7294240bb664238254b2699ca25284841c55cc4845e73d22d6b0f6a2eb55735 ;;
    Darwin-x86_64) target=macos-x86_64; hash=569aa0a2f26fe404757611ed87070698aa3068936b0e4b15f8a7801c6109604b ;;
    Linux-x86_64)
      if getconf GNU_LIBC_VERSION 2>/dev/null | grep -q glibc; then
        target=linux-x86_64; hash=1fb01beb288576d7b57ffe6b9768432d3839a8e4986d8f5fa2ddced440b84f8f
      else
        target=linux-x86_64-musl-static; hash=595be1385515160a4ec9e47ed0e8cf9e4e7360b576935dc3430a9cbfe6787f30
      fi ;;
    Linux-aarch64|Android-aarch64)
      [ -n "${ANDROID_ROOT:-}" ] || { echo 'Linux ARM64 is not built. This ARM64 target requires Android/Termux.'; exit 1; }
      target=android-aarch64; hash=61ba1c2dc0f75e85714f5559d0d88e704392135606d6f6b1b6297383aa0b9ccf ;;
    *) echo 'Unsupported platform'; exit 1 ;;
  esac
  mkdir "$HOME/bubu-microstack"
  cd "$HOME/bubu-microstack"
  case "$target" in macos-*) suffix="" ;; *) suffix="-docs-r1" ;; esac
  zip="BUBU-CTL-0.3.0-kernel-2.5.49-$target$suffix.zip"
  gh release download v2.5.49-ctl.0.3.0-docs-r1 -R bubu-brain-com/bubu-brain -p "$zip"
  if command -v sha256sum >/dev/null; then
    actual=$(sha256sum "$zip")
  else
    actual=$(shasum -a 256 "$zip")
  fi
  [ "${actual%% *}" = "$hash" ] || { echo 'SHA-256 mismatch'; exit 1; }
  unzip -q "$zip"
  chmod 700 bubu-ctl umem-core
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
    ./bubu-ctl init --port 18920 --json >/dev/null
  fi
  token=$(sed -n 's/^BUBU_CTL_TOKEN=//p' "$BUBU_CTL_CONFIG")
  [ -n "$token" ] || { echo 'Invalid ctl.env'; exit 1; }
  export UMEM_INTERNAL_TOKEN="$token"
  exec ./umem-core
)
    ;;
  status)
(
  cd "$HOME/bubu-microstack" || exit 1
  export BUBU_CTL_CONFIG="$PWD/ctl.env"
  ./bubu-ctl doctor --json && ./bubu-ctl info --json
)
    ;;
  *) echo 'Usage: bash microstack.sh install|start|status' >&2; exit 2 ;;
esac
