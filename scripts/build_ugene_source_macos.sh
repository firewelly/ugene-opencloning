#!/usr/bin/env bash
# Clean full rebuild of UGENE 53.1 (with the OpenCloning plugin in-tree) for
# macOS ARM64. Mirrors scripts/build_ugene_source.cmd (Windows).
#
# Requirements:
#   - Homebrew qt@5 (ARM64 build of Qt 5.15; official Qt 5.15 mac binaries are
#     x86_64-only, the Homebrew bottle is a native arm64 build)
#   - CMake >= 3.20 and Ninja (brew install cmake ninja)
#   - Xcode command line tools
#
# Usage:
#   ./scripts/build_ugene_source_macos.sh [--source DIR] [--build DIR] [-j N]
#
# Outputs (same layout as the Windows build):
#   <build-dir>/dist/ugeneui ugenecl ugenem plugins_checker
#   <build-dir>/dist/libU2*.dylib ... plus dist/plugins/*.dylib
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE_DIR="${HERE}/sources/ugene"
BUILD_DIR="${HERE}/build/macos-arm64"
JOBS="$(sysctl -n hw.ncpu)"

while [ $# -gt 0 ]; do
  case "$1" in
    --source) SOURCE_DIR="$2"; shift 2 ;;
    --build) BUILD_DIR="$2"; shift 2 ;;
    -j) JOBS="$2"; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

if [ "$(uname -m)" != "arm64" ]; then
  echo "This script targets macOS ARM64 (host: $(uname -m))." >&2
  exit 2
fi

QT_PREFIX="$(brew --prefix qt@5 2>/dev/null || true)"
if [ -z "${QT_PREFIX}" ] || [ ! -d "${QT_PREFIX}/lib/cmake/Qt5" ]; then
  echo "Homebrew qt@5 not found. Install it first: brew install qt@5" >&2
  exit 2
fi
export Qt5_DIR="${QT_PREFIX}/lib/cmake/Qt5"
echo "Qt5_DIR: ${Qt5_DIR}"

rm -rf "${BUILD_DIR}/dist" 2>/dev/null || true
cmake -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_OSX_ARCHITECTURES=arm64 \
      -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0 \
      -G Ninja \
      -S "${SOURCE_DIR}" -B "${BUILD_DIR}"

cmake --build "${BUILD_DIR}" -- -j "${JOBS}"

echo
echo "Build finished: ${BUILD_DIR}/dist"
ls -la "${BUILD_DIR}/dist" | head -30
