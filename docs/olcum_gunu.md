# Gözcü: çekim ve ölçüm günü

Kartla çalışabileceğimiz tek oturum. Amaç: taahhüt edilen ölçümleri ve demo videosunun ham
çekimlerini **tek seferde, eksiksiz** almak. Kurgu ve yazı sonra karta ihtiyaç duymadan yapılır.
Her bölümün sonunda **kaydedilecekler** yazıyor; gün bitmeden hepsi Drive'a.

Sıra, sketch'i en az kez değiştirecek şekilde: önce ölçüm sketch'i (A), sonra ana sketch (B).
Tahmini süre: A ~45 dk, B ~65 dk, C ~30 dk.

> **18 Aralık güncellemesi:** A1, B1, B1b, B3, B3b ve kurulum fotoğrafları geldi. Kalanlar en sondaki
> **E** bölümünde, sırasıyla (~1–1,5 sa).

## 0. Önceden hazır olacaklar

- [ ] İki repoda `git pull`; kartta `pip install -r board/requirements.txt` (`.venv-board`).
- [ ] Ana sketch App Lab'de derleniyor, `python board/bridge_out.py --check` geçiyor.
- [ ] Ölçüm sketch'i için App Lab'de ayrı bir app: sketch klasörüne `mcu/latency_test/latency_test.ino`,
      `mcu/latency_test/latency_meter.h` ve `mcu/gozcu_link.h` yan yana.
- [ ] Demo için **yaklaşan hedef videosu**: Halmstad `V_DRONE_001` (Emir telefona atacak), tam ekran oynatılacak.
- [ ] Ekran kaydı programı (SITL haritası ve YKİ için) ve ayrı bir telefonla masayı çekecek kamera.
- [ ] Laptop kamera ayarı ve yayın döngüsü (`gozcu-model/board/README.md`), bir terminalde açık:

```bash
v4l2-ctl -d /dev/video0 -c exposure_dynamic_framerate=0 -c power_line_frequency=1
while true; do
  ffmpeg -hide_banner -loglevel warning -f v4l2 -input_format mjpeg -video_size 1280x720 -framerate 30 -i /dev/video0 \
         -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t\,0.099)'" -fps_mode vfr \
         -c:v mjpeg -q:v 3 -f mpjpeg -listen 1 http://0.0.0.0:8090/cam.mjpg
  sleep 0.5
done
```

Aşağıda `<LAPTOP-IP>` laptopun `hostname -I` ile görülen ilk adresi. Kart komutları `~/gozcu-model`
içinde, `.venv-board` açıkken.

## A. Ölçüm sketch'i ile (`latency_test`)

App Lab'de ölçüm app'ini çalıştır; monitörde `latency test: ready` görünmeli.

### A1. Canlı algı hızı (60 s)

Telefonda gökyüzü videosu tam ekran, kameranın 30–40 cm önünde.

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --duration 60 --out canli_60s.jsonl
```

Kaydedilecek: terminaldeki ÖZET (kare/s, gecikme, `total` p50/p95, en uzun çıkış aralığı), `canli_60s.jsonl`.

### A2. Kameradan karara gecikme (~3 dk)

Kamerayı breadboard'daki **D8 LED'ine** çevir; LED karede net, büyükçe görünsün (10–20 px yeter).

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --snapshot kare.jpg
```

`kare.jpg`'de 100 px'lik ızgaradan LED'in yerini oku (ör. LED 610–630 ve 330–350 arasında →
`610,330,20,20`). Sonra:

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --out gecikme.jsonl \
       --latency-roi X,Y,W,H
