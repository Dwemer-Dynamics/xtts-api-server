#!/bin/bash
# Regenerate the hashed uv lock files that ddistro_component installs from, one per PyTorch channel.
# Usage: scripts/lock.sh [path/to/uv]   (uv 0.13.15, the version DwemerDistro Core pins)
#   cu130: requirements5.txt, resolved.
#   cu128: locks/cu128.in, a snapshot of the working torch 2.7.0+cu128 environment, exact pins.
#   cu118: requirements.txt with torch 2.2.2+cu118 for GPUs older than compute capability 7.5,
#          exact pins without dependency resolution, as the earlier installer did.
set -euo pipefail

cd "$(dirname "$0")/.."
uv="${1:-uv}"
common=(--quiet --python-version 3.11 --python-platform x86_64-manylinux_2_28 --generate-hashes --no-header --no-annotate)
cu118_input="$(mktemp)"
trap 'rm -f "$cu118_input"' EXIT
grep -vE '^(torch|torchaudio|torchvision|torchcodec)==' requirements.txt > "$cu118_input"
printf 'torch==2.2.2+cu118\ntorchaudio==2.2.2+cu118\n' >> "$cu118_input"

"$uv" pip compile "${common[@]}" --torch-backend cu130 requirements5.txt -o locks/cu130.txt
"$uv" pip compile "${common[@]}" --torch-backend cu128 --no-deps locks/cu128.in -o locks/cu128.txt
"$uv" pip compile "${common[@]}" --torch-backend cu118 --no-deps "$cu118_input" -o locks/cu118.txt
