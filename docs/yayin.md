# Gözcü: küçük İHA'lar için kamerayla algıla-ve-kaçın (yayın metni)

> **Durum: TASLAK (12 Aralık 2026).** 13 bölümlük plan, yarışma kılavuzunun önerdiği sıraya göre
> (problem → çözüm → çalışma prensibi → yapım aşamaları → bağlantılar → yazılım mantığı → testler →
> sonuç). Yazılan bölümler `[YAZILDI]`; diğerlerinin altında içerik notları ve açık sorular var.
> Yayından önce bu dosyada ne `İçerik notları` ne de `Yayından önce` / `doğrulanmalı` kalmalı.

## Bu dosya nasıl kullanılır

- **Tek kaynak burası.** Arduino Project Hub'a İngilizce (zorunlu; ayrı dosya `docs/yayin_en.md`),
  maker.robotistan.com'a Türkçe (e-postayla, Word/PDF) buradan gider. Önce Türkçe biter.
- **Her sayının kaynağı yazılır.** Kaynak bir dosya, bir betiğin çıktısı ya da ölçüm günü kodudur
  (`[A1]` … `[B4]`, bkz. `docs/olcum_gunu.md`). Kaynağı olmayan sayı metne girmez.
- **Durum etiketleri:** `[KARTSIZ]` şimdi yazılabilir · `[ÖLÇÜM]` ölçüm gününü (17–18 Ara) bekler ·
  `[KISMEN]` metni şimdi, sayıları/görselleri sonra · `[YAZILDI]` metin taslağı hazır; içinde kalan
  `Yayından önce` notları kapanınca yayına girer.
- **Dürüstlük kuralı:** tutmayan hedef (ör. ≥ 8 Hz) gizlenmez; ölçülen değer, nedeni ve ne
  yapılabileceği yazılır.

| # | Bölüm | Durum | Beklenen girdi |
|---|---|---|---|
| 1 | Özet ve demo videosu | `[ÖLÇÜM]` | B1/B2 çekimleri, kurgu |
| 2 | Problem | `[YAZILDI]` | yeni SHT-İHA'nın transponder hükmü |
| 3 | Çözüm ve mimari: "Yapay zekâ önerir, mikrodenetleyici karar verir" | `[YAZILDI]` | diyagramın görsel hali (Hub) |
| 4 | Yapım aşamaları | `[KISMEN]` | her aşama için bir görsel |
| 5 | Donanım, malzeme listesi ve devre şeması | `[KISMEN]` | jumper ve hub bilgisi, şemanın kablolamayla karşılaştırılması, fotoğraflar |
| 6 | Algı hattı | `[YAZILDI]` | gökyüzü maskesi süresinin kaynağı |
| 7 | Model ve performans | `[KISMEN]` | Dell: boyut dilimi recall'u, karışıklık matrisi, INT8 özeti |
| 8 | MCU karar mantığı | `[YAZILDI]` | ana sketch'in kartta denenmesi (ölçüm günü B) |
| 9 | Test yöntemi | `[KISMEN]` | HITL düzeninin fotoğrafı |
| 10 | Sonuçlar ve taahhüt edilen hedefler | `[ÖLÇÜM]` | A1–A4, B1–B4, Dell değerlendirmesi |
| 11 | Sınırlamalar | `[YAZILDI]` | ölçüm gününden gelecek yeni maddeler |
| 12 | Kendin kur | `[KISMEN]` | HITL'in tam router yapılandırması |
| 13 | Lisans ve atıflar | `[YAZILDI]` | Halmstad veri lisansı, v1 veri setleri |

## Teslim kuralları (yarışma kılavuzu)

**Takvim.** Geliştirme 30 Aralık 2026'da biter; yayın ve değerlendirme 30 Aralık 2026 – 31 Ocak 2027;
sonuçlar 1–8 Şubat 2027. Respect ve görüntülenme puanı yarışma sonundaki **sıraya** göre verildiği
için Hub'a 30 Aralık'ta, ilk gün yayınlamak avantaj.

**Puanlama (100).** Her kriterin bu yazıda nerede karşılandığı:

