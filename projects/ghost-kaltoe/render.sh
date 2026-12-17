#!/bin/bash
# 본 렌더: 1248프레임을 3개 청크로 병렬 렌더
cd "$(dirname "$0")"
PY="env -u PYTHONPATH $HOME/.hermes/profiles/kami/workspace/tools/blender3d/.venv/bin/python"
mkdir -p frames
pids=""
for r in 0:416 416:832 832:1248; do
  $PY scene.py --out frames --frames $r --scale 1.0 --samples 32 --view Standard --exposure -1.5 > "frames/log_${r/:/_}.txt" 2>&1 &
  pids="$pids $!"
done
for p in $pids; do wait $p || { echo "chunk failed $p"; exit 1; }; done
echo "frames=$(ls frames/f_*.png | wc -l)"
