#!/bin/bash
cd /home/user/w/bqbuild; mkdir -p out
two(){ b=${1%.jpg}; o=out/$b.mp4; [ -s $o ] && return; export MASK=panels/mask-$b.png TINT=panels/tint-$b.png HOLD=$(python3 -c "import json;print(json.load(open('hold.json'))['$1'])"); P=pngP/$b
 case $b in *-2pm) bash mk2.sh /mnt/project-files/instagram/motion-library/nature/13-desert-rocks-clouds.mp4 col $P-head.png $P-b1.png $P-b2.png /mnt/project-files/instagram/sound-v3/library/16-rimal-desert-wind.wav $o.tmp.mp4;;
 *) bash mk2.sh /mnt/project-files/instagram/motion-library/nature/19-mountain-snow-peak.mp4 snow $P-head.png $P-b1.png $P-b2.png /mnt/project-files/instagram/sound-v4/library/23-thalj-snow-hush.wav $o.tmp.mp4;; esac && mv $o.tmp.mp4 $o && echo done2 $b hold $HOLD; }
export -f two
python3 -c "import json;[print(f) for f in sorted(json.load(open('hold.json')))]" | xargs -P 1 -I{} bash -c 'two {}'
echo ALLDONE
