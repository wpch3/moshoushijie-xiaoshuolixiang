#!/bin/bash
# 自愈：确保原片与风格参照帧存在（沙盒回合间未入库文件会丢失）
# 用法：bash 仙凡有别_爽版重置/tools/ensure_style_refs.sh
set -e
cd "$(dirname "$0")/../.."
mkdir -p qa_review/frames
if [ ! -f orig_video.mp4 ]; then
  git show "origin/main:痛！——仙凡有别，你会如何选择！.mp4" > orig_video.mp4
fi
python3 -c "import cv2" 2>/dev/null || pip install --quiet --break-system-packages opencv-python-headless
if [ ! -f qa_review/frames/t0002.jpg ]; then
  python3 - << 'PYEOF'
import cv2
v = cv2.VideoCapture('orig_video.mp4')
secs = [0,1,2,3,5,12,18,20,21,22,25,30,40,50,60,70,75,77,80,90,100,110,120,130,140,150,160,170,180]
for sec in secs:
    v.set(cv2.CAP_PROP_POS_MSEC, sec*1000)
    ok, fr = v.read()
    if ok:
        cv2.imwrite(f'qa_review/frames/t{sec:04d}.jpg', fr, [cv2.IMWRITE_JPEG_QUALITY, 90])
print("frames restored")
PYEOF
fi
echo "frames: $(ls qa_review/frames | wc -l)"
