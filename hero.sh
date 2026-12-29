#!/bin/sh
# Builds assets/hero.webp: the video, looped seamlessly, with the name laid over it.
#   ./hero.sh video.mp4 overlay.png
# overlay.png is assets/hero-overlay.svg exported at 1200x540 with transparency.
set -e
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
# The mirrored copy extends the sky to the left of the frame. The last half
# second fades into the first so the loop has no visible jump.
ffmpeg -v error -i "$1" -i "$2" -filter_complex "
[0:v]crop=720:402:0:2,fps=20,scale=984:550:flags=lanczos,format=yuv444p,split[a][b];
[b]hflip[m];[m][a]hstack,crop=1200:540:604:0,split[h][t];
[t]trim=0.5:6,setpts=PTS-STARTPTS,fps=20,settb=AVTB[main];
[h]trim=0:0.5,setpts=PTS-STARTPTS,fps=20,settb=AVTB[head];
[main][head]xfade=transition=fade:duration=0.5:offset=5[v];
[v][1:v]overlay=format=auto,format=rgba[o];
color=white:1200x540,format=gray,trim=end_frame=1,geq=lum='255*clip(18.5-hypot(max(abs(X-599.5)-581.5,0),max(abs(Y-269.5)-251.5,0)),0,1)',loop=-1:1[mask];
[o][mask]alphamerge=shortest=1" "$tmp/%03d.png"
img2webp -loop 0 -d 50 -lossy -q "${Q:-72}" -m 4 "$tmp"/*.png -o "$(dirname "$0")/assets/hero.webp"
