#!/usr/bin/env bash
# Download a Google Drive video and prepare it for a lesson:
# video.mp4, audio.wav (16 kHz mono), frames_sampled/ (1 frame / 8 s),
# transcript.txt + transcript.json (faster-whisper).
# Usage: scripts/prepare_video.sh <drive_file_id> <slug>
# Output goes to work/<slug>/ (local cache). When the lesson is done: lesson at docs/<slug>.md, slides + transcript.{txt,json} in docs/tai-lieu/<slug>/.
set -euo pipefail
ID="$1"; SLUG="$2"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_BIN="${ENV_BIN:-/home/tid/video/manim/tools/env/bin}"
FF_DIR="${FF_DIR:-$HOME/.reelcrew/runtime/ffmpeg}"
DIR="$ROOT/work/$SLUG"

mkdir -p "$DIR/frames_sampled"
cd "$DIR"
if [ ! -f video.mp4 ]; then
  "$ENV_BIN/gdown" -q "$ID" -O video.mp4
fi
"$FF_DIR/ffprobe" -v error -show_entries format=duration:stream=width,height -of compact video.mp4
[ -f audio.wav ] || "$FF_DIR/ffmpeg" -v error -y -i video.mp4 -vn -ac 1 -ar 16000 audio.wav
[ -n "$(ls frames_sampled)" ] || "$FF_DIR/ffmpeg" -v error -y -i video.mp4 -vf fps=1/8 -q:v 2 frames_sampled/frame_%05d.jpg
echo "frames: $(ls frames_sampled | wc -l)"
[ -f transcript.json ] || HF_HUB_OFFLINE=1 "$ENV_BIN/python" "$ROOT/scripts/transcribe_fast.py" 2>&1 | grep -vi warn | tail -2
echo "done: $DIR"
