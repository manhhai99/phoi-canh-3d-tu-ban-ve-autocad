#!/bin/bash
# Render lại bản vùng: ảnh + video (chú thích, watermark, nhạc)
S=/tmp/claude-0/s/133469750996/scratchpad; D=/home/user/phoi-canh-3d-tu-ban-ve-autocad/du-an/phoi-canh-vung-kcn; PORT=8790
cd $S; export NODE_PATH=$(npm root -g)
python3 - <<'PY'
import re,json,unicodedata
def slug(s):
    s=s.replace('Đ','D').replace('đ','d'); s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')
s=open('/home/user/phoi-canh-3d-tu-ban-ve-autocad/du-an/phoi-canh-vung-kcn/index.html').read(); a=s.index('const VIEWS={'); b=s.index('};',a)
V=re.findall(r"'([^']+)':\[([-\d., ]+)\]",s[a:b])
L=[dict(n=f'{i+1:02d}-{slug(n)}',v=[float(x) for x in v.split(',')]) for i,(n,v) in enumerate(V)]
n=len(L)
L.append(dict(n=f'{n+1:02d}-hoang-hon-toan-canh',v=L[0]['v'],l='Hoàng hôn'))
L.append(dict(n=f'{n+2:02d}-buoi-sang-{slug(V[1][0])}',v=L[1]['v'],l='Buổi sáng'))
json.dump(L,open('/tmp/claude-0/s/133469750996/scratchpad/g/list_vung2.json','w'),ensure_ascii=False);print(len(L))
PY
rm -rf g/img; PORT=$PORT node shot2.js g/list_vung2.json g/img > g/log_img.txt 2>&1 &
rm -rf g/fr; mkdir -p g/fr; F=$((168*25)); C=$(( (F+2)/3 ))
for i in 0 1 2; do st=$((i*C)); en=$(( (i+1)*C-1 )); [ $i = 2 ] && en=$F
  PORT=$PORT node fly.js 1920 1080 25 $S/g/fr $st $en > g/log_fly_$i.txt 2>&1 & done
wait
echo frames $(ls g/fr | wc -l) >> g/render_done.txt
rm -rf g/frl; N=$(ls g/fr | wc -l); C=$(( (N+3)/4 ))
for i in 0 1 2 3; do python3 lbl/lbl.py g/fr g/frl $((i*C)) $(( (i+1)*C )) > g/log_lbl_$i.txt 2>&1 & done
python3 music/synth2.py 168.04 music/nen3.wav &
wait
ffmpeg -y -loglevel error -framerate 25 -i g/frl/f%05d.jpg -i music/nen3.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -af "highpass=f=40,loudnorm=I=-20:TP=-2:LRA=7" -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart $D/video/bay-toan-vung-kcn.mp4
ffmpeg -y -loglevel error -i $D/video/bay-toan-vung-kcn.mp4 -vf scale=1600:900 -c:v libx264 -preset slow -crf 27 -pix_fmt yuv420p -c:a copy -movflags +faststart $D/video/bay-toan-vung-kcn-nhe.mp4
ffmpeg -y -loglevel error -i music/nen3.wav -af "highpass=f=40,loudnorm=I=-20:TP=-2:LRA=7" -ar 44100 -b:a 192k $D/video/nhac-nen.mp3
rm -rf $D/anh-phoi-canh; python3 wm/wm.py dir g/img $D/anh-phoi-canh
echo ALL >> g/render_done.txt