| Kriter | Puan | Nerede |
|---|---|---|
| Proje anlatımı ve dokümantasyon | 15 | Bütün yazı; her aşamada fotoğraf, şema ya da video |
| Özgünlük ve yaratıcılık | 15 | Bölüm 2, 3: "YZ önerir, MCU karar verir"; tek kamerayla τ |
| Teknik uygulanabilirlik ve çalışan prototip | 20 | Bölüm 1 (video), 9, 10 (HITL ölçümleri) |
| Arduino UNO Q kullanımı | 10 | Bölüm 3 ("UNO Q neden şart?" kutusu) |
| Kod ve devre şeması | 15 | Bölüm 5 (şema), *Code* (iki repo + App Lab ZIP'i) |
| Malzeme listesi (BOM) | 5 | Bölüm 5 (tablo), `edeler_bom.xlsx` |
| Project Hub: Respect / görüntülenme / yorum | 10 / 7 / 3 | Diğer projelere göre sıra; takım üyelerinin yorumları sayılmaz |

**Project Hub (İngilizce).** Alanlar ve buradan neyin gideceği:

- *Title* ve tek cümlelik tanıtım; *Tags*; kapak görseli (`edeler_kapak.jpg`).
- *Team members*; *Work attribution*: dış kaynaktan alınan tasarım, kod, içerik ya da destek (ör.
  Halmstad veri seti, bölüm 13).
- *Devices & Components*: bölüm 5'teki malzeme listesi, kesin model adlarıyla. UNO Q mutlaka listede;
  ürün Robotistan kataloğundaysa bağlantı Robotistan ürün sayfasına; kullanılmayan parça yok.
- *Hardware & Tools*: fiziksel araçlar (havya, multimetre...) ya da "No tools used in this project".
- *Software & Tools*: bölüm 12'deki liste; kütüphane sürümleri açıklamada.
- *Project Description*: bu yazının İngilizcesi, blog yazısı gibi.
- *Code*: iki repo bağlantısı; **App Lab app'inin ZIP'i** (*ADD ARDUINO APP*, adında proje adı ve
  sürüm). Gizli anahtar, parola yok.
- *Downloadable files*: devre şeması, BOM, kampanya sonuçları, ayar dosyaları.
- *Documentation*: demo videosu ve kalıcı, herkese açık bağlantılar.

**maker.robotistan.com (Türkçe, tek e-posta).**

- Konu: `Arduino UNO Q Yarışması – Edeler Takımı – Gözcü Projesi`.
- Sırasıyla: proje adı, takım adı, takım üyeleri, kısa tanıtım, kategori (Yapay Zekâ), cihaz ve
  bileşenler, donanım/araçlar, yazılım ve platformlar (Hub'dakilerle aynı), Hub bağlantısı en sonda.
- Ayrıntılı metin e-postada ya da Word/PDF olarak (bu dosyadan).
- Bütün dosyalar `edeler_` ile başlar; küçük harf, Türkçe karakter ve boşluk yok (ör.
  `edeler_kapak.jpg`, `edeler_devre_semasi.pdf`, `edeler_bom.xlsx`, `edeler_video.mp4`,
  `edeler_app_lab.zip`). Hepsi tek ZIP'te: `edeler_proje_dosyalari.zip`.

---

## 1. Özet ve demo videosu `[ÖLÇÜM]`

**Amaç:** Okuyucu 30 saniyede ne yapıldığını, neden önemli olduğunu ve neyin ölçüldüğünü görsün.

**İçerik notları**
- Tek paragraf özet: UNO Q'nun Linux tarafı (QRB2210) kameradan hava trafiğini bulur, izler ve
  çarpışmaya kalan süreyi (τ) kestirir; mikrodenetleyici (STM32U585) her öneriyi uçuş zarfına göre
  denetler ve otopilota tek komutu o verir. Test: masada kart, SITL'de uçan uçak (HITL).
- Üç-dört öne çıkan sonuç, bölüm 10'daki tablodan (ölçüm gününden sonra seçilecek). Aday:
  kafa kafaya hafif uçakta NMAC 6/6 → 0/6 (SITL kampanyası, bkz. bölüm 10).
- 6,3 kare/s'nin ≥ 8 Hz hedefinin altında kaldığı özette de bir cümleyle söylenir (bölüm 10, 11).
- **Demo videosu (30–60 s), öneri akış:**
  1. 0–5 s: başlık, tek cümle problem.
  2. 5–15 s: masa düzeni (kamera, telefonda yaklaşan hedef videosu, kart, LED'ler) [B2 telefon çekimi].
  3. 15–45 s: bölünmüş ekran: masa | SITL haritası + YKİ. τ düşer, öneri, yön LED'i, uçağın
     dönüşü, hedef geçince AUTO'ya dönüş [B2 ekran kaydı].
  4. 45–60 s: kısa ret (INHIBIT, orta LED) [B3] ve güvenli mod (D5) [B4]; kapanışta repo adresleri.
- Yedek: B2 tutmazsa ana sahne B1 (kamerasız `--fake-threat`) olur ve videoda bu açıkça yazılır.

**Kaynaklar:** `docs/olcum_gunu.md` (B1–B4), seçilen klip Halmstad `V_DRONE_001`.

**Açık:** Videonun barındırılacağı yer (YouTube liste dışı mı?) ve Hub'a gömme biçimi.

---

## 2. Problem `[YAZILDI]`

İnsanlı bir uçakta çarpışmanın son savunma hattı pilotun gözüdür: "gör ve sakın". Pilotsuz bir
uçakta bu gözü bir sistemin taşıması gerekir. Buna *algıla ve kaçın* (detect and avoid, DAA)
deniyor. Görüş hattı ötesine uçan her İHA'nın sorusu aynı: yakınımdaki trafiği nasıl bilirim?

### Elektronik olarak görünmeyen trafik

İlk akla gelen çözüm, hava araçlarının konumlarını yayımladığı kooperatif sistemler: transponder ve
ADS-B. Bunlar yalnız **taşıyanı** gösterir, ve herkes taşımıyor:

- **ABD:** ADS-B Out yalnız belirli hava sahalarında zorunlu: A, B ve C sınıfı sahalar, 48 eyalette
  10.000 ft MSL'nin üstü ve büyük havalimanlarının çevresi (14 CFR 91.225). Elektrik sistemi olmadan
  sertifikalanmış hava araçları, örneğin planörler ve balonlar, bu sahaların bir kısmında ADS-B'siz
  uçabiliyor.
- **Avrupa Birliği:** transponder, yetkili makamın *transponder zorunlu bölge* (TMZ) ilan ettiği
  sahalarda zorunlu (SERA.6005(b)). Planör ve balonlar için de transponder yalnız TMZ'de isteniyor
  (SAO.IDE.135, BOP.BAS.360).
- **Küçük İHA'ların kendisi:** ABD'de Part 107 kapsamındaki küçük İHA'ların ADS-B Out yayını yapması
  yasak (14 CFR 107.53). Gerekçe, çok sayıda İHA'nın ADS-B frekanslarını doyurup insanlı havacılığın
  bu sistemini kör etmesi. Türkiye'de 2016 tarihli SHT-İHA talimatı (2020 değişikliğiyle) Mode-S
  transponder ve "TCAS veya ADS-B benzeri algıla ve sakın sistemini" yalnız 150 kg ve üzeri İHA3
  sınıfı için zorunlu tutuyordu.
- **Kuşlar** hiçbir şey yayımlamıyor.

Yani küçük bir İHA'nın karşılaşabileceği trafiğin önemli bir kısmı (başka küçük İHA'lar, alçakta
uçan hafif hava araçlarının bir kısmı, kuşlar) elektronik olarak görünmez. Onu görmek için hedefin
kendisini algılayan, kooperatif olmayan bir sensör gerekiyor.

### Neden kamera

Radar ve lidar da bu iş için kullanılıyor; ancak bizim değerlendirmemizce küçük bir İHA'nın taşıma ve
güç bütçesine sığmaları zor. Kamera hafif, ucuz ve zaten birçok İHA'da var. Zorluğu başka yerde:

- **Hedef küçük:** çarpışma için zaman varken hedef uzaktadır, yani görüntüde birkaç piksel.
- **Zaman az:** karşı karşıya yaklaşan iki hava aracında karar için yalnız birkaç saniye var
  (bölüm 10'daki kampanyada öneri çarpışmadan ~9 s önce geliyor).
- **Mesafe bilinmiyor:** tek kamera uzaklığı ölçmez; çarpışmaya kalan süre (τ), hedefin görüntüde
  ne hızla büyüdüğünden kestirilmek zorunda.
- **Hesap gömülü:** bütün bunlar uçağın üstünde, küçük bir kartta, gerçek zamanlı çalışmalı.

### Başarı ölçütü

Gözcü'nün sonuçlarını havacılıkta yerleşik bir ölçütle değerlendiriyoruz: **yakın havada çarpışma**
(near mid-air collision, NMAC): iki hava aracı arasındaki mesafenin aynı anda yatayda 500 ft'in
(152,4 m) ve dikeyde 100 ft'in (30,5 m) altına inmesi. Bu eşikler 1969'da FAA'nın NMAC çalışma grubundan geliyor ve
güvenlik modellemesinde hâlâ kullanılıyor. Bölüm 10'daki karşılaşma kampanyası her karşılaşmayı bu
tanımla sayıyor.

### Gözcü'nün yaklaşımı

Gözcü, bu problemi Arduino UNO Q'nun tek kartındaki iki işlemciye bölüyor: Linux tarafı kameradan
hedefleri bulup τ'yu kestiriyor, gerçek zamanlı mikrodenetleyici ise önerilen her manevrayı uçuş
zarfına göre denetleyip otopilota tek komutu o veriyor (bölüm 3). Amaç bir sertifikalı DAA sistemi
değil; küçük bir İHA için bu fikrin bir yarışma kartında, ölçülebilir hedeflerle nasıl
kurulabileceğini göstermek.

**Kaynaklar**

- FAA, *ADS-B Frequently Asked Questions*: <https://www.faa.gov/air_traffic/technology/equipadsb/resources/faq>
- FAA, *Do I Need to Equip?*: <https://www.faa.gov/air_traffic/technology/equipadsb/research/do_i_need_to_equip>
- 14 CFR 91.225: <https://www.law.cornell.edu/cfr/text/14/91.225>
- 14 CFR 107.53: <https://www.law.cornell.edu/cfr/text/14/107.53>; gerekçe, FAA'nın Remote ID
  kuralının önsözü, bölüm XVII: <https://govinfo.gov/link/fr/86/4505>
- Regulation (EU) No 923/2012 (SERA), SERA.6005(b):
  <https://regulatorylibrary.caa.co.uk/923-2012/Content/Regs/01580_SERA6005_Requirements_for_communications_and_SSR_transponder.htm>
- Planör ve balonlar için TMZ (SAO.IDE.135, BOP.BAS.360), EASA Community: <https://www.easa.europa.eu/community/post/67>
- SHGM, SHT-İHA (yayım 22/02/2016, değişiklik 04, 12/07/2020), madde 7(4):
  <https://web.shgm.gov.tr/documents/sivilhavacilik/files/mevzuat/SHT-IHA_Rev-05.pdf>
- NMAC tanımı ve 1969 kökeni: Remote ID for separation provision and multi-agent navigation,
  <https://arxiv.org/pdf/2309.00843>

> **Yayından önce:** SHGM SHT-İHA'yı 30 Temmuz 2026'da baştan yeniledi; transponder/ADS-B hükmünün
> yeni metinde ne olduğu doğrulanmalı (yeni metin bulunamadı, yukarıdaki eski metindir).

---

## 3. Çözüm ve mimari: "Yapay zekâ önerir, mikrodenetleyici karar verir" `[YAZILDI]`

Gözcü'nün güvenlik fikri tek cümleye sığıyor: gökyüzündeki nesneyi bulan yapay zekâ yanılabilir,
bu yüzden uçağa komut veren parça o değildir. Arduino UNO Q'nun iki "beyni" bu ayrımı donanımın
kendisinde kurmayı mümkün kılıyor.

- **MPU (Qualcomm QRB2210, Debian Linux, Python): algı.** Kameradan gelen her karede gökyüzünü
  ayırır, küçük adayları bulur, bir sinir ağıyla sınıflandırır, onları izler ve her iz için
  çarpışmaya kalan süreyi (τ) kestirir. Sonucu yalnızca **raporlar**; uçağa hiçbir şey söylemez.
- **MCU (STM32U585, Zephyr üzerinde Arduino sketch'i): karar.** Raporu okur. Yaklaşan bir tehdit
  varsa manevra önerir, öneriyi uçuş zarfına ve fiziksel ARM/INHIBIT anahtarına göre denetler,
  uygunsa otopilota tek bir komut gönderir. Gözcü'de otopilotla konuşan tek parça budur.

Bu, havacılıkta *run-time assurance* ya da *Simplex mimarisi* diye bilinen yaklaşımın küçük bir
örneği: davranışı tam doğrulanamayan karmaşık bileşen (öğrenen algı), basit ve denetlenebilir bir
çekirdeğin (MCU'daki birkaç kural) arkasında durur. Algı ne kadar yanılırsa yanılsın uçağı uçuş
zarfının dışına, asgari irtifanın altına ya da anahtar INHIBIT'teyken bir manevraya sokamaz.

> **UNO Q neden şart?** Gözcü'nün iki yarısı iki farklı türde bilgisayar istiyor. Algı, Linux
> üzerinde Python, OpenCV ve bir sinir ağı çalıştırabilecek bir işlemci istiyor. Güvenlik kararı ise
> Linux donsa bile çalışmaya devam eden, zamanlaması belirli bir mikrodenetleyici istiyor. UNO Q ikisini
> aynı kartta, arada hazır bir bağlantıyla (Bridge) veriyor. MCU, MPU'yu iki watchdog'la sürekli
> denetliyor ve otopilota giden tek yolu elinde tutuyor (aşağıda). Aynı yapı başka bir donanımla
> ancak iki ayrı kart ve aralarında kendi yazacağımız bir bağlantıyla kurulabilirdi.

```mermaid
flowchart LR
    CAM["Kamera<br/>(testte laptop kamerası,<br/>Wi-Fi üzerinden MJPEG, 10 fps)"] --> MPU
    subgraph UNOQ["Arduino UNO Q"]
        MPU["MPU · QRB2210 · Linux<br/>gökyüzü maskesi → adaylar →<br/>YOLO11n-cls → takip → τ"]
        MCU["MCU · STM32U585<br/>öneri kuralı · uçuş zarfı ·<br/>iki watchdog · kaçınma"]
        MPU -->|"Bridge<br/>gozcu_trk: her karede<br/>gozcu_hb: 20 Hz"| MCU
    end
    SW["ARM/INHIBIT<br/>anahtarı (D3)"] --> MCU
    MCU --> LED["LED'ler<br/>D5–D10"]
    MCU <-->|"MAVLink<br/>Serial1"| FC["Otopilot<br/>ArduPilot<br/>(testte SITL)"]
    FC <-->|"telemetri"| GCS["Yer kontrol<br/>istasyonu"]
```

### MPU'dan MCU'ya: Bridge

UNO Q'da iki işlemci, kartın kendi `arduino-router` servisi üzerinden MessagePack-RPC ile
konuşur. Gözcü bunun yalnız tek yönlü **bildirimlerini** kullanır: bildirim cevap beklemez, böylece
yavaş ya da hiç cevap vermeyen bir MCU algıyı asla bekletmez. MPU tarafında App Lab'in Python
ortamı da gerekmez; `board/bridge_out.py` router'ın soketine doğrudan yazar.

| Bildirim | Ne zaman | İçerik (hepsi `int32`) | MCU'da ne demek |
|---|---|---|---|
| `gozcu_hb` | 20 Hz, ayrı bir iş parçacığından | sayaç | "MPU yaşıyor" |
| `gozcu_trk` | işlenen her karede | kare no, iz sayısı, en tehlikeli izin kimliği, sınıfı, AZ×100, EL×100, piksel boyu×10, τ×100 | "algı taze" ve tehdidin kendisi |

Neden yalnız tam sayı: MessagePack'teki bir ondalıklı sayının MCU tarafında `float`'a nasıl
düştüğüne bağımlı kalmamak için. Açılar yüzde bir dereceye, τ yüzde bir saniyeye yuvarlanıyor; bu
çözünürlük kararlar için fazlasıyla yeterli. Mesajlar küçük: en uzun `gozcu_trk` 39 bayt, kalp
atışı 17 bayt.

MCU'da `mcu/gozcu_link.h` iki adı `Bridge.provide_safe()` ile kaydeder; işleyiciler `loop()`'un iki
geçişi arasında çalışır, yani `loop()` okurken veri değişmez. Tek bir UNO Q tuzağı:
`Bridge.begin()` her çağrıldığında mutex'lerini yeniden kurar. Bu yüzden yalnız bir kez ve
`Monitor.begin()`'den önce çağrılmalı; `gozcu_link::begin()` bunu kendisi gözetiyor.

### İki watchdog ve güvenli mod

MCU, MPU'ya iki ayrı açıdan güvenmeyi bırakabilir:

1. **MPU sustu:** 150 ms boyunca kalp atışı gelmezse (Linux dondu, süreç çöktü).
2. **Algı bayat:** 350 ms boyunca iz raporu gelmezse (kamera dondu, yayın koptu; MPU yaşıyor ama
   görmüyor).

Hangisi olursa olsun MCU güvenli moda geçer: D5 LED'i yanar, yeni öneri yapılmaz. Taahhüt edilen
hedefler 200 ms ve 500 ms; eşikler bilerek bunların altında seçildi ki MCU'nun fark etme süresi de
hedefin içinde kalsın. Kalp atışı 50 ms'de bir geliyor, iz raporu kartta 100–170 ms'de bir; yani
eşikler 3 kayıp kalp atışına ve 2–3 kayıp kareye karşılık geliyor. İki ayrı watchdog olmasının
nedeni, ikinci durumun birincisinden ayırt edilememesi: kamera donduğunda MPU hâlâ kalp atışı
gönderir.

Güvenli moda kaçınmanın ortasında geçilirse uçak hemen geri çevrilmez: kaçınma, MCU'nun aldığı son
τ dolana kadar sürer (bölüm 8). Algıyı kaybetmek, uçağı yeniden hedefin yoluna sokmamalı.

### MCU'dan yere: standart MAVLink

MCU, otopilotun bir seri portuna (Serial1, D0/D1, 115200 baud) bağlı bir MAVLink bileşeni olarak
görünür (bileşen 191). Durumunu, önerilerini ve izleri yalnız standart mesajlarla bildirir
(`NAMED_VALUE_INT/FLOAT`, `STATUSTEXT`, `HEARTBEAT`, `COMMAND_ACK`); özel bir MAVLink lehçesi
derlemek gerekmez, MAVProxy ve QGroundControl da bunları olduğu gibi gösterir. Otopilot bu mesajları
telemetri hattından yer istasyonuna iletir. Yer istasyonu **yalnızca raporlar ve sorar**: mod seçer,
bekleyen bir öneriyi onaylar ya da reddeder, ama kaçınma manevrasını hiçbir zaman kendisi göndermez.
İki taraf yazılı bir sözleşmeye göre geliştirildi:
[docs/message_contract.md](message_contract.md).

**Kod:** `mcu/gozcu_link.h`, `docs/message_contract.md` (gozcu-gcs); `board/bridge_out.py` (gozcu-model).

> **Yayından önce:** Hub mermaid'i işlemiyorsa diyagram PNG/SVG olarak eklenecek (doğrulanmalı).

---

## 4. Yapım aşamaları `[KISMEN]`

Gözcü tek seferde kurulmadı. Her adım bir öncekinin bıraktığı soruyu cevapladı ve her adımın
sonunda bir şey ölçüldü; bir sonraki adımın kararı o ölçümden çıktı. Adımlar iki reponun commit
geçmişinde de bu sırayla duruyor.

### 1. Önce sözleşme ve yer istasyonu (Ekim)

Kartla çalışmaya başlamadan önce, MCU ile yer istasyonunun ne konuşacağı yazılı bir mesaj
sözleşmesine bağlandı (`docs/message_contract.md`). Yer istasyonu buna göre yazıldı ve sözleşmeyi
taklit eden sahte bir Gözcü ile SITL'e karşı denendi. Böylece kart devreye girdiğinde yalnız bir
tarafın gerçek olması gerekiyordu.

### 2. Veri ve model (Kasım)

Halmstad etiketlerini MATLAB gerektirmeden okuyan bir okuyucu, kartla aynı kırpma fonksiyonunu
kullanan bir kırpıntı üreticisi, ilk eğitim ve Gözcü'ye özel bir değerlendirme betiği yazıldı. İlk
modelin hatalarının bir kısmı aslında etiket hatasıydı: arka plan sınıfına etiketsiz kuşlar ve
dronlar karışmıştı. Out-of-fold puanlamayla 430 kırpıntı bulunup çıkarıldı (bölüm 7). Aynı dönemde
modeli kartta ölçecek bir kit ve LiteRT dışa aktarımı hazırlandı.

### 3. Algı hattı ve gerçek görüntü (Aralık başı)

Telefonla çekilen gökyüzü videoları ilk büyük dersi verdi: en kontrastlı adaylar binalardan ve
ağaçlardan geliyor, gerçek bir martıyı listenin dışına itiyordu. Gökyüzü maskesi buradan doğdu.
Ardından takip ve τ, en son da karttaki algı uygulaması (`perception.py`) yazıldı (bölüm 6).

### 4. Kartta hız (12 Aralık)

İlk kart ölçümünde bir karenin işlenmesi 1088 ms (p95) sürüyordu. Aday sayısı 8'e indirildi, adaylar
yarım çözünürlükte aranmaya başlandı, iş parçacığı sayısı 3'e ayarlandı: ~168 ms. Laptop kamerasını
karta 10 fps'de yayınlamanın kopya kare üretmeyen yolu da bu adımda bulundu (bölüm 6, 7).

### 5. Karar tarafı: Python'dan MCU'ya (Aralık)

Kaçınma önce Python'da yazılıp SITL'de uçuruldu, sonra MCU için C++'a çevrildi; iki sürümün her
durumda aynı kararı verdiği testlerle sabitlendi. Ardından MPU'yu MCU'ya bağlayan Bridge bağlantısı
ve kartta gecikmeyle güvenli modu ölçecek ayrı bir sketch yazıldı (bölüm 3, 8).

### 6. Karşılaşma kampanyası (Aralık)

54 sanal karşılaşma iki önemli düzeltme getirdi (bölüm 9, 10):

- **Kaçınma ne zaman biter?** İlk sürüm, iz kameradan çıkınca kaçınmayı bitiriyordu. Dönüş hedefi
  çok erken görüş dışına çıkarıyordu ve uçak, en yakın geçişten ~7 s önce görevine geri verilip
  hedefe doğru dönüyordu. Artık son τ dolana kadar bekleniyor.
- **τ ne zaman gelir?** Kampanyanın ilk τ modeli gerçek algıdan iyimserdi. Algının kendi kuralı
  konunca öneri çarpışmadan yalnız ~5 s önce gelmeye başladı. Büyüme şartı %20'den %10'a indirildi;
  kafa kafaya hafif uçakta öneri ~9 s'ye çıktı, yakın geçiş 6/6'dan 0/6'ya indi.

### 7. Masada HITL ve ölçüm günü (13–18 Aralık)

Kart, Bridge ve MCU kodu, SITL'deki uçakla aynı masada birleştirildi; ölçümler ve demo çekimleri
yapıldı (bölüm 9, 10).

> **Yayından önce (görseller):** her aşama için bir görsel.
> - Aşama 1: yer istasyonu ekran görüntüsü (`docs/screenshots/interface.jpg` var).
> - Aşama 2: eğitim eğrisi ve karışıklık matrisi (Dell'den).
> - Aşama 3: gökyüzü maskesinin bir telefon karesindeki hali, maskeli ve maskesiz aday karşılaştırması.
> - Aşama 4–7: kartın, kablolamanın ve masa düzeninin fotoğrafları (ölçüm günü, arkadaştan).
> - Aşama 6: kampanyadan bir karşılaşmanın SITL haritasındaki izi.

---

## 5. Donanım, malzeme listesi ve devre şeması `[KISMEN]`

**Amaç:** Okuyucu düzeneği kurabilsin; Hub'ın *Devices & Components* listesi buradan çıkar.

**İçerik notları**
- **Parça listesi:** Arduino UNO Q 4 GB; USB-C hub (model adı yazılacak); kamera; 6 LED (5'i manevra ve ret, 1'i güvenli mod) + dirençler;
  ARM/INHIBIT anahtarı; USB-TTL dönüştürücü (MCU Serial1 ↔ laptop'taki mavlink-router); breadboard.
- **Kamera dürüstçe:** Testlerde görüntü, laptop kamerasının Wi-Fi üzerinden 10 fps MJPEG yayınıdır
  (gozcu-model `board/README.md`); demo hedefi telefonda oynatılan videodur. Bu, uçuşa hazır bir
  kamera düzeni değil; bölüm 11'de da yazılır.
- **Pinler:**

  | Pin | Görev |
  |---|---|
  | D6 / D7 | sol üst / sağ üst LED |
  | D8 | orta LED: ret (ölçüm sketch'inde gecikme LED'i) |
  | D9 / D10 | sol alt / sağ alt LED |
  | D3 | ARM anahtarı, `INPUT_PULLUP`, LOW = ARM |
  | D5 | watchdog LED'i, güvenli modda HIGH |
  | D0 / D1 (Serial1) | MAVLink, USB-TTL üzerinden mavlink-router'a, 115200 baud |

  Manevra → LED: tırman D6+D7, alçal D9+D10, sol D6+D9, sağ D7+D10.
- Devre şeması: aşağıda.
- Fotoğraflar ölçüm günü: masa düzeninin tamamı, LED'lerin yakın çekimi, anahtar.

**Kaynaklar:** devir notundaki pin eşlemesi; `mcu/latency_test/latency_test.ino` (D8, D5);
`docs/message_contract.md` (115200 baud gerekçesi).

**Not:** Pin eşlemesi 12 Aralık'ta kesinleşti, LED'ler devrede bu pinlerde; ana sketch
(`mcu/sketch/sketch.ino`) ve `mcu/example.ino` aynı eşlemeyi kullanıyor.

**Doğrulanmalı:** kameranın model adı (testlerde laptop kamerası).


### Malzeme listesi (BOM)

Prototipte gerçekten kullanılan parçalar; yedek alınanlar ve kullanılmayanlar (QRE1113GR ve TCRT5000
sensörleri) listede yok. UNO Q dışındaki parçalar yarışmanın Robotistan malzeme desteğiyle alındı; UNO Q
yarışmanın gönderdiği kart. Aynı liste `docs/bom/edeler_bom.csv`'de; `edeler_bom.xlsx` olarak
*Downloadable files*'a ve Robotistan e-postasının ZIP'ine girer.

| Parça | Adet | Görevi | Bağlantı |
|---|---|---|---|
| Arduino® UNO™ Q - 4 GB | 1 | MPU'da algı, MCU'da karar | [Robotistan](https://www.robotistan.com/arduino-uno-q-4gb-en) |
| Aluminyum Soğutucu Seti (Heat Sink) | 1 set | UNO Q'nun soğutması | [Robotistan](https://www.robotistan.com/aluminum-heat-sink-kit) |
| Raspberry Pi 45W USB-C White Power Adapter | 1 | Kartın beslemesi (USB-C) | [Robotistan](https://www.robotistan.com/raspberry-pi-45w-usb-c-white-power-adapter-en) |
| UGREEN Revodok 105 5'i 1 arada USB-C hub (4K HDMI, SKU 15495) | 1 | Bilgisayara ek USB-A girişleri: CP2102 ve lojik analizör | (Robotistan'da değil; takımın kendi hub'ı) |
| 5 mm Kırmızı Led Paketi (10'lu) | 1 paket (6 LED) | Manevra ve ret (D6–D10), güvenli mod (D5) | [Robotistan](https://www.robotistan.com/5mm-red-led-package-10) |
| 1/4 W 330 R Direnç Paketi (10'lu) | 1 paket (6 direnç) | LED akım sınırlama | [Robotistan](https://www.robotistan.com/14w-330r-resistor-package-10) |
| IC150 4 Feet Medium Toggle Switch | 1 | ARM/INHIBIT (D3) | [Robotistan](https://www.robotistan.com/ic150-4-feet-medium-toggle-switch) |
| Uçak Tipi Toggle Anahtar Emniyet Kapağı (Siyah) | 1 | ARM anahtarının kapağı | [Robotistan](https://www.robotistan.com/ucak-tipi-toggle-anahtar-emniyet-kapagi-siyah) |
| USB 2.0 to TTL UART Module 6 Pin Converter - CP2102 | 1 | MCU Serial1 ↔ bilgisayar (mavlink-router) | [Robotistan](https://www.robotistan.com/usb-ttl-converter) |
| Büyük Boy Breadboard - 830 Pin | 1 | Devre | [Robotistan](https://www.robotistan.com/breadboard-2) |
| Jumper Kablo E-E (M-M) 65'li Karışık Paket | 1 paket | Breadboard bağlantıları (iki jumper paketi karışık kullanıldı) | [Robotistan](https://www.robotistan.com/jumper-kablo-e-e-m-m-65li-karisik-paket) |
| 40 Pin Ayrılabilen Dişi-Erkek F-M Jumper Kablo | 1 paket | Kart pinleri ↔ breadboard | [Robotistan](https://www.robotistan.com/40-pin-ayrilabilen-disi-erkek-f-m-jumper-kablo-100mm) |

**Hub'daki *Hardware & Tools*** (fiziksel araçlar): USB Lojik Analizör - 24 MHz 8 Kanal
([Robotistan](https://www.robotistan.com/usb-lojik-analizor-24-mhz-8-kanal)), bilgisayara Mini USB Güç Aktarım Kablo - 50 cm
([Robotistan](https://www.robotistan.com/mini-usb-cable-50cm)) ile bağlı; UART (D0/D1, CH1–CH2) ve gecikme/güvenli mod
pinlerini (CH3–CH4) doğrulamak için.

> **Yayından önce:**
> - Kartın beslemesi: fotoğraflarda UNO Q siyah bir USB-C kabloyla besleniyor; Raspberry Pi 45W
>   adaptörü mü, doğrulanmalı.
> - Ürün adları sipariş ekranındaki gibi; Hub'da Robotistan'ın İngilizce adları kullanılacak.

### Devre şeması

![Gözcü devre şeması](devre/edeler_devre_semasi.png)

Şema bölüm başındaki pin tablosundan çizildi; kaynağı `docs/devre/devre_semasi.py` (Python,
`schemdraw`), çıktıları aynı klasörde SVG, PNG ve PDF. PDF, *Downloadable files*'a ve Robotistan
ZIP'ine `edeler_devre_semasi.pdf` olarak girer. Her LED 330 Ω dirençle sürülür; 3,3 V lojikte LED
başına akım yaklaşık 4 mA. ARM anahtarı D3 ile GND arasında, pull-up MCU'nun içinde
(`INPUT_PULLUP`). CP2102'nin besleme pini bağlanmaz; yalnız RX, TX ve GND.

> **Yayından önce:** şema karttaki gerçek kablolamayla karşılaştırılacak (ölçüm günü, `olcum_gunu.md`
> C bölümündeki parça kontrolü). Fark çıkarsa betik düzeltilip yeniden çalıştırılacak.

---

## 6. Algı hattı `[YAZILDI]`

Zorluk şu: çarpışma için zaman varken hedef uzaktadır, yani görüntüde birkaç piksel. 1280×720'lik
bir kareyi tam kare çalışan bir dedektöre vermek için küçültmek gerekir; 640 piksele küçültmek 4
piksellik bir hedefi 2 piksele indirir. Gözcü bu yüzden işi ikiye bölüyor: ucuz klasik görüntü
işleme tam çözünürlükte **nerede bakılacağını** buluyor, sinir ağı yalnız o küçük parçalara
**ne olduğunu** soruyor. Her karede sırayla:

| # | Aşama | Kod | Ne yapar |
|---|---|---|---|
| 1 | Gökyüzü maskesi | `gozcu/sky.py` | Adayları ufkun üstüyle sınırlar |
| 2 | Adaylar | `gozcu/candidates.py`, `gozcu/pipeline.py` | Gökte küçük, kontrastlı lekeleri bulur; en çok 8 |
| 3 | Kırpıntı | `gozcu/crop.py` | Her adayın çevresini tam çözünürlükten keser |
| 4 | Sınıflandırıcı | `gozcu/classify.py` | dron / kuş / hava aracı / arka plan |
| 5 | Takip ve τ | `gozcu/track.py` | Kareler arasında kimlik, açı, çarpışmaya kalan süre |

Bütün hat renk değil gri ton kullanıyor: kapalı havada gök mavi değil gri, renk güvenilir bir
ipucu değil. Aynı kod hem laptopta (eğitim ve değerlendirme) hem kartta çalışıyor; değişen yalnız
sınıflandırıcının çalıştırıcısı. Eğitimdeki ve karttaki girdi böylece birebir aynı kalıyor.

### 1. Gökyüzü maskesi

İlk telefon çekimlerinde (İstanbul, 11 Aralık) en kontrastlı noktaların çoğu binalardan, ağaçlardan
ve ufuk çizgisinden geliyordu. Bunlar hem yanlış alarm üretiyor hem de aday listesini doldurup
gökteki gerçek bir martının sınıflandırıcıya hiç ulaşmamasına yol açıyordu. Maske bunu ucuza çözüyor:

1. Kare ~160 piksel genişliğe küçültülür; bu ölçekte nokta hedefler kaybolur, maskeyi bozamaz.
2. "Yer", Otsu eşiğinin altında kalan **ve** dokulu bölgeler ile çok dokulu bölgelerdir (5×5'lik
   yerel standart sapmayla). İkinci koşul parlak bina cephelerini yakalar.
3. "Gökyüzü", yer olmayan ve görüntünün **üst kenarına bağlı** bölgedir. Yerdeki parlak bir duvar
   üst kenara bağlanamadığı için gökyüzü sayılmaz.
4. Gökyüzünün içinde kalan delikler (bulut kenarları) gökyüzüne katılır; maske, ufkun hemen
   üstündeki bir hedef kesilmesin diye biraz genişletilir.

1280×720'lik karede ~1,6 ms sürüyor. Bedeli de var: ufkun altında, yer zemininde uçan
hedefler aranmıyor; maske düz uçuşu ve ileri bakan kamerayı varsayıyor (bölüm 11).

### 2. Adaylar

Morfolojik *top-hat* gökten açık, *black-hat* gökten koyu küçük lekeleri öne çıkarıyor (açık renkli
bir dron, koyu bir kuş). Eşik sabit değil: yanıt haritasının yalnız gökyüzü piksellerinden
hesaplanan medyanı + 6 × (ölçeklenmiş) mutlak sapma, en az 12. Yerdeki dokunun yüksek yanıtı eşiği
yukarı itip gökteki küçük hedefleri bastırmasın diye. Kalan bağlı bileşenler yanıt gücüne göre
sıralanıyor; büyük olanlar (ufuk çizgisi, ağaç sırası, direk) nokta hedef olmadığı için atılıyor.

Kartta iki hız ayarı yapıldı (12 Aralık ölçümü, bölüm 7):

- **Yarım çözünürlük:** adaylar yarım boyutlu karede, yarıya inmiş çekirdeklerle aranıyor. Aynı
  piksel boyundaki hedefler yakalanıyor, aday üretimi ~3 kat hızlanıyor. Kırpıntılar yine tam
  kareden alındığı için sınıflandırıcının gördüğü değişmiyor.
- **En çok 8 aday:** sınıflandırıcı 8'lik sabit bir batch'le çalışıyor; 8 aday karede tam bir
  çağrı demek.

İkisinin birlikte bedeli: eski ayara (64 aday, tam çözünürlük) göre 2–4 piksellik kuşlar
kaybolabiliyor ve martı izleri parçalanabiliyor; kaybolan izlerin çoğu ise bulut ve çatı kaynaklı
yanlış alarm (bölüm 7, 11).

### 3. Kırpıntı

Her adayın çevresinden kare bir pencere kesiliyor: kenarı nesnenin 4 katı, ama en az 32 en çok 256
piksel. Böylece 5 piksellik bir kuşun da çevresinden bağlam kalıyor, yakındaki bir helikopter
gereksiz büyümüyor. Pencere karenin dışına taşarsa dolgu yapılmıyor, pencere içeri kaydırılıyor:
kenar piksellerini çoğaltmak yalnız kenardaki adaylarda görülen yapay bir desen üretirdi, model bunu
sınıf ipucu sanabilirdi. Sonuç 128×128 gri bir kırpıntı. Eğitim veri seti de **aynı fonksiyonla**
üretildi.

### 4. Sınıflandırıcı

YOLO11n-cls, 96×96 girişle, 4 sınıf: dron, kuş, hava aracı (uçak ve helikopter) ve arka plan (aday
üreticinin yanlış alarmları). Kartta LiteRT ile FP32 çalışıyor; INT8 dron recall'unu düşürdüğü için
elendi (bölüm 7). Küçük ama önemli bir ayrıntı: 128'den 96'ya küçültme eğitimdeki dönüşümle piksel
piksel aynı olsun diye Pillow'un bilinear yöntemiyle yapılıyor. OpenCV ile küçültmek küçük farklar
doğuruyor ve test kırpıntılarında tahminlerin %1,4'ünü değiştiriyordu.

### 5. Takip ve τ

Tek karelik işaretlerin çoğu bulut boşluğu ya da silüet; gerçek hedef ardışık karelerde görünür.
Takipçi, tespitleri kimlikli izlere çeviriyor:

- **Açı uzayında Kalman:** her tespit pikselden kamera açılarına (AZ, EL) çevriliyor; durum açı ve
  açısal hız. Eşleştirme Mahalanobis uzaklığıyla, %99'luk kapıyla; boyutu iki kattan fazla değişen
  bir tespit aynı ize bağlanmıyor.
- **Doğum ve onay:** yeni iz yalnız sınıflandırıcının "hedef" olasılığı ≥ 0,9 olan bir tespitten
  doğuyor, var olan iz ≥ 0,5 ile sürüyor. Son 3 karenin 2'sinde görülen iz onaylanıyor, arka arkaya
  3 karede görülmeyen siliniyor. Yeni izin kapısı bilerek dar: çarpışma rotasındaki bir hedefin
  görüntüdeki açısal hızı ~0'dır, görüntüde hızla kayan bir hedef tehdit değildir.
- **Sınıf:** iz boyunca sınıf olasılıklarının ortalaması.

**τ, çarpışmaya kalan süre**, hedefin görüntüde ne hızla büyüdüğünden geliyor. Sabit hızla yaklaşan
bir nesnenin görünür boyu s ise τ = 1 / (d ln s / dt). Formül basit, gürültüsü değil: telefon
kliplerindeki ilk sürüm, yaklaşan hiçbir şey yokken karelerin %25–84'ünde τ < 15 s üretiyordu;
7 ile 8 piksel arasındaki tek bir piksellik oynama %14 "büyüme" demekti. Bu yüzden:

- Boy, lekenin alanının karekökü (tam sayı genişlikten daha pürüzsüz).
- Eğim son 1,5 saniyedeki tüm nokta çiftlerinin eğimlerinin medyanı (*Theil-Sen*): lekelerin
  birleşip ayrılmasından doğan sıçramalara dayanıklı.
- τ ancak pencerenin son üçte birindeki boy, ilk üçte birdekinin en az %10 fazlasıysa raporlanıyor.
- İz 1,2 saniyeden kısa, 6'dan az ölçüm içeriyor ya da hedef 10 pikselden küçükse τ "bilinmiyor"
  (−2); büyümüyorsa "yaklaşmıyor" (−1). MCU yalnız pozitif τ'ya bakıyor.

%10'luk eşik bir deneyimin sonucu. Başta %20'ydi; sabit hızla yaklaşan bir hedefte τ ancak gerçek
τ ~5 s'ye inince görünüyordu, MCU'nun "τ ≤ 10 s'de öner" kuralı fiilen 5 saniyeye düşüyordu.
Karşılaşma kampanyasında bu, kafa kafaya gelen hafif uçakta 6 karşılaşmanın 6'sında yakın geçiş
(NMAC) demekti. %10'la τ, gerçek τ ≈ 10,7 s iken görünmeye başlıyor; aynı karşılaşmalarda NMAC 0/6
(bölüm 10). Bilinen kusuru: eğim pencerenin ortalaması olduğu için τ ~0,7 s yüksek çıkıyor.

İzler tehlikeye göre sıralanıyor: önce yaklaşanlar (τ küçükten büyüğe), sonra açısal hızı küçük
olanlar (kerterizi sabit), sonra büyükler. Bridge MCU'ya yalnız en tehlikeli izi taşıyor; algının
kendi JSON çıktısında (kayıt ve hata ayıklama için) en tehlikeli 3 iz var.

### Canlı görüntü

Kartın kamera girişi bu sürümde laptop kamerasının Wi-Fi üzerinden yayınıdır (10 fps MJPEG,
`board/README.md`). Laptop kamerası 720p'yi yalnız 30 fps veriyor, kart ise saniyede ~10 kare
çözebiliyor; kareler bu yüzden laptopta seçiliyor. Bunun bir tuzağı var: ffmpeg'in `-r 10`
seçeneği, istemci bağlanana kadar biriken zaman boşluğunu kopya karelerle dolduruyordu (30 s
beklemede ~300 kopya). Bunun yerine kareler en az 0,099 s arayla `select` filtresiyle seçiliyor ve
`-fps_mode vfr` ile boşluk doldurulmuyor.

Kartta algı yalnız **en yeni** kareyi işliyor; yetişemediği kareleri atıyor, gecikme kuyrukta
birikmiyor. Yayın koparsa program kapanmıyor: 0,5 s arayla yeniden bağlanıyor, eski izleri siliyor.
Bu sürede rapor çıkmadığı için MCU tasarım gereği güvenli moda geçiyor.

`Tk_RATE` (görüntüdeki açısal hız) yer istasyonuna raporlanıyor ama v1'de uçağın kendi dönüşü
ondan çıkarılmıyor; Bridge onu MCU'ya taşımıyor, karar τ'ya dayanıyor. Bu, otopilotun yönelim
verisiyle v2'ye bırakıldı.

**Kod:** gozcu-model `gozcu/`, `board/perception.py`, `board/README.md`.

> **Yayından önce:** gökyüzü maskesinin ~1,6 ms'si gozcu-model README'sinden; hangi makinede
> ölçüldüğü doğrulanmalı (laptop mu, kart mı).

---

## 7. Model ve performans `[KISMEN]`

### Veri ve etiketler

Sınıflandırıcı, Halmstad drone-detection-dataset'in görünür bant videolarından (640×512) kesilen
kırpıntılarla eğitildi (bölüm 13). 285 videonun 235'i kullanıldı: 114 dron, 51 kuş, 47 uçak, 23
helikopter. Çıkarılanlar: üçüncü taraf içeriği olan 49 YouTube klibi ve kare sayısı etiket sayısını
tutmayan 1 video (`data/manifests/halmstad_v.csv`).

Kırpıntılar karttaki hattın aynısıyla üretildi; yani model, kartta göreceği türden girdiyle eğitildi:

- **Hedef kırpıntıları:** etiket kutusuna düşen en güçlü aday, karttaki aday üreticinin o hedefi
  nasıl konumlayacaksa öyle kesildi (aday yoksa kutunun içindeki leke ölçülerek).
- **Arka plan kırpıntıları:** kutulardan uzak adaylar, yani aday üreticinin **gerçekten üreteceği**
  yanlış alarmlar. Bunların belli bir oranı bilerek düz gökyüzünden seçildi. Hedeflerin çoğu düz
  gökte, adayların çoğu ise ağaç ve bina dokusunda çıkıyordu; denge kurulmasa model "doku varsa arka
  plan" diye bir kısayol öğrenirdi.

Veri **oturum bazında** bölündü (~%70 eğitim, %15 doğrulama, %15 test). Aynı uçuştan kesilmiş ardışık
klipler neredeyse aynı görüntüleri içeriyor; video bazında bölmek, modelin test sahnesini eğitimde
görmesi demek olurdu.

**Etiket temizliği.** Arka plan sınıfına karışmış etiketsiz kuşları ve dronları bulmak için eğitim
verisi iki parçaya bölündü. Her parça, onu hiç görmemiş bir modelle puanlandı (*out-of-fold*).
Şüpheliler gözle incelendi ve 430 kırpıntı çıkarıldı: 130'u görsel olarak açıkça bir nesne, 164'ü
komşu karelerde yer değiştirdiği için nesne, 136'sı hedef pencerede ama merkezde değil
(`data/manifests/exclude_v1.csv`).

### Eğitim

| Ayar | Değer | Neden |
|---|---|---|
| Model | YOLO11n-cls, ImageNet ön eğitimli | En küçük Ultralytics sınıflandırıcısı; kartta batch 8 |
| Giriş | 96×96, gri (3 kanala kopyalanır) | Hız ile küçük hedefin ayrıntısı arasında orta değer |
| Süre | 60 epoch, kosinüs öğrenme hızı, erken durdurma kapalı | Doğrulama doğruluğu komşu epoch'larda 0,29'a kadar oynuyordu; erken durdurma bu gürültüye kanıp çok erken duruyordu |
| Rastgele silme, RandAugment | kapalı | 5 piksellik bir kuşu tamamen silebilir ya da bozabilir |
| Dikey ayna | kapalı | Gökyüzünde ışık yukarıdan gelir |
| Yatay ayna | açık | Gökte sağ ve sol simetrik |
| Parlaklık değişimi | `hsv_v 0.4` | Farklı güneş ve bulut koşulları |
| Sınıf ağırlığı | `cls_pw 0.5` | Az olan kuş sınıfı daha ağır, çok olan arka plan daha hafif |

Tarif: gozcu-model `configs/e4_full.yaml`. Ultralytics 8.4.220.

### Kartta hız (12 Aralık)

UNO Q 4 GB'ta, 720p 30 fps bir telefon klibiyle (141109):

| Ayar | Canlı, toplam p95 | Dosyadan, toplam p95 |
|---|---|---|
| 64 aday, tam çözünürlükte aday üretimi (ilk ayar) | 1088 ms | — |
| **8 aday, yarım çözünürlük, 3 iş parçacığı (seçilen)** | **~168 ms (~6,3 kare/s)** | **103 ms** |

"Canlı" ölçümde klip kamera hızında oynatılıyor ve 720p H.264'ü arka planda çözmek işlemciyi algıyla
paylaşıyor; aradaki farkın nedeni bu. İşlemci sıcaklığı 50–59 °C arasında kaldı. Sonuç ≥ 8 Hz
hedefinin altında; bölüm 10 ve 11'de bunu açıkça yazıyoruz.

### Hız ve doğruluk kararları

- **FP32, INT8 değil.** INT8'e çevrilen modelde dron recall'u 0,961'den 0,859'a düştü. Uçuş
  güvenliğinde en pahalı hata kaçırılan bir dron olduğu için FP32'de kalındı; hız başka yerden
  kazanıldı.
- **8 aday, yarım çözünürlük.** Aynı telefon kliplerinde eski ayarın (64 aday, tam çözünürlük)
  gördüğü 189 izin 153'ü yeni ayarda kayboluyor. Bunların çoğu bulut ve çatı kaynaklı yanlış alarm,
  yani kaybolması iyi. Ama 2–4 piksellik kuşlar da kayboluyor ve martı izleri parçalanıyor
  (`tools/compare_cands.py`). Hızdaki ~6 katlık kazanç için bu bedel kabul edildi.
- **Eğitim ve kart aynı ön işlemle.** Kırpıntının 128'den 96'ya küçültülmesi Pillow ile yapılıyor,
  çünkü OpenCV'nin küçültmesi test kırpıntılarında tahminlerin %1,4'ünü değiştiriyordu (bölüm 6).

### Piksel boyutuna göre başarı ve kuş ↔ dron karışması

`tools/eval_cls.py` modeli test bölmesinde şu ölçülerle değerlendiriyor: hedef boyu dilimlerine
göre recall (< 8, 8–16, 16–32, 32–64, > 64 piksel), arka planın gökyüzü ve doku zemininde ayrı yanlış
alarm oranı, 4×4 karışıklık matrisi ve kuş → dron, dron → kuş oranları. Yalnız toplam doğruluğa
bakmak yanıltıcı olurdu: arka plan çoğunlukta olduğu için her şeye "arka plan" diyen bir model bile
yüksek doğruluk alırdı.

> **Yayından önce (Dell'den gelecek):**
> - v1 modelinin `eval_test.txt` ve `confusion_test.png` çıktısı: boyut dilimi tablosu, karışıklık
>   matrisi ve kuş ↔ dron oranları buraya girecek.
> - 0,961 → 0,859'un geldiği INT8 export özeti: hangi kümede ölçüldüğü yazılacak.
> - v1 eğitiminde Halmstad dışında veri seti kullanıldıysa "Veri ve etiketler"e eklenecek.

**Kod:** gozcu-model `tools/build_crops_halmstad.py`, `tools/make_folds.py`, `tools/apply_exclude.py`,
`configs/e4_full.yaml`, `tools/eval_cls.py`, `tools/compare_cands.py`, `tools/export_board.py`.

---

## 8. MCU karar mantığı `[YAZILDI]`

MCU'nun işi algının raporunu güvenli bir eyleme çevirmek, ya da çevirmemek. Kurallar bilerek az ve
basit: her biri bir cümleyle söylenebiliyor ve bilgisayarda test edilebiliyor.

### Ne zaman öneri

Bir öneri için üçü birden gerekiyor:

1. MPU yaşıyor ve algı taze (iki watchdog da sessiz, bölüm 3),
2. en tehlikeli iz **yaklaşıyor** (τ > 0; "bilinmiyor" ve "yaklaşmıyor" asla öneri doğurmaz),
3. **τ ≤ 10 s**.

Aynı tehdit için iki kez öneri yapılmıyor: karara bağlanmış bir iz kimliği bir daha öneri almıyor.
Kaçınma sürerken ya da güvenli moddayken de yeni öneri yok.

τ'nun bu sınırda hazır olmasının neden önemli olduğu karşılaşma kampanyasında görüldü: kafa kafaya
gelen hafif uçakta öneri çarpışmadan 5 s önce geldiğinde 6 karşılaşmanın 6'sı yakın geçiş (NMAC)
oldu, 9 s önce geldiğinde hiçbiri (bölüm 6, 10).

### Hangi manevra

Manevra en tehlikeli izin kameradaki açısından seçiliyor:

- Hedef **belirgin biçimde yukarıda ya da aşağıdaysa** (|EL|, |AZ|'den en az 3° büyük ve 5°'den
  fazla): yukarıdakinden **alçal**, aşağıdakinden **tırman**.
- **Neredeyse tam karşıdaysa** (|AZ| ≤ 5°): **sağa dön**, karşılaşan uçakların kuralı gibi.
- Değilse **hedeften uzağa dön**: soldakinden sağa, sağdakinden sola.

### Uçuş zarfı: öneri hangi durumda reddedilir

Her öneri, uçulmadan önce sırayla bu denetimlerden geçiyor. İlk takılan neden yer istasyonuna
`G_WHY` olarak bildiriliyor ve ortadaki LED (D8) yanıyor:

| Sıra | Koşul | Neden (`G_WHY`) |
|---|---|---|
| 1 | ARM/INHIBIT anahtarı INHIBIT'te | anahtar (4) |
| 2 | Yatış > 45° ya da yunuslama > 25° | uçuş zarfı dışı (1) |
| 3 | Alçalma, uçağı eve göre 30 m'nin altına indirecek | asgari irtifa (2) |
| 4 | Tırmanış, hava hızı 12 m/s'nin altındayken | hız sınırı, tutunma kaybı riski (3) |

Bu kurallar SITL'de gerçek otopilotla da görüldü (12 Aralık). Uçak 60 m'deyken yukarıdan gelen
tehdit için alçalma asgari irtifa nedeniyle reddedildi (60 − 40 = 20 m). Kare görevin köşesinde,
uçak 45°'den fazla yatmışken gelen bir öneri de zarf dışı diye reddedildi. Bu ikincisi
planlanmamıştı ama tam olarak olması gereken buydu.

### Kaçınma nasıl uçuluyor

MCU otopilota tek bir komut gönderiyor: `MAV_CMD_DO_REPOSITION`. Komut, uçağı GUIDED moda geçirip
bir noktaya yöneltiyor. Nokta uçaktan 400 m ileride: dönüşte rotanın 60° sağında ya da solunda,
dikey manevrada tam önde 40 m yukarıda ya da aşağıda. Uçak noktaya varırsa 80 m yarıçapla bekliyor.
Komut bir kez gidiyor ve yalnız otopilot 1 s içinde cevap vermezse tekrarlanıyor (toplam 3 deneme).
Her tekrar ArduPlane'in yolunu baştan çizdiği için gereksiz tekrar istenmiyor.

Bu sırada LED'ler manevranın yöneldiği kenarı gösteriyor: tırmanışta üst iki köşe (D6+D7),
alçalışta alt iki köşe (D9+D10), sola dönüşte sol iki köşe (D6+D9), sağa dönüşte sağ iki köşe
(D7+D10).

### Ne zaman bitiyor

Kaçınmanın tek bir çıkışı var:

- **Tehdit geçtikten 1 s sonra** uçak önceki moduna (görevdeyse AUTO'ya) geri veriliyor. "Tehdit
  geçti" demek, yaklaşan iz kalmadı **ve** son görülen τ doldu demek: son görülme anı + son τ.
- **En geç 20 s sonra**, ne olursa olsun.
- **Pilot devralırsa** (mod GUIDED'dan başka bir moda geçerse) MCU hiçbir şey göndermiyor; uçak
  pilotta.

"Tehdit geçti"nin neden iz kaybolunca değil τ dolunca dendiği kampanyada ortaya çıktı. Dönüş, hedefi
kısa sürede kameranın görüş alanından çıkarıyor. İz kaybolunca bırakmak, uçağı en yakın geçişten
~7 s önce geri veriyordu ve AUTO onu yeniden hedefe doğru çeviriyordu. τ'yu beklemek uçağı en yakın
geçişten 1–2 s sonra geri veriyor; bedeli, rotadan biraz daha fazla sapmak. Aynı kural algı kaybında
da işe yarıyor: kaçınma ortasında MPU susarsa kaçınma son τ dolana kadar sürüyor.

### Modlar

Sözleşme üç mod tanımlıyor; kartta çalışan ana sketch (v1) yalnız AUTO'yu uyguluyor:

| Mod | Ne olur | v1 |
|---|---|---|
| WARN | Yalnız uyarır ve kaydeder; öneri yok | tasarlandı |
| CONFIRM | Öneri yapar, operatör yer istasyonundan süre dolmadan onaylarsa uçar | tasarlandı |
| AUTO | Öneriyi hemen kendisi karara bağlar; zarf uygunsa uçar | **uygulandı** |

WARN ve CONFIRM'ün yer istasyonu tarafı hazır (mod ve onay komutları, onay süresinin gösterimi; `tools/fake_gozcu.py` ile
denendi); kartın MCU'su bugün yer istasyonunun mod ve onay komutlarına "desteklenmiyor"
(`MAV_RESULT_UNSUPPORTED`) diye cevap veriyor. Tasarımda operatörün kararı öneri kimliğini taşıyor
(`G_PROP`), bu yüzden geç gelen bir tıklama başka bir öneriyi onaylayamaz; zarf denetimi ve fiziksel
anahtar operatörün de önünde kalıyor.

**Öneri kuralı (ana sketch):** τ ≤ 10 s'ye inen yaklaşan bir ize bir kez öneri yapılıyor; uçulan bir
izin kimliği (son 8 kimlik) bir daha öneri almıyor. MCU'nun reddettiği bir öneri (zarf, anahtar)
2 s sonra yeniden deneniyor, çünkü anahtar ARM'a alınabilir ya da uçak zarfa dönebilir; aynı nedenle
tekrarlanan ret yer istasyonuna bir kez bildiriliyor. MPU yeniden başlarsa iz kimlikleri 1'den
başladığı için karara bağlanmış kimlikler unutuluyor.

### Gömülü uygunluk ve testler

- `mcu/avoid.cpp` Cortex-M33 için `-Os` ile 844 bayt kod. Yığın (heap) kullanmıyor, double
  kullanmıyor (STM32U585'te tek duyarlıklı FPU var); konumlar GPS'in verdiği gibi derece × 10⁷ tam
  sayıda kalıyor, yalnız kaçınma noktasının uzaklığı float'la hesaplanıyor.
- Aynı mantığın Python ikizi (`tools/avoid.py`) SITL'de uçuruldu; `tests/test_avoid_cpp.py` C++'ı
  onunla karşılaştırıyor: manevra seçimi bir açı ızgarasında, ret nedenleri ve kaçınma noktası
  3000'er rastgele durumda (nokta ~2 cm içinde), akış (bitiş, τ bekleme, 20 s, pilotun devralması,
  cevapsız komut) 300 rastgele koşuda aynı adımda bitiyor.
- `tests/test_gozcu_link.py` iki watchdog'u sınırlarında deniyor (149/150 ms, 349/350 ms), `millis()`
  sayacı taşarken de.
- `mcu/host/`, C++ kodunu olduğu gibi bilgisayarda derleyip SITL'deki otopilotu MCU'nun portundan
  uçuruyor; yukarıdaki SITL gözlemleri bununla yapıldı.

- `mcu/sketch/sketch.ino` (kartta çalışan ana sketch) bilgisayarda aynı kodla derlenip SITL'e karşı
  uçuruldu; arada mavlink-router'ın yerine geçen bir araç, yer istasyonunun Gözcü modülünü besledi
  (`tools/sketch_listen.py`): öneri, kaçınma, INHIBIT reddi, güvenli mod ve "desteklenmiyor" cevabı
  yer istasyonunda beklendiği gibi göründü (13 Aralık).

**Kod:** gozcu-gcs `mcu/sketch/sketch.ino`, `mcu/avoid.h`, `mcu/avoid.cpp`, `mcu/gozcu_link.h`,
`mcu/example.ino`, `tools/avoid.py`, `docs/message_contract.md`.

> **Yayından önce:** ana sketch'in kartta, ölçüm günü B çekimlerinde denenmesi.

---

## 9. Test yöntemi `[KISMEN]`

Bir İHA güvenlik sistemini doğrudan uçuşta denemek hem riskli hem de bu yarışmanın süresinde mümkün
değil. Gözcü bu yüzden üç katmanda sınandı. Her katmanın neyi ölçtüğünü ve **neyi ölçmediğini**
ayrı yazıyoruz; bölüm 10'daki her sonuç bu katmanlardan birine dayanıyor.

```mermaid
flowchart TB
    A["1 · Bilgisayarda<br/>birim ve uçtan uca testler<br/>mantık doğru mu?"] --> B
    B["2 · SITL karşılaşma kampanyası<br/>gerçek otopilot, sanal hedef<br/>karar ve kaçınma işe yarıyor mu?"] --> C
    C["3 · Masada HITL<br/>gerçek kart, simüle uçak<br/>kartta zamanlamalar tutuyor mu?"]
```

### 1. Bilgisayarda

- **Testler:** gozcu-gcs'te 333 test (yer istasyonu, MCU'nun C++ kodu ve Python ikizi, Bridge
  bağlantısı, gecikme ölçerin aritmetiği; tarayıcı kodunun 50 testi dahil).
- **Uçtan uca gecikme, kartsız:** gerçek `perception.py`, LED'i yanıp sönen bir 10 fps MJPEG yayını
  ve router'ın yerine geçen bir program. 51 LED değişiminde p50 71 ms, p95 117 ms, kayıp yok. Bu
  yalnız ölçüm zincirinin mantığını doğruluyor; laptopta bir kare ~13 ms işleniyor, kartta ~170 ms.
- **MCU kodu SITL'e karşı:** `mcu/host/`, MCU'nun C++ kodunu olduğu gibi bilgisayarda derleyip
  gerçek ArduPlane SITL'i MCU'nun portundan uçuruyor.

**Ölçmediği:** kartın gerçek hızı ve gerçek zamanlamaları.

### 2. SITL karşılaşma kampanyası

`tools/encounters.py`, MCU'nun karar ve kaçınma mantığını gerçek bir otopilota karşı 54 kez uçuruyor
(ArduPlane 4.7.3 SITL). Uçak 100 m'de, 8 km'lik düz kenarlı bir pist görevinde. Düz bir kenarda
sanal bir hedef başlatılıyor:

| | |
|---|---|
| Karşılaşma türleri | kafa kafaya, yandan kesen, arkadan yetişen |
| Hedefler | hafif uçak (10 m, 25–40 m/s), büyük dron (3 m, 15–25 m/s), küçük dron (0,5 m, 8–15 m/s) |
| Tekrar | her tür × hedef için 6, toplam 54 |
| Kaçınma olmasa | hedef 0–20 m'den geçecek şekilde kuruluyor |

Hedefin izleri geometriden geliyor, ama algı hattının sınırları bilerek içine konuyor. Böylece sonuç
gerçek sistem için bir şey ifade ediyor:

- Hedef yalnız kameranın görüş alanında ve gökyüzüne karşı görülüyor (gökyüzü maskesi ufkun altını
  atıyor), en az 4 piksel olduğunda. 4 pikselden küçükler yarım çözünürlükte kayboluyordu
  (telefon kliplerinde ölçüldü).
- İz 0,35 s görüldükten sonra raporlanıyor (~6 Hz'de 3 karenin 2'si).
- τ, Tracker'ın kuralının aynısıyla hesaplanıyor: 1,5 s'lik pencere, Theil-Sen eğimi, %10 büyüme
  şartı, 10 pikselden küçükte "bilinmiyor".
- Her şey 0,25 s gecikmeyle ve açılarda küçük bir gürültüyle raporlanıyor.

**Ölçtüğü:** karar ve kaçınma zincirinin, gerçek bir otopilotun gerçek uçuş dinamiğiyle ne kadar
mesafe kazandırdığı. **Ölçmediği:** algının kendisi. Kampanyadaki kamera ideal: yanlış alarm yok, sınıf
hatası yok ve görüş açısı varsayılan 70°.

### 3. Masada HITL (hardware in the loop)

```mermaid
flowchart LR
    SITL["ArduPlane SITL<br/>(bilgisayar)"] <--> MR["mavlink-router<br/>(bilgisayar)"]
    MR <--> GCS["Yer istasyonu"]
    MR <-->|"USB-TTL<br/>Serial1"| MCU["UNO Q · MCU"]
    PHONE["Telefonda<br/>yaklaşan hedef videosu"] -.-> CAM["Laptop kamerası"]
    CAM -->|"Wi-Fi, MJPEG 10 fps"| MPU["UNO Q · MPU<br/>perception.py"]
    MPU -->|Bridge| MCU
```

Kart masada duruyor ama simüle uçağı gerçekten uçuruyor. Uçak SITL'de, mavlink-router onu yer
istasyonuna ve bir USB-TTL dönüştürücü üzerinden MCU'nun Serial1'ine bağlıyor. MCU, bir uçakta
otopilotla nasıl konuşacaksa öyle konuşuyor. MPU'da gerçek algı çalışıyor; laptop kamerası, telefonda
oynatılan yaklaşan hedef videosunu çekip karta yayınlıyor.

Bu düzende iki zamanlama doğrudan kartta ölçülüyor (`docs/olcum_gunu.md`):

- **Kameradan karara gecikme:** ayrı bir ölçüm sketch'i, D8'deki LED'i 0,8–1,5 s arası rastgele
  aralıklarla yakıp söndürüyor. Kamera LED'i görüyor, algı her karede LED bölgesinin parlaklığını
  Bridge'den gönderiyor, MCU da "LED değişti → MPU gördü" süresini **kendi saatiyle** ölçüyor.
  Ölçülen zincir: kamera, Wi-Fi yayını, çözme, algının tamamı ve Bridge. Rastgele aralık, LED'in
  karelerle aynı ritme girmesini önlüyor. 100 değişimden p50, p95 ve en kötü değer çıkıyor.
- **Güvenli moda geçiş:** algı süreci `kill -STOP` ile dondurulduğunda MPU susuyor, laptoptaki yayın
  `pkill -STOP` ile dondurulduğunda algı bayatlıyor. MCU her seferinde son mesajdan ne kadar sonra
  fark ettiğini yazıyor ve D5'i yakıyor. Bu bir üst sınır: MCU, MPU'nun ne zaman donduğunu değil, onu
  en son ne zaman duyduğunu biliyor.

Bu iki süre yer istasyonundan ölçülemezdi, çünkü telemetri hattı kendi gecikmesini ekler. Bu yüzden
ölçümü MCU'nun kendisi yapıyor.

**Ölçmediği:** gerçek uçuş (titreşim, gerçek pozlama, uçağın dönüşü) ve kartın kendi kamerası.

> **Yayından önce:** HITL düzeninin fotoğrafı (ölçüm günü). Test sayısı yayından önce testler
> yeniden koşularak güncellenecek. Hub mermaid'i işlemiyorsa iki diyagram resim olarak eklenecek.

**Kod:** gozcu-gcs `tools/encounters.py`, `tools/encounter_geom.py`, `mcu/host/`,
`mcu/latency_test/`, `docs/olcum_gunu.md`.

---

## 10. Sonuçlar ve taahhüt edilen hedefler `[ÖLÇÜM]`

**Amaç:** Hedef ↔ ölçüm ↔ sonuç tek tabloda; tutmayanlar da.

**Hedef tablosu (doldurulacak)**

| Hedef | Nasıl ölçüldü | Sonuç | Kaynak |
|---|---|---|---|
| Algı ≥ 8 Hz | kart, canlı MJPEG | 6,3 kare/s canlı; dosya modunda ~10 kare/s; **tutmadı**, gerekçe bölüm 11 | 12 Ara ölçümü, `[A1]` |
| Kameradan karara gecikme p95 < 250 ms | LED testi, 100 değişim | — | `[A2]` |
| Güvenli mod: MPU sustu < 200 ms | `kill -STOP`, 10 tekrar | — | `[A3]` |
| Güvenli mod: kamera dondu < 500 ms | `pkill -STOP ffmpeg`, 10 tekrar | — | `[A4]` |
| Zarf dışı önerilerin tamamı reddedilir | bilgisayarda 3000 rastgele durum; kartta INHIBIT ve asgari irtifa | testlerde ✓; kart — | `test_avoid_cpp.py`, `[B3]`, `[B3b]` |
| ≥ 50 karşılaşma | SITL kampanyası | ✓ 54 | `docs/kampanya/kampanya_g110.txt` |
| Gözcü açık/kapalı en yakın geçiş | SITL kampanyası | aşağıdaki tablo | `docs/kampanya/kampanya_g110.txt` |
| Piksel boyutuna göre başarı | `eval_cls.py` | — | Dell `eval_test.txt` |
| Kuş ↔ dron karışması | `eval_cls.py` | — | Dell `eval_test.txt` |

**Kampanya özeti** (SITL ArduPlane V4.7.3, 54 karşılaşma, 60° dönüş, +1 s; τ modeli Tracker kuralıyla aynı)

| | min_growth 1,20 | **min_growth 1,10** |
|---|---|---|
| Hafif uçak, kafa kafaya: öneri, çarpışmadan kaç s önce | 5 s | 9 s |
| Hafif uçak, kafa kafaya: en yakın geçiş | 89 m | **202 m** |
| Hafif uçak, kafa kafaya: NMAC | 6/6 | **0/6** |
| Kaçınma yapılan karşılaşmalarda NMAC | 30/30 | 21/27 |
| AUTO'ya dönüş | 54/54 | 54/54 (CPA'dan ~2 s sonra) |
| Kaçınmada rotadan sapma (medyan) | 181 m | 251 m |

- Bütün karşılaşmalarda (öneri olsun olmasın) NMAC 1,10'da 48/54; tablo satırı "21/27" yalnız
  öneri yapılan karşılaşmaları sayıyor. Metinde ikisi de anlamıyla yazılacak (bölüm 11).
- Zayıf hücreler açıkça yazılır: yandan kesen hafif uçak 6'nın 5'inde görüş alanına girmiyor;
  kafa kafaya küçük dron 6'nın 4'ünde τ yok, 2'sinde görülmedi (son ana kadar < 10 px); kafa kafaya
  büyük dron öneri 5 s önce, en yakın geçiş 6 → 90 m ama yine NMAC.
- Gerçek zincir (B2): öneri anındaki τ, LED, SITL dönüşü; YKİ kaydından zaman çizelgesi.
- Yanlış öneri: `tools/find_demo_clips.py` taraması (291 video; öneri üreten klip 1,20'de 123,
  1,10'da 148); telefon kliplerinde çatı/bina kaynaklı yanlış öneriler (141551, 141604).

**Kaynaklar:** devir notu §4, `docs/olcum_gunu.md`, `docs/kampanya/kampanya_g110.txt`,
`docs/kampanya/kampanya_g120.txt`.

**Doğrulanmalı:** "Gözcü kapalı" satırı için ayrı koşu yok; taban çizgisi kurulum gereği planlanan
0–20 m geçiştir. Bu ifade kampanya tablosuyla karşılaştırılıp öyle yazılacak.

---

## 11. Sınırlamalar `[YAZILDI]`

Neyin kanıtlanmadığını okuyucu bizden duysun diye bu bölüm var. Sıralama, sonucu en çok etkileyenden
başlıyor.

### Kampanyada çoğu karşılaşma hâlâ yakın geçiş

Karşılaşma kampanyasında (bölüm 9, 10) Gözcü kaçınırken bile 54 karşılaşmanın 48'i NMAC sayıldı. NMAC'i
tamamen önleyen tek durum kafa kafaya gelen hafif uçak (6'da 0); orada öneri çarpışmadan ~9 s önce
geliyor ve en yakın geçişin medyanı 202 m. Diğer durumlarda Gözcü mesafeyi açıyor ama 152 m'ye
yetmiyor. Örneğin kafa kafaya büyük dronda planlanan 6 m'den medyan 90 m'ye, arkadan yetişen büyük
dronda 11 m'den 94 m'ye çıkıyor. Nedenleri tek tek:

- **Görüş alanı:** tek, ileri bakan bir kamera var (varsayılan 70° yatay görüş). Yandan kesen hafif
  uçak 6 karşılaşmanın 5'inde, yandan kesen büyük dron 3'ünde görüş alanına hiç girmedi.
- **Küçük hedef:** küçük dron (0,5 m) son ana kadar 10 pikselin altında kalıyor, τ "bilinmiyor"
  kalıyor. Kafa kafaya küçük dronda 6 karşılaşmanın 4'ünde τ hiç çıkmadı, 2'sinde hedef hiç görülmedi.
- **Geç τ:** τ ancak gerçek τ ~10,7 s'ye inince görünüyor ve ~0,7 s yüksek; üstelik hedefin önce 10
  piksele ulaşması gerekiyor. 3 m'lik büyük dron bu boya 10 m'lik hafif uçaktan çok daha geç ulaşıyor,
  kafa kafaya gelişte öneri yalnız ~5 s önce geliyor.
- **Manevra:** 60° dönüş ve ±40 m, hızlı yaklaşan bir hedeften 152 m açmaya her zaman yetmiyor.

Kampanyadaki kamera ayrıca ideal: yanlış alarm, sınıf hatası ve kaçırılan kare yok. Gerçek algıyla
sonuçlar daha kötü olabilir.

### Hız hedefin altında

Kartta canlı algı ~6,3 kare/s; taahhüt edilen ≥ 8 Hz'in altında. Algının kendisi kartta kare başına
~103 ms (~10 kare/s) sürüyor. Canlıda aradaki fark, görüntüyü çözmenin (720p H.264 ya da laptoptan
gelen MJPEG) aynı dört çekirdeği algıyla paylaşması. Kamera zaten 10 fps'de sınırlı. Yapılabilecekler:
donanımsal video çözme, kartın kendi kamerasından daha düşük çözünürlükte okuma, INT8'in dron
recall'unu düşürmeyen bir nicemleme (bölüm 7).

### Test düzeni uçuş değil

- **Gerçek uçuş yok.** Doğrulama SITL ve masada HITL'den ibaret; titreşim, gerçek pozlama, güneşe
  bakış ve uçağın kendi dönüşü denenmedi.
- **Kamera kartın değil.** Görüntü laptop kamerasından Wi-Fi ile geliyor, hedef telefonda oynatılan
  bir video. Ekran ve kamera τ'yu değiştirmiyor (τ büyüme oranından geliyor), ama hedefin piksel boyunu
  ve kontrastını değiştiriyor.
- **Görüş açısı varsayım.** Hem algı hem kampanya 70° yatay görüş açısıyla hesaplıyor; laptop
  kamerasınınki ölçülmedi.

### Algı

- **Gökyüzü maskesi** düz uçuşu ve ileri bakan kamerayı varsayıyor. Büyük yatışta ufuk döner, maske
  döndürülmüyor. Ufkun altında, yer zemininde uçan hedefler hiç aranmıyor. Telefon kliplerinde çatı ve
  bina kaynaklı yanlış öneriler hâlâ var (141551, 141604).
- **8 aday ve yarım çözünürlük** 2–4 piksellik kuşları kaçırabiliyor, martı izlerini parçalayabiliyor
  (bölüm 7).
- **`Tk_RATE`** v1'de uçağın kendi dönüşü çıkarılmadan hesaplanıyor. MCU'ya gitmiyor ve hiçbir karar
  ona dayanmıyor; ama takipçi, yaklaşmayan izleri sıralarken ona bakıyor (bölüm 6) ve uçak dönerken bu
  sıralama yanılabilir.
- **Veri** ağırlıkla tek bir veri setinden (Halmstad: İsveç, gündüz, en fazla 200 m'deki dronlar).
  Başka kamera, ışık ve iklimde doğruluk ölçülmedi.

### Sistem

- **Mesaj sözleşmesi** v1 bir taslak.
- **Yer istasyonunda operatör kilidi yok.** Varsayılan olarak yalnız kendi bilgisayarından erişilebilir,
  ama sayfasını açabilen herkes komut gönderebilir.
- **Tek kamera, tek hedef.** MCU yalnız en tehlikeli izi alıyor; aynı anda iki tehdit için bir
  koordinasyon yok.

> **Yayından önce:** ölçüm günü (A1–A4, B1–B4) yeni bir sınırlama gösterirse buraya eklenecek.

**Kaynaklar:** gozcu-gcs `docs/kampanya/kampanya_g110.txt`; gozcu-model `gozcu/sky.py`; bölüm 6, 7, 9.

---

## 12. Kendin kur `[KISMEN]`

Bu bölüm, Gözcü'yü masada, simüle bir uçakla kurup bölüm 10'daki ölçümleri yeniden almak için gereken
adımları sırayla veriyor. Her adımın sonunda neyin görülmesi gerektiği yazıyor; bir adım tutmuyorsa
sonrakine geçmeyin.

### Gerekenler

**Donanım:** Arduino UNO Q 4 GB, USB-C hub, 6 LED ve dirençleri, bir anahtar (ARM/INHIBIT), 3,3 V lojik
bir USB-TTL dönüştürücü (MCU pinleri 3,3 V), breadboard ve kablolar, 720p MJPEG verebilen bir kamera
(testlerde laptop kamerası). Bağlantılar bölüm 5'teki pin tablosunda.

**Bilgisayar:** Ubuntu 24.04 (Python 3.12), `ffmpeg`, Arduino App Lab, ArduPilot SITL (ArduPlane
4.7.3 ile denendi), mavlink-router. Kart ve bilgisayar aynı Wi-Fi ağında olmalı.

### 1. Kartta algı

Kartın Linux tarafında, bir terminalde:

```bash
git clone https://github.com/EmirAkay-007/gozcu-model.git && cd gozcu-model
bash board/setup.sh                                 # .venv-board: NumPy, OpenCV, LiteRT, msgpack, Pillow
source .venv-board/bin/activate
gh release download v1-model -D models/v1           # model kodla gelmez, Release'te durur
```

Beklenen: `models/v1/` içinde `gozcu_v1_cls96_fp32_b8.tflite`.

### 2. Kamera yayını

Bilgisayarda, ayrı bir terminalde açık kalacak bir döngü. Kamerayı 10 fps MJPEG olarak yayınlar;
neden böyle olduğu bölüm 6'da:

```bash
v4l2-ctl -d /dev/video0 -c exposure_dynamic_framerate=0 -c power_line_frequency=1
while true; do
  ffmpeg -hide_banner -loglevel warning -f v4l2 -input_format mjpeg -video_size 1280x720 -framerate 30 -i /dev/video0 \
         -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t\,0.099)'" -fps_mode vfr \
         -c:v mjpeg -q:v 3 -f mpjpeg -listen 1 http://0.0.0.0:8090/cam.mjpg
  sleep 0.5
done
```

Kartta, bilgisayarın IP adresiyle algıyı dene:

```bash
python board/perception.py --source http://<BILGISAYAR-IP>:8090/cam.mjpg \
       --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --duration 30 --out -
```

Beklenen: her kare için bir JSON satırı; 30 s sonra kare hızı ve gecikmenin özeti.

### 3. MCU

Arduino App Lab'de yeni bir app açın. Sketch klasörüne gozcu-gcs'ten `mcu/sketch/sketch.ino`'yu ve
yanına `mcu/gozcu_link.h`, `mcu/avoid.h`, `mcu/avoid.cpp`'yi koyun (tek kaynak `mcu/`'da; sketch
klasöründekiler kopya). App Lab'in kütüphane yöneticisinden iki kütüphane ekleyin: **MAVLink**
(Oleg Kalachev; MAVLink 2'nin C kütüphanesi) ve **Arduino_RouterBridge**. Ayrıntılar
`mcu/README.md`'de. Sketch çalışırken kartta Bridge'i deneyin:

```bash
python board/bridge_out.py --check
```

Beklenen: `gozcu_trk: the sketch answered` ve `heartbeats: ~60 sent, 0 failed`.

### 4. Yer istasyonu ve simülasyon

```bash
git clone https://github.com/EmirAkay-007/gozcu-gcs.git && cd gozcu-gcs
./start.sh                                          # ilk çalıştırma kurar; sonra http://127.0.0.1:8000
```

SITL kurulumu `sim/README.md`'de. HITL'de mavlink-router; SITL'i, yer istasyonunu ve MCU'nun bağlı
olduğu USB-TTL'i birbirine bağlıyor. MCU'nun uç noktasında yalnız MCU'nun ihtiyaç duyduğu mesajlar
geçiyor (`docs/message_contract.md`):

```ini
[UartEndpoint mcu]
Device = /dev/ttyUSB0
Baud = 115200
AllowMsgIdOut = 0,30,33,74,76,77
```

Uçağı havalandırıp AUTO'da uçurmak için: `.venv/bin/python -E tools/sitl_auto.py` (SITL'e hangi
adresten bağlanacağı `--conn` ile verilir).

### 5. Kamerasız kaçınma

Algıyı devreye sokmadan önce kaçınmanın kendisini deneyin:

```bash
python board/bridge_out.py --fake-threat 12
```

Beklenen: τ 10 s'ye inince yön LED'leri yanar, SITL'de uçak döner, sanal hedef "geçince" önceki
moduna döner. `--from above` ile hedef yukarıdan gelir; uçak eve göre 70 m'nin altındaysa MCU alçalmayı
reddeder ve ortadaki LED yanar.

### 6. Ölçümler

Bölüm 10'daki ölçümlerin hepsi, komutları ve beklenen çıktılarıyla `docs/olcum_gunu.md`'de: önce ayrı
bir ölçüm sketch'iyle gecikme ve güvenli mod (A1–A4), sonra ana sketch'le demo çekimleri (B1–B4).

### Project Hub için *Software & Tools*

Arduino App Lab, Python, LiteRT, OpenCV, Ultralytics (eğitim), ArduPilot SITL, mavlink-router, FastAPI.

> **Yayından önce:**
> - App Lab'de kütüphane ekleme adımı ekran görüntüsüyle (ölçüm günü fotoğraflarından).
> - HITL'in tam mavlink-router yapılandırması (SITL ve yer istasyonu uç noktaları) ölçüm gününden
>   sonra eklenecek.
> - MCU resetlendiğinde Zephyr'in açılış mesajı Serial1'den de çıkıyor; mavlink-router bu gürültüyü
>   atlayıp yeniden senkron oluyor (masada görüldü). Okuyucu için bir cümleyle eklenecek.

---

## 13. Lisans ve atıflar `[YAZILDI]`

### Bu proje

| Depo | İçerik | Lisans |
|---|---|---|
| [gozcu-model](https://github.com/EmirAkay-007/gozcu-model) | Algı hattı, eğitim ve değerlendirme araçları, kart uygulaması | AGPL-3.0 |
| [gozcu-gcs](https://github.com/EmirAkay-007/gozcu-gcs) | Yer istasyonu, MCU kütüphanesi (`mcu/`), SITL araçları, bu yazı | MIT |

gozcu-model AGPL-3.0, çünkü eğitimde kullanılan Ultralytics da AGPL-3.0. Kartta çalışan model,
Ultralytics'in ön eğitimli YOLO11n-cls ağırlıklarından eğitilip LiteRT'ye çevrildi.

### Veri

**Halmstad drone-detection-dataset**: F. Svanström, F. Alonso-Fernandez ve C. Englund. İsveç'teki
üç havalimanında kaydedilmiş görünür bant, kızılötesi ve ses verisi; video etiketleri uçak, kuş, dron
ve helikopter. Gözcü'nün sınıflandırıcısı bu verinin görünür bant videolarından kesilen kırpıntılarla
eğitildi; demo klibi `V_DRONE_001` de bu veri setinden.

- F. Svanström, F. Alonso-Fernandez, C. Englund, "A dataset for multi-sensor drone detection",
  *Data in Brief* 39 (2021) 107521, doi:10.1016/j.dib.2021.107521.
- F. Svanström, C. Englund, F. Alonso-Fernandez, "Real-Time Drone Detection and Tracking With
  Visible, Thermal and Acoustic Sensors", ICPR 2020.
- Depo: <https://github.com/DroneDetectionThesis/Drone-detection-dataset>; veri:
  doi:10.5281/zenodo.5500576.

Veri setinin uçak ve helikopter kategorilerindeki 11 + 38 klip, makaleye göre bir YouTube
kanalındaki ("Virtual Airfield operated by SK678387") materyalden alınmış. Üçüncü taraf içeriği
olduğu için Gözcü'nün eğitim verisinden çıkarıldı (gozcu-model `data/manifests/halmstad_v.csv`,
`youtube` sütunu).

### Yazılım

Lisanslar 12 Aralık 2026'da paketlerin kendi meta verisinden ya da proje sayfalarından okundu.
"Nasıl kullanılıyor" sütunu, Gözcü'nün o yazılımla bağını gösteriyor: koduna bağlanan bir kütüphane
mi, yoksa ayrı çalışan bir program mı.

| Yazılım | Gözcü'de ne için | Lisans | Nasıl kullanılıyor |
|---|---|---|---|
| Ultralytics (YOLO11n-cls) | Sınıflandırıcının eğitimi | AGPL-3.0 | Eğitimde kütüphane |
| LiteRT (`ai-edge-litert`) | Kartta çıkarım | Apache-2.0 | Kütüphane |
| OpenCV | Görüntü işleme | Apache-2.0 | Kütüphane |
| NumPy | Sayısal hesap | BSD-3-Clause | Kütüphane |
| Pillow | Kırpıntının küçültülmesi | MIT-CMU | Kütüphane |
| msgpack | Bridge mesajları | Apache-2.0 | Kütüphane |
| arduino-router | Kartta MPU ↔ MCU yönlendirici | GPL-3.0-or-later | Ayrı servis; soketiyle konuşuluyor |
| Arduino_RouterBridge | MCU tarafında Bridge | MPL-2.0 | Sketch'e derleniyor |
| Arduino Zephyr çekirdeği | MCU'da sketch'in platformu | Apache-2.0 | Sketch'e derleniyor |
| MAVLink C kütüphanesi | MCU'da MAVLink | MIT (üretilmiş kod) | Sketch'e derleniyor |
| pymavlink | Yer istasyonu ve SITL araçları | LGPL-3.0 | Kütüphane |
| mavlink-router | HITL'de bağlantıların dağıtımı | Apache-2.0 | Ayrı program |
| ArduPilot (SITL), MAVProxy | Test uçuşları | GPL-3.0 | Ayrı program |
| Gazebo Harmonic, ardupilot_gazebo | Görüntülü simülasyon | Apache-2.0, LGPL-3.0 | Ayrı program |
| ffmpeg | Laptop kamerasının yayını, YKİ'de video | GPL-2.0-or-later (Ubuntu derlemesi) | Ayrı program |
| Leaflet, OpenStreetMap | YKİ haritası | BSD-2-Clause, ODbL | Kütüphane, harita verisi |

Yer istasyonunun geri kalan Python bağımlılıklarının (FastAPI, uvicorn ve diğerleri) tam listesi:
gozcu-gcs [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

### Teşekkür

- Yarışmayı düzenleyen Robotistan'a ve kartı geliştiren Arduino'ya.
- Veri setini açık yayımlayan Svanström, Alonso-Fernandez ve Englund'a.
- ArduPilot, Gazebo ve MAVLink topluluklarına: bu proje simülasyonu ve otopilotu sıfırdan yazmak
  zorunda kalmadığı için bu sürede bitebildi.

### Takım

- **Hüseyin Emir Akay** ([EmirAkay-007](https://github.com/EmirAkay-007)), Atatürk Üniversitesi
  Bilgisayar Mühendisliği: yer istasyonu, algı hattı ve model, MCU kütüphanesi ve ana sketch (`mcu/`),
  simülasyon ve karşılaşma kampanyası.
- **Ömer Mahfuz** ([maRhfzN](https://github.com/maRhfzN)): kartın kurulumu ve kablolaması, sketch'in
  App Lab'le karta yüklenmesi, karttaki ölçümler ve çekimler.

**Kaynaklar (lisanslar):** paket meta verileri (`pip download`, Aralık 2026); arduino-router:
<https://github.forks.workers.dev/arduino/arduino-router> (SPDX GPL-3.0-or-later); Arduino_RouterBridge:
<https://www.arduinolibraries.info/libraries/arduino_router-bridge>; Arduino Zephyr platformu ve App
Lab: <https://forum.arduino.cc/t/uno-q-and-open-source/1408801/2>; MAVLink: <https://github.com/Inv3nt0r1/mavlink>
(MAVLink README'sinin aynası); mavlink-router: meson tanımındaki `license: 'Apache 2.0'`; Halmstad:
<https://pmc.ncbi.nlm.nih.gov/articles/PMC8573135>.

> **Yayından önce:**
> - Halmstad verisinin lisansı doğrulanmalı. Makale verinin lisansını yazmıyor (CC BY yalnız makalenin),
>   GitHub README'si "Free to download, use and edit" diyor; gozcu-model README'sindeki "CC0-1.0"
>   Zenodo kaydından (doi:10.5281/zenodo.5500576) teyit edilmeli.
> - v1 eğitiminde AOT ya da Drone-vs-Bird kullanıldıysa "Veri" bölümüne eklenecek (gozcu-model
>   README'si üçünü de listeliyor).
> - Lisans kaynaklarından üçü ayna sayfa (arduino-router, MAVLink, mavlink-router); asıl repolardan
>   teyit edilmeli.
