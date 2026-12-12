#!/bin/sh
set -eu
cd "$(dirname "$0")"
{ cat ui.frag grid.glsl; echo '}'; } |
  glslc --target-env=vulkan1.0 -fshader-stage=frag - -o grid.spv
spirv-val --target-env vulkan1.0 grid.spv
