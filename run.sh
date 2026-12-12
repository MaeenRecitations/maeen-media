#!/bin/bash
cd /home/user/w/bqbuild; mkdir -p out
one(){ b=${1%.png}; o=out/$b.mp4; [ -s $o ] && return; export MASK=panels/mask-$b.png TINT=panels/tint-$b.png
 case $b in *-2pm) bash mk.sh /mnt/project-files/instagram/motion-library/nature/13-desert-rocks-clouds.mp4 col png/$1 /mnt/project-files/instagram/sound-v3/library/16-rimal-desert-wind.wav $o.tmp.mp4;;
 *) bash mk.sh /mnt/project-files/instagram/motion-library/nature/19-mountain-snow-peak.mp4 snow png/$1 /mnt/project-files/instagram/sound-v4/library/23-thalj-snow-hush.wav $o.tmp.mp4;; esac && mv $o.tmp.mp4 $o && echo done $b; }
export -f one
ls png | sort | xargs -P 1 -I{} bash -c 'one {}'
echo ALLDONE
