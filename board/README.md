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
`/dev/video0` (USB kamera) ya da laptop kamerasının Wi-Fi yayını. Laptopta kamerayı 10 fps MJPEG
olarak yayınlamak için:

```bash
v4l2-ctl -d /dev/video0 -c exposure_dynamic_framerate=0 -c power_line_frequency=1
while true; do
  ffmpeg -hide_banner -loglevel warning -f v4l2 -input_format mjpeg -video_size 1280x720 -framerate 30 -i /dev/video0 \
         -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t\,0.099)'" -fps_mode vfr \
         -c:v mjpeg -q:v 3 -f mpjpeg -listen 1 http://0.0.0.0:8090/cam.mjpg
  sleep 0.5
done
```

ve kartta `--source http://<laptop-ip>:8090/cam.mjpg`. Neden böyle:

- **10 fps:** kart saniyede 10 kare çözer, 30 değil; laptop kameraları 720p MJPEG'i genelde yalnız
  30 fps verir (Dell G15'te doğrulandı), o yüzden kareler laptopta seçilir. `-c:v copy` ile `-r 10`
  kare atmaz (30 fps çıkar), bu yüzden yeniden kodlanır; laptop için hafif bir yük.
- **`select` + `-fps_mode vfr`, `-r 10` değil:** ffmpeg kamerayı açıp istemciyi beklerken zaman damgaları
  akar; `-r 10` bağlanma anında bu boşluğu kopya karelerle doldurur (30 s beklemede ~300 kopya kare).
  `select` en az 0,099 s arayla kare seçer, `vfr` boşluğu doldurmaz.
- **Döngü:** `-listen 1` tek istemciye hizmet eder ve bağlantı kopunca ffmpeg kapanır.
- Ölçülen (Dell G15, kapalı alan): 10 kare/s, ~0,8 Mbit/s. İlk bağlanmada `EOI missing, emulating`
  uyarısı ve bağlantı kapanınca `Broken pipe` satırları normaldir.

Canlı kaynakta uygulama yalnız en yeni kareyi işler; yetişemediği kareleri atar, gecikme kuyrukta
birikmez.

Varsayılan ayar kart hız raporundaki (12 Aralık) seçilen ayardır: en çok 8 aday (`--max-cands`),
aday üretimi yarım çözünürlükte (`--cand-scale 2`), 3 iş parçacığı (`--threads`). Eski davranış için
`--max-cands 64 --cand-scale 1 --threads 4`. Canlı kaynak koparsa ya da `--timeout-ms` (1000) boyunca
kare gelmezse uygulama kapanmaz, 0,5 s aralıklarla yeniden bağlanır ve izleri sıfırlayıp devam eder;
bu sürede JSON çıkmaz (MCU'nun "algı verisi bayat" watchdog'u devreye girer). Ctrl+C ile
durdurulunca da özet yazılır.

Çıkış `--out` ile: `-` (standart çıktı), `udp://ip:port`, `dosya.jsonl` ya da `bridge`. Her kare bir JSON
satırı; alan adları mesaj sözleşmesindeki gibidir (`G_FPS`, `G_LAT_MS`, `G_TEMP`, `G_NTRK`, izler için `Tk_*`).

### MCU'ya: `--out bridge`

UNO Q'nun Bridge'i üzerinden (`arduino-router`, `/var/run/arduino-router.sock`, MessagePack-RPC),
App Lab'in Python ortamı gerekmeden (`board/bridge_out.py`, `msgpack` paketi). İki bildirim gider,
ikisi de tam sayılarla; MCU tarafı gozcu-gcs'teki `mcu/gozcu_link.h`:

| Ad | Ne zaman | İçerik |
|---|---|---|
| `gozcu_hb` | 20 Hz, ayrı iş parçacığından | sayaç: "MPU yaşıyor" (MCU'da 150 ms watchdog) |
| `gozcu_trk` | her işlenen karede | kare, iz sayısı, en tehlikeli izin ID, CLS, AZ×100, EL×100, PX×10, TAU×100 (MCU'da 350 ms "bayat" watchdog) |

Router ya da sketch yoksa algı durmaz; bağlantı 0,5 s aralıklarla yeniden denenir. Kartta, sketch
çalışırken bağlantıyı denemek için:

```bash
python board/bridge_out.py --check            # sketch gozcu_trk'yi kaydetmiş mi? sonra 3 s heartbeat
python board/bridge_out.py --fake-threat 12   # kamerasız: yaklaşan bir dron, τ 10 -> 0 s, sonra iz yok
python board/bridge_out.py --fake-threat 12 --from above   # yukarıdan: MCU alçalmayı seçer
python board/bridge_out.py --fake-threat 12 --from left    # soldan: sağa döner; --from below: tırmanır
python board/perception.py --source http://<laptop-ip>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --out canli.jsonl
```

`--check` beklenen çıktı: `gozcu_trk: the sketch answered` ve `heartbeats: ~60 sent, 0 failed`.

`--fake-threat` dronu varsayılan olarak sağdan getirir (AZ +10°, EL +2°: MCU sola döner);
`--from left` soldan getirir (AZ −10°, EL +2°: MCU sağa döner); `--from above` yukarıdan (AZ 0°,
EL +10°: MCU alçalır, uçak eve göre 70 m'nin altındaysa bunu asgari irtifa yüzünden reddeder);
`--from below` aşağıdan (AZ 0°, EL −10°: MCU tırmanır, hava hızı 12 m/s'nin altındaysa reddeder).
Dört yön, LED'lerin dört kenarını sırayla gösterir. Her koşu saate bağlı yeni bir iz kimliği (1000–9999) kullanır ve
ilk satırda yazar: MCU karara bağladığı bir kimliğe bir daha öneri yapmaz, aynı kimlikle ikinci koşu
öneri görmezdi.

### Gecikme ölçümü: `--latency-roi`

gozcu-gcs'teki `mcu/latency_test` sketch'iyle birlikte: MCU, D8'deki LED'i rastgele aralıklarla
yakıp söndürür; algı her karede LED'in bölgesinin parlaklığını (`gozcu_lat`) gönderir; MCU kendi
saatiyle "LED değişti → MPU gördü" süresini ölçer (kamera, Wi-Fi, çözme, algı, Bridge; hepsi).

```bash
python board/perception.py --source http://<laptop-ip>:8090/cam.mjpg --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --snapshot kare.jpg
# kare.jpg'de 100 px'lik ızgaradan LED'in yerini oku, sonra:
python board/perception.py --source http://<laptop-ip>:8090/cam.mjpg --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --latency-roi X,Y,W,H --out gecikme.jsonl
```

100 değişimden sonra (~2 dk) App Lab'in monitöründe `LATENCY ... p50 ... p95 ... worst ...` satırı çıkar.
