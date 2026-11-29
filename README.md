# gozcu-model

Gözcü (Arduino UNO Q algıla-ve-kaçın) için kırpıntı sınıflandırıcısının eğitim deposu.
Mimari: aday üretimi (OpenCV) → kırpıntı → INT8 YOLO11n-cls → Kalman/τ → MCU'ya öneri.

## Dizin yapısı
```
tools/
  env_check.py         ortam + GPU + 1 epoch sentetik YOLO-cls duman testi
  halmstad_labels.py   Halmstad .mat (MATLAB groundTruth) etiket okuyucu, MATLAB gerektirmez
  check_halmstad.py    görünür-bant videolarını doğrular, data/manifests/halmstad_v.csv yazar
  overlay_check.py     etiket kutularını kareler üzerine çizip göz kontrolü mozaiği üretir
data/                  (git dışı) raw/ = ham veri, manifests/ = video listeleri, crops/ = kırpıntılar
```

## Veri kaynakları ve lisanslar
| Kaynak | Lisans / koşul | Kullanım |
|---|---|---|
| Halmstad drone-detection-dataset (Svanström vd.) | CC0-1.0 (YouTube kaynaklı 49 uçak/helikopter klibi hariç tutulmalı: üçüncü taraf içerik) | dron, kuş, hava aracı |
| Amazon AOT | CDLA-Permissive-1.0 | kuş, hava aracı, arka plan |
| Drone-vs-Bird (WOSDETC) | Veri kullanım sözleşmesi, araştırma amaçlı | dron (kuşlar etiketsiz) |

## Not
`mcos-decoder` paketinin hazır `load_groundtruth()` fonksiyonu görünür-bant videolarında
çok kutulu kareleri atlayıp kare hizasını bozduğu için kullanılmaz; `tools/halmstad_labels.py`
paketin yalnızca düşük seviyeli MAT5 okuyucusunu kullanır.