```

Monitörde 5 s'de bir `status:` satırı akar. `LED levels (off .., on ..)` iki sayı arasında en az 20
fark olmalı; `not ready` yazıyorsa ROI yanlış ya da LED sönük. ~2 dk sonra:
`LATENCY camera->MCU over 100 switches: p50 .. ms, p95 .. ms, worst .. ms; missed ..`

Kaydedilecek: monitör çıktısının tamamı (`gecikme_monitor.txt`), `gecikme.jsonl`, `kare.jpg`,
ve LED'in kamerada yanıp söndüğü 10 s'lik bir telefon videosu (yöntemi göstermek için).

### A3. Güvenli mod: Linux donunca (10 tekrar)

A2'deki `perception.py` çalışırken, kartta **ikinci** bir terminalde:

```bash
P=$(pgrep -f "board/perception.py" | head -1); echo "perception pid $P"
for i in $(seq 10); do kill -STOP $P; sleep 2; kill -CONT $P; sleep 4; done
```

Her donmada monitörde iki satır beklenir: `SAFE MODE: MPU silent, ~150 ms after its last heartbeat`
ve `SAFE MODE: perception stale, ~350 ms ...`. D5 LED'i yanar, sonra söner.

### A4. Güvenli mod: kamera donunca (10 tekrar)

`perception.py` çalışmaya devam ederken, **laptopta** ikinci bir terminalde:

```bash
for i in $(seq 10); do pkill -STOP -f "ffmpeg.*cam.mjpg"; sleep 2; pkill -CONT -f "ffmpeg.*cam.mjpg"; sleep 6; done
```

Her donmada yalnız `SAFE MODE: perception stale, ~350 ms ...` beklenir (heartbeat sürer).
Kartta `kaynak koptu, yeniden bağlanılıyor...` / `kaynak geri geldi` satırları normal.

Kaydedilecek: A3 ve A4'ün monitör çıktısı (`guvenli_mod_monitor.txt`), D5'in yandığı kısa bir video.

## B. Ana sketch ile: demo çekimleri

Ana app'teki sketch, gozcu-gcs'teki `mcu/sketch/sketch.ino` olmalı (13 Aralık sürümü; yer
istasyonuna durum, öneri ve olay metinlerini gönderen sürüm). App Lab'de sketch klasörüne
`sketch.ino`'yu ve yanına `mcu/`'dan `avoid.h`, `avoid.cpp`, `gozcu_link.h`'yi kopyala, yükle.
Seri monitörde `gozcu mcu basladi` ve 5 s'de bir `hb/s ... otopilot var ARM acik` beklenir.

Ana app'i çalıştır. HITL düzenini her zamanki gibi kur (SITL + mavlink-router + kart + YKİ); uçağı
`tools/sitl_auto.py` ile AUTO'da uçur. ARM anahtarı ARM. Ekran kaydını (SITL haritası + YKİ) başlat,
telefonla masayı (kamera, telefon ekranı, LED'ler) çek. Her çekimin başında saati ya da çekim
numarasını sesli söyle: kurguda eşlemek için.

Her tehdidi uçak karenin **düz kenarındayken** başlat (`sitl_auto.py`'nin yazdığı `hdg` birkaç
saniyedir sabit): köşede yatış 45°'yi aşar ve MCU o anda her manevrayı zarf dışı (`G_WHY 1`) diye
reddeder. Kenarlar 2 km olduğu için bu, zamanın ~%4'ü.

### B1. Kamerasız kaçınma (yedek çekim, mutlaka)

```bash
python board/bridge_out.py --fake-threat 12
```

Beklenen: τ ~10 s'ye inince yön LED'leri yanar, SITL'de uçak döner, hedef "geçince" (+1 s) AUTO'ya döner.
İlk satır iz kimliğini yazar (`track id ...`). Her koşu yeni kimlik alır: MCU karara bağladığı bir
kimliğe bir daha öneri yapmadığı için B3 ve B3b'nin de öneri görmesi buna bağlı.

### B2. Gerçek zincir: yaklaşan hedef

Telefonda yaklaşan hedef videosu (`V_DRONE_001`), kameranın önünde. Kartta:

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --out demo_b2.jsonl
```

Beklenen: τ ≤ 10 s'de öneri; AUTO modunda LED + SITL'de kaçınma; YKİ'de Gözcü'nün durumu ve öneri.
(Ana sketch izleri, `Tk_*`, henüz göndermiyor: YKİ'nin iz tablosu boş kalır; durum, öneri ve olay
günlüğü görünür.) Her videoyla 2–3 kez.

### B3. Ret: ARM anahtarı INHIBIT

Anahtar INHIBIT, B1'i tekrarla. Beklenen: orta LED (D8, ret) yanar, uçak dönmez, YKİ'de
"switch on INHIBIT".

### B3b. Ret: zarf dışı, asgari irtifa

Taahhüt edilen hedef "zarf dışı önerilerin tamamının reddi"; INHIBIT yalnız anahtarı gösterir, bu
madde MCU'nun uçuş zarfı denetimini kartta gösterir. Anahtarı yeniden **ARM** yap. Laptopta
`sitl_auto.py`'yi Ctrl+C ile durdur ve alçakta yeniden başlat (uçak inmeden yeni göreve geçer):

```bash
.venv/bin/python -E tools/sitl_auto.py --alt 60
```

Uçak ~40 s'de iner. Ekrandaki `alt` ~60 m'de durunca ve uçak düz kenardayken kartta:

```bash
python board/bridge_out.py --fake-threat 12 --from above
```

