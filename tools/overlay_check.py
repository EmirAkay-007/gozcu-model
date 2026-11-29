"""Rastgele karelerde etiket kutularını çizip 4x4 mozaik kaydeder (göz kontrolü).

Her karenin sol üstünde hedefin 80x80 px çevresi 2x büyütülmüş olarak gösterilir.
Kullanım:  python tools/overlay_check.py data/raw/halmstad overlay.jpg [tohum]
"""
import sys, os, glob, random
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from halmstad_labels import load_labels
root, out = sys.argv[1], sys.argv[2]
random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 0)
tiles = []
for cls in ["DRONE", "BIRD", "AIRPLANE", "HELICOPTER"]:
    vids = sorted(glob.glob(os.path.join(root, f"Data/Video_V/V_{cls}_*.mp4")))
    for vid in random.sample(vids, 4):
        lab = load_labels(vid.replace(".mp4", "_LABELS.mat"))[cls]
        idx = [i for i, b in enumerate(lab) if len(b)]
        if not idx: continue
        i = random.choice(idx)
        cap = cv2.VideoCapture(vid); cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, fr = cap.read(); cap.release()
        if not ok: continue
        for x, y, w, h in lab[i]:
            x, y, w, h = map(int, (x - 1, y - 1, w, h))  # MATLAB 1-tabanlı
            cv2.rectangle(fr, (x - 2, y - 2), (x + w + 2, y + h + 2), (0, 0, 255), 1)
            cx, cy = x + w // 2, y + h // 2
            z = fr[max(0, cy - 40):cy + 40, max(0, cx - 40):cx + 40]
            z = cv2.resize(z, (160, 160), interpolation=cv2.INTER_NEAREST)
            fr[0:160, 0:160] = z
        cv2.putText(fr, f"{os.path.basename(vid)} f{i}", (170, 20), 0, 0.6, (0, 255, 255), 2)
        tiles.append(cv2.resize(fr, (320, 256)))
rows = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles) - len(tiles) % 4, 4)]
cv2.imwrite(out, np.vstack(rows)); print("yazildi", out, len(tiles))
