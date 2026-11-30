#!/bin/sh
# Renders meeting-script.txt to audio/meeting.wav with two macOS system voices (A=Samantha, B=Daniel).
# Local only, no network. Needs: say, afconvert (both ship with macOS), python3.
set -eu
cd "$(dirname "$0")"
mkdir -p audio
tmp=$(mktemp -d)
n=0
tail -n +2 meeting-script.txt | while IFS= read -r line; do
  n=$((n + 1))
  case "$line" in A:*) v=Samantha ;; *) v=Daniel ;; esac
  say -v "$v" -o "$tmp/$n.aiff" "${line#?: }"
  afconvert -f WAVE -d LEI16@22050 -c 1 "$tmp/$n.aiff" "$tmp/$(printf %02d "$n").wav"
done
python3 -I - "$tmp" audio/meeting.wav <<'PY'
import glob, sys, wave
parts = sorted(glob.glob(sys.argv[1] + "/[0-9][0-9].wav"))
with wave.open(sys.argv[2], "wb") as out:
    for i, p in enumerate(parts):
        with wave.open(p, "rb") as w:
            if i == 0:
                out.setparams(w.getparams())
            out.writeframes(w.readframes(w.getnframes()))
            out.writeframes(b"\x00\x00" * 11025)  # 0.5 s pause
print(len(parts), "lines")
PY
rm -rf "$tmp"
