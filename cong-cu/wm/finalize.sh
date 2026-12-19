#!/bin/bash
# Chờ từng bản render xong -> đóng dấu "Mạnh Hải & AI" lên ảnh + video, chép vào thư mục dự án
S=/tmp/claude-0/s/133469750996/scratchpad; cd $S
fin(){ k=$1; d=$2; vn=$3
  until grep -q "done $k" render_done.txt 2>/dev/null; do sleep 30; done
  rm -rf $d/anh-phoi-canh; python3 wm/wm.py dir img_$k $d/anh-phoi-canh
  [ $k = qm2 ] && { rm -rf $d/anh-chi-tiet; python3 wm/wm.py dir det_qm2 $d/anh-chi-tiet; }
  ffmpeg -y -loglevel error -framerate 25 -i fr_$k/f%05d.jpg -i wm/wm1080.png -filter_complex "[0][1]overlay=0:0" \
    -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart $d/video/$vn.mp4
  ffmpeg -y -loglevel error -i $d/video/$vn.mp4 -vf scale=1600:900 -c:v libx264 -preset slow -crf 27 \
    -pix_fmt yuv420p -movflags +faststart $d/video/$vn-nhe.mp4
  echo "wm $k" >> wm/done.txt
}
rm -f wm/done.txt
fin qv /home/user/phoi-canh-kcn-que-vo-qvmr bay-toan-canh-que-vo
fin vung /home/user/phoi-canh-vung-kcn bay-toan-vung-kcn
fin qm2 /home/user/phoi-canh-kcn-que-vo bay-toan-canh-kcn
fin ns /home/user/phoi-canh-kcn-nam-son-hap-linh bay-toan-canh-nshl
echo ALL >> wm/done.txt
