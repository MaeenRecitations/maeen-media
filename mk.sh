#!/bin/bash
# nature glass tawassul Reel: <clip> <grade col|bw> <text.png> <bed.wav> <out.mp4>
C=$1; G=$2; T=$3; A=$4; O=$5; EC=/mnt/project-files/instagram/motion-library/end-cards/end916_overlay.png
case $G in snow) GR="eq=contrast=1.06:saturation=.35,colorchannelmixer=rr=.76:gg=.72:bb=.56,vignette=PI/4,curves=r='0/0.016 1/1'";; bw) GR="eq=contrast=1.04,colorchannelmixer=rr=.8:gg=.8:bb=.74,vignette=PI/5";; warm) GR="eq=contrast=1.06:saturation=.6,colorchannelmixer=rr=.77:gg=.72:bb=.58,vignette=PI/4";; *) GR="eq=contrast=1.06:saturation=1.05,colorchannelmixer=rr=.72:gg=.72:bb=.68,vignette=PI/4";; esac
ffmpeg -nostdin -y -loglevel error -i $C -loop 1 -framerate 30 -t 18 -i ${MASK:-mask.png} -loop 1 -framerate 30 -t 18 -i ${TINT:-tint.png} \
 -loop 1 -framerate 30 -t 18 -i seal.png -loop 1 -framerate 30 -t 18 -i $T -loop 1 -framerate 30 -t 18 -i $EC -stream_loop -1 -i $A -filter_complex \
"[0:v]trim=0:18,setpts=PTS-STARTPTS,fps=30,scale=1080:1920,$GR,format=rgb24,setsar=1,split[b0][b1];\
[b1]gblur=sigma=14,format=rgba[bl];[1:v]format=gray[mk];[bl][mk]alphamerge[gl];[b0][gl]overlay=format=auto[g0];\
color=black:s=1080x1920:r=30:d=18,format=rgba,colorchannelmixer=aa=0.6,fade=in:st=14.9:d=0.8:alpha=1[sc];\
[3:v][4:v]overlay=format=auto[tx];[2:v]format=rgba[tn];[tn][tx]overlay=format=auto,format=rgba,fade=out:st=14.9:d=0.6:alpha=1[pg];\
[g0][pg]overlay=format=auto[p1];[p1][sc]overlay=format=auto[p2];[5:v]format=rgba,fade=in:st=15.0:d=0.6:alpha=1[ec];[p2][ec]overlay=format=auto,format=yuv420p,setsar=1[v];\
[6:a]atrim=0:18,asetpts=PTS-STARTPTS,aresample=48000,highpass=f=120,afade=in:st=0:d=1.2,afade=out:st=15:d=3[au]" \
 -map "[v]" -map "[au]" -t 18 -r 30 -c:v libx264 -preset slow -crf 16 -maxrate 12M -bufsize 24M -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