Beklenen: hedef yukarıdan geldiği için MCU alçalmayı seçer ama reddeder (60 − 40 = 20 m, asgari
30 m'nin altında): orta LED (D8) yanar, uçak alçalmaz, YKİ'de "refused: below minimum altitude"
(`G_WHY 2`). Sonra `sitl_auto.py`'yi `--alt` olmadan yeniden başlat (100 m) ve B4'e geç.
(Bu akış 12 Aralık'ta ArduPlane 4.7.3 SITL'de MCU kodunun bilgisayar sürümüyle denendi: 60 m'de
yukarıdan tehdit `G_WHY 2` ve D8; 100 m'ye dönünce aynı tehdit kabul, D9+D10.)

### B4. Watchdog: MPU durunca

B2 çalışırken `perception.py`'yi Ctrl+C ile durdur. Beklenen: D5 yanar, YKİ'de "Faults: MPU silent" ve
"perception stale" görünür; yeniden başlatınca söner.

Kaydedilecek: ekran kayıtları, telefon videoları, `demo_b2.jsonl`, YKİ'nin kayıtları (masaüstündeki
"Gözcü GCS logs" klasörü), SITL/MAVProxy log'ları.

## C. Yayın için: fotoğraflar ve dosyalar (~30 dk)

Yarışma kılavuzu jüri puanının 35'ini anlatım, kod ve devre şeması ile malzeme listesine veriyor ve
her aşamanın fotoğraf ya da videoyla gösterilmesini istiyor. Bunların karta bağlı olanları bugün
alınmazsa sonradan alınamaz. Bütün dosyalar `edeler_` ile başlasın: küçük harf, Türkçe karakter ve
boşluk yok (kılavuz kuralı).

**Fotoğraflar** (yatay, iyi ışıkta, arka plan sade; telefonla yeterli):

- [ ] `edeler_kapak.jpg`: düzeneğin tamamı tek karede (kart, breadboard, kamera, telefon, ekranda
      SITL ve YKİ). Kapak görseli olacak; en özenli fotoğraf bu.
- [ ] `edeler_kablolama_ust.jpg`: breadboard ve kartın pinleri yukarıdan, hangi kablonun hangi pine
      gittiği okunacak kadar yakın.
- [ ] `edeler_kart_yakin.jpg`: UNO Q'nun yakın çekimi, bağlı pinler görünür.
- [ ] `edeler_led_tirman.jpg`, `_alcal`, `_sol`, `_sag`, `_ret`, `_guvenli_mod`: her LED durumu için
      bir kare (B1, B3, B3b, B4 sırasında çekilebilir).
- [ ] `edeler_anahtar.jpg` ve `edeler_usb_ttl.jpg`: ARM/INHIBIT anahtarı ve USB-TTL bağlantısı.
- [ ] `edeler_hitl_masa.jpg`: masa düzeni ve ekran (SITL haritası + YKİ) aynı karede.

**Dosyalar:**

- [ ] **App Lab app'inin ZIP'i**: ana app (ölçüm app'i değil) App Lab'den dışa aktarılsın ya da app
      klasörü ZIP'lensin; adı `edeler_app_lab_v1.zip`. Hub'a *ADD ARDUINO APP* ile yüklenecek. ZIP
      açılabilir olsun, gereksiz dosya içermesin, içinde parola ya da anahtar olmasın.
- [ ] **Parça kontrolü**: malzeme listesindeki her parça kartta gerçekten kullanılan parçayla aynı
      mı (LED renkleri, direnç değerleri, anahtar tipi, USB-TTL modeli, hub)? Farkları not et.
- [ ] **Devre şeması kontrolü**: `docs/devre/edeler_devre_semasi.png`'yi breadboard'la karşılaştır.
      Her LED doğru pinde ve uzun bacağı (anot) pin tarafında mı; anahtar D3 ile GND arasında mı; CP2102'nin
      TXD'si D0'a, RXD'si D1'e, GND'si GND'ye mi gidiyor, besleme pini boşta mı? Farkları not et.

## D. Çıkmadan önce

- [ ] A1 ÖZET, A2 LATENCY satırı, A3/A4 SAFE MODE satırları bir metin dosyasında
- [ ] Bütün `.jsonl`, `kare.jpg`, monitör çıktıları, ekran kayıtları ve videolar Drive'da
- [ ] C bölümündeki fotoğraflar ve App Lab ZIP'i Drive'da
- [ ] Ana sketch kartta yüklü bırakıldı

## E. Son gün (18–19 Aralık): kalanlar, sırasıyla (~1–1,5 sa)

13–17 Aralık çalışmasından eksik kalanlar. Önce ölçümler: taahhüt edilen hedeflerden üçü (A2–A4) hâlâ
boş.

### E0. Güncelle, iki kablo değişikliği (~5 dk)

```bash
cd ~/gozcu-gcs && git pull        # laptopta
cd ~/gozcu-model && git pull      # kartta (bridge_out.py'ye --from left/below geldi)
```

- **D7 ↔ D9:** UNO Q'da D7 ve D9 kablolarının yerini değiştir. Neden: kablolama notuna göre kart 2'de D7
  sol altta, D9 sağ üstte; sketch D7'yi sağ üstte, D9'u sol altta bekliyor. Bu bir ayna görüntüsü:
  kart hangi yöne çevrilse dört manevradan ikisi yanlış kenarı yakar. Değişiklikten sonra, kart 2 satır 1
  yukarıda olacak şekilde bakıldığında: D6 sol üst, D7 sağ üst, D8 orta, D9 sol alt, D10 sağ alt.
- **D5'e LED:** kart 1'deki LED D4'e bağlı ve hiçbir sketch D4'ü kullanmıyor (gecikme testi D8'i,
  güvenli mod D5'i yakar). D4 kablosunu UNO Q'dan ve 19. satırdan çıkar; 22. satır (D5) ile 19. satır
  arasına kısa bir jumper tak. Böylece aynı LED ve 330 Ω direnç D5'te olur; analizörün CH4'ü yine D5'i
  görür. (Yeni bir LED takmak daha kolaysa: 22. satır → 330 Ω → LED'in uzun bacağı, kısa bacak → GND.)

### E1. A2–A4: gecikme ve güvenli mod (~20 dk)

Ölçüm sketch'ini (`mcu/latency_test/`) yükle; A2, A3, A4'ü yukarıdaki gibi yap. A2'de kamera D8'e
(kart 2'nin ortası) bakar. Beklenen monitör satırları:

```
LATENCY camera->MCU over 100 switches: p50 .. ms, p95 .. ms, worst .. ms; missed ..
SAFE MODE: MPU silent, ~150 ms after its last heartbeat          (A3, her donmada)
SAFE MODE: perception stale, ~350 ms ...                         (A3 ve A4)
```

Kaydedilecek: `gecikme_monitor.txt`, `gecikme.jsonl`, `kare.jpg`, `guvenli_mod_monitor.txt` (monitör
çıktısının tamamı, kopyala-yapıştır yeter).

### E2. Ana sketch ve LED fotoğrafları (~20 dk)

Ana sketch'i yeniden yükle (`mcu/sketch/sketch.ino` + `mcu/`'dan üç dosya). HITL açık, uçak 100 m'de
AUTO'da, anahtar ARM. Kart 2 her fotoğrafta aynı açıdan, satır 1 yukarıda. Kartta:

| Komut | Beklenen LED'ler | YKİ'de | Fotoğraf |
|---|---|---|---|
| `python board/bridge_out.py --fake-threat 12 --from right` | sol kenar: D6 + D9 | `turn left, executing` | `edeler_led_sol.jpg` |
| `... --from left` | sağ kenar: D7 + D10 | `turn right, executing` | `edeler_led_sag.jpg` |
| `... --from above` | alt kenar: D9 + D10 | `descend, executing` | `edeler_led_alcal.jpg` |
| `... --from below` | üst kenar: D6 + D7 | `climb, executing` | `edeler_led_tirman.jpg` |
| anahtar INHIBIT, `... --from right` | orta: D8 | `refused: switch on INHIBIT` | `edeler_led_ret.jpg` |
| herhangi bir komut bittikten ~1 s sonra | D5 | `Safe mode: MPU silent` | `edeler_led_guvenli_mod.jpg` |

Bir kenar beklenenden farklıysa (ör. sola dönüşte üst kenar) fotoğrafa geçme, haber ver.

### E3. Gerçek zinciri Halmstad klibiyle yeniden çek (~5 dk)

17 Aralık çekimi çalıştı (öneri #13 ve #14), ama telefonda YouTube videoları oynatıldı: başkasının
görüntüsü yayındaki demo videosunda izinsiz kullanılamaz. Aynı düzen, telefonda `V_DRONE_001` tam
ekran, ekran kaydı + telefonla masa:

```bash
python board/perception.py --source http://<LAPTOP-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --out demo_halmstad.jsonl \
       --duration 60
```

Beklenen: τ ≤ 10 s'de öneri, LED'ler ve SITL'de dönüş; çıkışta artık `FATAL: exception not rethrown`
yazmamalı (yazarsa haber ver).

### E4. Gönderilecekler

- **Kartta:** `~/gozcu-model/` içindeki 13–19 Aralık `.jsonl` dosyaları (özellikle 17 Aralık
  çekiminin `demo_*.jsonl`'u ve `demo_halmstad.jsonl`), E1'in dosyaları. Laptoptan almak için:
  `scp 'arduino@gozcum.local:gozcu-model/*.jsonl' .`
- **Laptopta:** `~/Masaüstü/Gözcü GCS logs/` içindeki 13–19 Aralık dosyaları: YKİ'nin oturum
  kayıtları, olay günlüğü ve Gözcü değerleri bunlarda (kayıt varsayılan olarak açık).
- E2'nin fotoğrafları ve E3'ün ekran kaydı ile telefon videosu.
