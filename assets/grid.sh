#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp --suffix=.slang)
{ cat ui.frag.slang grid.slang; echo '}'; } > "$tmp"
slangc "$tmp" -target spirv -emit-spirv-directly -matrix-layout-column-major -O3 -entry main -stage fragment -o grid.spv
rm -f "$tmp"
spirv-val --target-env vulkan1.3 grid.spv
