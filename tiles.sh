#!/bin/sh
# Builds the two small pictures that art.py embeds in saga-thorfinn.svg.
#   ./tiles.sh video.mp4 picture.jpeg
# The video becomes one 9x8 sheet of 72 frames at 8 fps, which CSS steps
# through: a video cannot play inside an SVG shown through <img>.
set -e
out="$(dirname "$0")/assets"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
# The last half second fades into the first so the loop has no visible jump.
ffmpeg -v error -i "$1" -filter_complex "
[0:v]crop=720:484:0:16,scale=560:376:flags=lanczos,fps=24,split[h][t];
[t]trim=0.5:9,setpts=PTS-STARTPTS,fps=24,settb=AVTB[main];
[h]trim=0:0.5,setpts=PTS-STARTPTS,fps=24,settb=AVTB[head];
[main][head]xfade=transition=fade:duration=0.5:offset=8,setpts=PTS*9/8.5,fps=8,tile=9x8" -frames:v 1 "$tmp/sheet.png"
cwebp -quiet -q "${Q:-60}" -m 6 "$tmp/sheet.png" -o "$out/tile-video.webp"
ffmpeg -v error -i "$2" -vf "crop=735:493:0:25,scale=840:564:flags=lanczos" -frames:v 1 "$tmp/still.png"
cwebp -quiet -q 82 -m 6 "$tmp/still.png" -o "$out/tile-still.webp"
