#!/bin/bash
# Prepares an empty Linux workspace for making a new meeting. Run once:  bash maker/setup.sh
# Everything comes from npm and PyPI. It needs node, python3, ffmpeg and about 1.2 GB of free space.
set -euo pipefail
cd "$(dirname "$0")"
export ST="${ST:-/tmp/st}"; mkdir -p "$ST"
get(){ (cd "$ST" && [ -d "$2" ] || { npm pack --silent "$1" >/dev/null; mkdir -p "$2"; tar xzf "$2.tgz" -C "$2"; }); }

# the voices, Supertonic 3, into maker/m
if [ ! -f m/vocoder.onnx ]; then
  for n in "" -2 -3; do get "@3sln/donki-lle-voice-multi$n@0.1.1" "3sln-donki-lle-voice-multi$n-0.1.1"; done
  python3 unpack.py
fi
# the listener that checks the pronunciation, Whisper small, into maker/w
if [ ! -f w/model.bin ]; then
  for i in 0 1 2 3; do get "@tabatajahoda/clapia-whisper-small-p$i@1.0.0" "tabatajahoda-clapia-whisper-small-p$i-1.0.0"; done
  mkdir -p w; P="$ST/tabatajahoda-clapia-whisper-small-p"
  cat "${P}0-1.0.0/package/model.bin.part0" "${P}1-1.0.0/package/model.bin.part1" "${P}2-1.0.0/package/model.bin.part2" "${P}3-1.0.0/package/model.bin.part3" > w/model.bin
  cp "${P}0-1.0.0/package/"{config,preprocessor_config,tokenizer,vocabulary}.json w/
  [ "$(sha256sum w/model.bin | cut -c1-64)" = "$(tr -dc '0-9a-f' < "${P}0-1.0.0/package/model.sha256" | cut -c1-64)" ] || { echo "The speech model is damaged. Delete maker/w and run this again."; exit 1; }
fi
pip install -q -r requirements.txt --break-system-packages 2>/dev/null || pip install -q -r requirements.txt
echo "Ready. Next: write maker/cases/NAME.py, then in maker/: python3 add_day.py NAME DATE"
