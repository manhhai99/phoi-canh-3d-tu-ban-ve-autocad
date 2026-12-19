#!/bin/bash
S=/tmp/claude-0/s/133469750996/scratchpad; cd $S
export NODE_PATH=$(npm root -g)
run(){ # key dir port video_name
  k=$1; d=$2; port=$3; vn=$4
  (cd $d && python3 -m http.server $port >/dev/null 2>&1 & echo $! > $S/srv_$k.pid)
  sleep 2
  rm -rf $S/img_$k; PORT=$port node shot2.js list_$k.json $S/img_$k > $S/log_img_$k.txt 2>&1 &
  IP=$!
  if [ "$k" = "qm2" ]; then PORT=$port node shot2.js detail.json $S/det_qm2 > $S/log_det.txt 2>&1 & DP=$!; fi
  rm -rf $S/fr_$k; mkdir -p $S/fr_$k
  N=$(python3 -c "
import re;s=open('$d/index.html').read();a=s.index('const FLY=[');b=s.index('];',a);print(re.findall(r'\[(\d+),',s[a:b])[-1])")
  F=$((N*25)); C=$(( (F+2)/3 ))
  for i in 0 1 2; do st=$((i*C)); en=$(( (i+1)*C-1 )); [ $i = 2 ] && en=$F
    PORT=$port node fly.js 1920 1080 25 $S/fr_$k $st $en > $S/log_fly_${k}_$i.txt 2>&1 & done
  wait
  mkdir -p $d/video
  ffmpeg -y -loglevel error -framerate 25 -i $S/fr_$k/f%05d.jpg -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart $d/video/$vn.mp4
  ffmpeg -y -loglevel error -i $d/video/$vn.mp4 -vf scale=1600:900 -c:v libx264 -preset slow -crf 27 -pix_fmt yuv420p -movflags +faststart $d/video/$vn-nhe.mp4
  kill $(cat $S/srv_$k.pid)
  echo "done $k" >> $S/render_done.txt
}
rm -f $S/render_done.txt
run qv /home/user/phoi-canh-kcn-que-vo-qvmr 8771 bay-toan-canh-que-vo
run vung /home/user/phoi-canh-vung-kcn 8772 bay-toan-vung-kcn
run qm2 /home/user/phoi-canh-kcn-que-vo 8773 bay-toan-canh-kcn
run ns /home/user/phoi-canh-kcn-nam-son-hap-linh 8774 bay-toan-canh-nshl
echo ALL >> $S/render_done.txt
