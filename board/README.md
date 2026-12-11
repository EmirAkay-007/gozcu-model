# board/ — UNO Q üzerinde çalışan algı uygulaması ve ölçüm kiti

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
| `perception.py` | **Algı uygulaması:** kaynak → gökyüzü maskesi → adaylar → LiteRT sınıflandırıcı → takip → JSON (aşağıda) |

Ön işleme sözleşmesi: giriş `float32 [batch,3,S,S]`, değerler 0..1, gri kırpıntı 3 kanala kopyalanır,
normalizasyon yok. Çıkış `[batch,4]` softmax; sınıf sırası `manifest.json` içindeki `class_names`.

## Algı uygulaması (`perception.py`)

Tam hattı kartta çalıştırır ve sonunda kare/s, gecikme ve aşama sürelerini (p50/p95) yazar; kartın
gerçek hızını ölçmenin en doğrudan yolu budur. Model kodla gelmez, `v1-model` Release'indedir:

```bash
source .venv-board/bin/activate
gh release download v1-model -D models/v1
python board/perception.py --source klip.mp4 --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --stride 3 --out sonuc.jsonl
```

Görüntü kaynağı `--source` ile seçilir: video dosyası (`--realtime` ile kamera hızında oynatılır),
`/dev/video0` (USB kamera) ya da laptop kamerasının Wi-Fi yayını. Laptopta kamerayı yeniden
sıkıştırmadan (MJPEG olduğu gibi) yayınlamak için:

```bash
ffmpeg -f v4l2 -input_format mjpeg -video_size 1280x720 -framerate 30 -i /dev/video0 \
       -c:v copy -f mpjpeg -listen 1 http://0.0.0.0:8090/cam.mjpg
```

ve kartta `--source http://<laptop-ip>:8090/cam.mjpg`. Canlı kaynakta uygulama yalnız en yeni kareyi
işler; yetişemediği kareleri atar, gecikme kuyrukta birikmez.

Çıkış `--out` ile: `-` (standart çıktı), `udp://ip:port` ya da `dosya.jsonl`. Her kare bir JSON satırı;
alan adları mesaj sözleşmesindeki gibidir (`G_FPS`, `G_LAT_MS`, `G_TEMP`, `G_NTRK`, izler için `Tk_*`).
MCU'ya Bridge çıkışı, MCU tarafındaki biçim netleşince eklenecek.
