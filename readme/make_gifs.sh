#!/bin/sh
# The README's GIFs, cut from the game's own gameplay clips with ffmpeg.
# Run from the repo's top folder:  sh readme/make_gifs.sh   (FF=path/to/ffmpeg if it is not on the PATH)
#   readme/trailer.gif     about 1.3 s of every chapter, in order, 600 px wide
#   readme/ch01..12.gif    4.5 s of each chapter, 320 px wide, for the story grid
FF=${FF:-ffmpeg}
PAL="split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle"

# where each chapter's 4.5 s starts (seconds into mars-crash-clip-NN.mp4)
CH="01:1.0 02:2.5 03:2.0 04:1.5 05:0.5 06:2.5 07:1.0 08:2.0 09:0.5 10:1.0 11:2.5 12:2.5"
for c in $CH; do
  n=${c%%:*}; t=${c#*:}
  "$FF" -hide_banner -loglevel error -y -ss "$t" -t 4.5 -i "mars-crash-clip-$n.mp4" \
    -vf "hqdn3d=2:2:4:4,fps=10,scale=320:-1:flags=lanczos,$PAL" -loop 0 "readme/ch$n.gif"
done

# the trailer: a 1.3 s cut from each chapter (start times below), joined in story order
TR="01:2.0 02:3.5 03:4.0 04:2.0 05:0.5 06:4.5 07:1.8 08:2.5 09:0.5 10:1.5 11:2.8 12:3.5"
IN=""; FIL=""; i=0
for c in $TR; do
  n=${c%%:*}; t=${c#*:}
  IN="$IN -ss $t -t 1.3 -i mars-crash-clip-$n.mp4"
  FIL="$FIL[$i:v]fps=10,scale=600:-1:flags=lanczos,setsar=1[v$i];"
  i=$((i+1))
done
LIST=""; j=0; while [ $j -lt $i ]; do LIST="$LIST[v$j]"; j=$((j+1)); done
"$FF" -hide_banner -loglevel error -y $IN \
  -filter_complex "${FIL}${LIST}concat=n=$i:v=1:a=0,hqdn3d=2:2:4:4,$PAL" -loop 0 readme/trailer.gif
