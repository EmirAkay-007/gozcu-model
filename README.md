# gozcu-model

Gözcü (Arduino UNO Q algıla-ve-kaçın) için kırpıntı sınıflandırıcısının eğitim deposu.
Mimari: gökyüzü maskesi → aday üretimi (OpenCV) → kırpıntı → YOLO11n-cls (LiteRT FP32, batch 8;
INT8 dron recall'unu düşürdüğü için elendi) → Kalman/τ → MCU'ya öneri.

## Dizin yapısı
```
gozcu/                 eğitimde VE kartta ortak kullanılan kod (tek kod yolu = eğitim/çalışma farkı yok)
  crop.py              aday etrafından kırpıntı: pencere = clamp(4 x nesne, 32, 256) px -> 128x128 gri
  candidates.py        referans aday üretici v0 (top-hat / black-hat, tek kare; isteğe bağlı gökyüzü maskesi)
  sky.py               E5: gökyüzü maskesi, adayları ufkun üstüyle sınırlar (gri kare, ~1.6 ms @1280x720)
  track.py             E5: takip (Kalman, 2/3 onay, 3 kayıpta silme) ve sözleşmedeki Tk_* alanları, τ dahil
  classify.py          kırpıntı ön işleme (eğitimle birebir) ve LiteRT sınıflandırıcı (kartta)
  pipeline.py          tek kare algı hattı: maske -> adaylar -> sınıflandırıcı -> takip
tools/
  env_check.py         ortam + GPU + 1 epoch sentetik YOLO-cls duman testi
  halmstad_labels.py   Halmstad .mat (MATLAB groundTruth) etiket okuyucu, MATLAB gerektirmez
  check_halmstad.py    görünür-bant videolarını doğrular, data/manifests/halmstad_v.csv yazar
  overlay_check.py     etiket kutularını kareler üzerine çizip göz kontrolü mozaiği üretir
  build_crops_halmstad.py  E2: Halmstad -> oturum bazlı bölünmüş 4 sınıflı kırpıntı seti
  preview_crops.py     kırpıntı setinden sınıf x boyut mozaiği
  eval_cls.py          E3+: boyut dilimli hedef recall'u, gökyüzü/doku yanlış alarmı, eşik tablosu, karışıklık matrisi
  make_folds.py        E4-1: train'i oturum bazında k parçaya böler; her parça için out-of-fold veri seti (sembolik bağ)
  apply_exclude.py     E4-1: hariç tutma listesini uygular, ör. halmstad_v0 - exclude_v1 = halmstad_v1 (sembolik bağ)
  eval_sky.py          E5: gökyüzü maskesi Halmstad'daki etiketli hedeflerin kaçını içeride bırakıyor
  run_video.py         E5: bir videoda aday + sınıflandırıcı (+ --track ile takip), kare kare; CSV, özet, işaretli kareler
  export_board.py      E6a: LiteRT INT8/FP32 + ONNX dönüşümü, kart için örnek paketi ve manifest
                       (.venv-export'ta çalışır, kurulum: requirements-export.txt başlığı)
board/                 UNO Q üzerinde çalışan algı uygulaması (perception.py) ve ölçüm kiti (bkz. board/README.md)
configs/
  e3_v0.yaml           ilk eğitim (yolo11n-cls, imgsz 96, küçük hedefe göre augmentasyon, cls_pw=0.5)
  e4_fold.yaml         E4-1 out-of-fold modelleri: v0 tarifi, veri ve ad komut satırından
  e4_full.yaml         E4-1: v0 tarifi + erken durdurma kapalı (60 epoch), veri ve ad komut satırından
data/                  raw/ = ham veri, crops/ = kırpıntılar (ikisi de git dışı)
  manifests/           git'te: halmstad_v.csv (video listesi), exclude_v1.csv (çıkarılan kırpıntılar ve nedeni)
```

## Veri kaynakları ve lisanslar
| Kaynak | Lisans / koşul | Kullanım |
|---|---|---|
| Halmstad drone-detection-dataset (Svanström vd.) | CC0-1.0 (YouTube kaynaklı 49 uçak/helikopter klibi hariç tutulmalı: üçüncü taraf içerik) | dron, kuş, hava aracı |
| Amazon AOT | CDLA-Permissive-1.0 | kuş, hava aracı, arka plan |
| Drone-vs-Bird (WOSDETC) | Veri kullanım sözleşmesi, araştırma amaçlı | dron (kuşlar etiketsiz) |

## Sınıflar
`dron`, `kus`, `hava_araci` (uçak + helikopter), `arka_plan` (aday üreticinin yanlış alarmları). Tüm kırpıntılar gri.

## Not
`mcos-decoder` paketinin hazır `load_groundtruth()` fonksiyonu görünür-bant videolarında
çok kutulu kareleri atlayıp kare hizasını bozduğu için kullanılmaz; `tools/halmstad_labels.py`
paketin yalnızca düşük seviyeli MAT5 okuyucusunu kullanır.
