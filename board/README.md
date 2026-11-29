# board/ — UNO Q üzerinde çalışan ölçüm kiti

Bu klasördeki kod **kartta** çalışır; PyTorch veya Ultralytics gerektirmez.
Ayrıntılı adımlar arkadaş kılavuzunda (gozcu_kart_testi_v0.pdf). Kısaca, repo kökünden:

```bash
bash board/setup.sh                                   # .venv-board + numpy, OpenCV, LiteRT, ONNX Runtime
gh release download v0-board-test -D models/v0        # modeller kodla gelmez, Release'te durur
nohup bash board/run_all.sh > run.log 2>&1 &          # ~10-15 dk; sonuç results/<kart>_<tarih>.tar.gz
```

| Dosya | Görev |
|---|---|
| `bench_cls.py` | Her model / iş parçacığı / batch için gecikme (p50, p95, ms/kırpıntı) ve laptopla eşlik (parity) |
| `bench_pipeline.py` | Kamerasız: 1080p JPEG çözme, gri, aday üretici, kırpma süreleri ve kare başına toplam tahmini |
| `sysinfo.sh` | Frekans, sıcaklık, yük, çalışan süreçler (ölçüm koşulları) |
| `run_all.sh` | Hepsini sırayla çalıştırır ve sonuçları paketler |

Ön işleme sözleşmesi: giriş `float32 [batch,3,S,S]`, değerler 0..1, gri kırpıntı 3 kanala kopyalanır,
normalizasyon yok. Çıkış `[batch,4]` softmax; sınıf sırası `manifest.json` içindeki `class_names`.
