"""Halmstad (Svanström vd.) MATLAB groundTruth .mat etiketlerini MATLAB'sız okur.

mcos-decoder'ın düşük seviyeli MAT5 akış okuyucusunu kullanır ama hücreleri
kendimiz yorumlarız: groundTruth.LabelData tablosu sütun-öncelikli saklanır;
her etiket sınıfı (AIRPLANE/BIRD/DRONE/HELICOPTER) için N kare boyunca birer
double hücre vardır: (0,0) = hedef yok, (k,4) = k adet [x y w h] kutu.
mcos-decoder'ın hazır load_groundtruth() fonksiyonu görünür-bant videolarda
çok kutulu kareleri atlayıp kareleri kaydırdığı için KULLANILMIYOR.
"""
from __future__ import annotations
import scipy.io
import numpy as np
from mcos_decoder.stream import MatStream

CLASS_NAMES = ("AIRPLANE", "BIRD", "DRONE", "HELICOPTER")
_MX_DOUBLE, _MX_CHAR = 6, 4


def _cells(path, frame_depth=5):
    fw = scipy.io.loadmat(str(path))["__function_workspace__"].tobytes()
    out = []

    def walk(e, d):
        if e.type_id == 14 and d == frame_depth:
            dims = cls = data = None
            for c in e.children:
                if c.type_id == 6 and cls is None:
                    cls = int(c.as_array()[0] & 0xFF)
                elif c.type_id == 5 and dims is None:
                    dims = tuple(int(v) for v in c.as_array())
                elif c.type_id in (9, 2, 4, 16) and data is None and c.payload_size > 0:
                    data = c
            out.append((cls, dims, data))
            return
        for c in e.children:
            walk(c, d + 1)

    for top in MatStream(fw, skip_header=8).walk():
        walk(top, 0)
    return out


def load_labels(path):
    """dict: sınıf adı -> N uzunluğunda liste; her eleman (k,4) ndarray [x,y,w,h], k>=0.

    Doğrulanmış yapı (285 görünür-bant dosyası): her kare için önce bir zaman
    damgası hücresi, ardından sınıf sırasıyla (AIRPLANE, BIRD, DRONE, HELICOPTER)
    art arda 4 double hücre gelir. Dörtlü olmayan double koşuları meta veridir.
    """
    cells = _cells(path)
    names = []
    for cls, dims, data in cells:
        if cls == _MX_CHAR and data is not None:
            s = bytes(data.payload).decode("latin-1").replace("\x00", "")
            if s.upper() in CLASS_NAMES and s.upper() not in names:
                names.append(s.upper())
    k = len(names)
    runs, cur = [], []
    for cls, dims, data in cells:
        if cls == _MX_DOUBLE and dims is not None and len(dims) == 2 and (dims == (0, 0) or dims[1] == 4):
            cur.append((dims, data))
        else:
            if cur:
                runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    out = {nm: [] for nm in names}
    for run in runs:
        if len(run) != k:
            continue
        for nm, (dims, data) in zip(names, run):
            r = dims[0]
            if r == 0:
                out[nm].append(np.zeros((0, 4)))
                continue
            a = data.as_array()
            if a.size != r * 4:
                raise ValueError(f"{path}: beklenmeyen veri boyu {a.size} != {r}x4")
            out[nm].append(a.reshape((4, r)).T.copy())  # MATLAB sütun-öncelikli
    return out
