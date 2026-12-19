# Deney ve Karar Günlüğü

Tarih sırasıyla ne denendiği, ne sonuç alındığı ve hangi kararın verildiği.

## 20.10.2026 — Kaynak envanteri
Tasarım raporundaki kaynaklar (NASA Science, NASA Exoplanet Archive, StackExchange Space QA, Wikipedia) için
lisans koşulları incelendi; `reports/source_inventory.csv` ve `reports/source_notes.md` oluşturuldu.
`reports/nasa_seed_urls.csv` ile 6 temel NASA sayfası elle seçildi.

## 22.10.2026 — Ek kaynaklar ve lisans doğrulaması
- OpenStax API'si sorgulandı: **Astronomy 2e lisansı CC BY-NC-SA 4.0** (1. baskı CC BY 4.0). Daha güncel olduğu için
  2e kullanıldı; NC-SA koşulu kartlara yazıldı.
- arXiv OAI-PMH (`physics:astro-ph`) erişimi doğrulandı; metadata CC0.
- Değerlendirme setleri (Astro-mcqa, astro-mcq, HubbleSpaceTelescope-MCQ, Astrobench) Hugging Face'te doğrulandı.
- **Karar:** NASA Exoplanet Archive corpus'a alınmadı (yapılandırılmış, sürekli değişen veri → final döneminde RAG).

## 22.10.2026 — NASA APOD API'si çalışmıyor
- `api.nasa.gov/planetary/apod` tarih aralığı sorgularında HTTP 500, tekil tarihte yer tutucu metin döndürdü
  ("Discover the cosmos! ..."). `apod.nasa.gov/apod/apYYMMDD.html` adresleri science.nasa.gov'a yönleniyor.
- science.nasa.gov sitemap'inde 11.393 APOD sayfası (`/image-article/apod-YYYY-...`) bulundu.
- **Karar:** APOD açıklamaları science.nasa.gov sayfalarından alındı; her yıldan 85 sayfa (1995–2026, seed 42).

## 22.10.2026 — NASA Science URL seçimi
- Sitemap: topic/post/mission türlerinde 62.264 URL. 52.463'ü kapsam dışı yol (fotoğraf arşivi, Dünya bilimi,
  araştırmacı duyuruları vb.), 1.763'ü astronomi dışı görev (Landsat, Aura, NISAR...), 244'ü dışlama kalıbı.
- Hubble ve Cassini sayfaları çok fazla (2.499 ve 1.374 haber) → corpus'u domine etmemesi için **görev/bölüm başına
  en fazla 150 sayfa**. Sonuç: 3.108 URL (+ elle seçilmiş seed sayfalar).
- `nasa_seed_urls.csv` kontrolü: 6 URL'nin hepsi HTTP 200, içerikler notlarla uyumlu. Sütun adı `document_id` →
  `seed_id` (final DOC_ kimlikleriyle karışmasın), alt konu etiketleri taksonomiyle hizalandı, Tasarım kapsamında
  eksik kalan "gezegenler" ve "görevler" için 2 sayfa eklendi. Voyager ve uydular ana sayfaları (714 ve 877
  karakter) sadece yönlendirme içerdiği için eklenmedi.

## 22.10.2026 — PDF extraction aracı karşılaştırması
Rastgele 40 sayfa (seed 42), OpenStax Astronomy 2e:
| Araç | Süre | >200 karakter çıkan sayfa |
| --- | --- | --- |
| PyMuPDF | 0,06 sn | 40/40 |
| pdfplumber | 4,9 sn | 40/40 |

Çıktı kalitesi eşit, PyMuPDF ~70 kat hızlı. **Karar: PyMuPDF.** (02'nin son çalıştırmasındaki yeniden ölçüm:
0,06 sn / 8,89 sn, ~161 kat. Süreler makine yüküne göre değişiyor; kartlar oranı rapordan okur.) Ayrıntı: `reports/extraction_tool_comparison.md`.
PDF'te taranmış (metin katmanı olmayan) sayfa: 1.151 sayfadan 2 (kapak sayfaları) → OCR gerekmedi.

## 22.10.2026 — PDF okuma sırası hatası (sessiz bozulma)
- Varsayılan `get_text("text")` içerik akışı sırasını izliyor; "Learning Objectives" kutusu paragrafın ortasına
  karıştı: "...but this did not *Explain what determines the strength of gravity...* deter Isaac Newton".
  Rehber §6'daki "çok sütunlu sayfa yanlış okunmuş" örneğinin aynısı; hata vermeden çöp üretiyordu.
- **Çözüm:** Metin blokları sayfadaki dikey konuma göre sıralandı, her blok bir paragraf sayıldı.

## 22.10.2026 — Temizleme kuralları ayarı
- PDF header/footer: rakamlar `#` ile normalize edilip 5+ sayfada tekrar eden satırlar bulundu (167 aday). Yalnızca
  header/footer *biçimindekiler* siliniyor ("Access for free at openstax.org", "78 3 • Orbits and Gravity").
  Tek sayfalarda "3.3 • Newton's ... 79" başlıkları 5 sayfa eşiğinin altında kaldığı için ayrıca biçim kuralı eklendi.
- **NFKC üs sorunu:** NFKC `10²³`'ü `1023`'e çeviriyor (bilgi kaybı). Önce üs ifadeleri `10^23` biçimine alınıyor.
- **HTML tekrar eden satırlar:** İlk sürüm, 2+% dokümanda tekrar eden her satırı siliyordu. Bu, Jüpiter uydu
  gruplarının sayfalarında ortak olan *bilgi paragraflarını* da her yerden siliyordu. **Düzeltme:** 100+ karakterlik
  tekrarlar ilk geçtiği dokümanda korunur, diğerlerinden atılır; kısa olanlar (menü, "Share", "Keep Exploring") silinir.
- NASA hub sayfalarındaki "…" ile biten kesik tanıtım cümleleri silindi (yarım cümle, bilgi taşımıyor).

## 22.10.2026 — StackExchange verisinde üs kaybı
`juliensimon/stackexchange-space-qa` cevaplarında üslü sayılar düz yazılmış: "The mass of the sun is
1.989 × 1030 kg" (doğrusu 10^30). 09 numaralı script `sayı × 10NN` kalıbını `× 10^NN`'e çeviriyor (üs 0 ile
başlamıyorsa ve 1–3 basamaklıysa).

## 22.10.2026 — StackExchange seçimi
33.519 kayıt → 10.568 uygun aday. Elenenler: cevapsız 4.891, düşük puan 9.822, uzunluk dışı 2.880, kapsam dışı
etiket (roket mühendisliği, şirket, yazılım...) 4.444, görsele bağlı 522, alan dışı 392. Sitelere göre %65
Astronomy / %35 Space oranında, soru puanı en yüksek ~580 soru seçildi.

## 22.10.2026 — Gemini modeli ve kota
- `gemini-2.5-flash` yeni kullanıcılara kapalı (HTTP 404). Erişilebilir modeller listelendi; `gemini-3.6-flash`
  (2 sn, akıcı Türkçe) üretici, `gemini-3.7-flash` yargıç olarak seçildi (farklı model → kendi çıktısını kayırma
  eğilimi azalır).
- Ücretsiz katman: **model başına günde 20 istek** (`generate_content_free_tier_requests`, limit 20). Yoğunluk
  (503) hatası alan çağrıların da kotadan düştüğü görüldü; SDK'nın kendi otomatik tekrarı da kota harcıyordu.
- **Kararlar:** (1) dört Flash modeli havuz olarak kullanılır, gerçekte kullanılan model her örnekte kaydedilir;
  (2) SDK otomatik tekrarı kapatıldı, 503'te aynı modelde tekrar denenmez; üst üste 3 yoğunluk hatasında script
  durur; (3) çağrı başına örnek sayısı artırıldı (uzun dokümanda 12, StackExchange'te 10, kapsam dışında 12);
  (4) yargıç, örneği üreten modelden farklı seçilir.

## 22.10.2026 — Pilot üretim (prompt v1 taslağı)
11 örnek (5 StackExchange, 6 kapsam dışı) incelendi. Talimatlar doğal, cevaplar kaynağa sadık, ret örnekleri
çeşitli. Sorunlar ve düzeltmeler:
- StackExchange'teki MathJax aynen kopyalandı (`$1.255 \times 10^{21} {\rm J}$`) → prompt'a "LaTeX kullanma,
  düz yaz" kuralı ve doğrulamaya `latex_artifact` kontrolü eklendi.
- Kaynak metindeki süslü parantezler (`{\rm J}`) Python `str.format` şablon doldurmasını bozdu → tek geçişli
  güvenli `fill()` fonksiyonuna geçildi.
Pilot çıktıları eski prompt'la üretildiği için veri setine alınmadı (`data/interim/pilot_v1_eski_prompt/`).

## 23.10.2026 — Wikipedia hız sınırı ve kategori düzeltmeleri
- Wikipedia indirmesi dakikada ~8 maddeye düşmüştü. Neden: Wikimedia'nın 2026'da getirdiği kural; iletişim
  bilgisi olmayan User-Agent "tanımsız" sayılıp **10 istek/dk** ile sınırlanıyor (HTTP 429, `retry-after`).
  User-Agent'a iletişim e-postası eklenince sınır 200 istek/dk oldu; hız ~54 madde/dk. Eşzamanlı istek ≤ 3.
- Bulunamayan kategori adları düzeltildi: EN "Natural satellites" → "Moons"; TR "Gökadalar" → "Galaksiler",
  "Göktaşları" → "Meteoritler", "Güneş Sistemi gezegenleri" kaldırıldı ("Gezegenler" kapsıyor). Türkçe
  gökada maddeleri önceki seçimde neredeyse hiç yoktu.
- İlk EN seçiminde 2.600 madde sınırı kategori sırasına göre uygulandığı için listenin sonundaki 8 kategori
  (Telescopes, Astrophysics, Observational astronomy, Astronomical coordinate systems, Celestial mechanics,
  Eclipses, Meteoroids, Planetary science) hiç temsil edilmiyordu. Kapsam dengesi için bunlar da eklendi
  (EN toplam 3.576 aday). Mevcut seçim bozulmadan yalnız eksik kategoriler tamamlandı.

## 23.10.2026 — Instruction üretimi 1. gün
- Corpus beklenirken corpus'a bağlı olmayan işler üretildi: 45 Stack Exchange işi (449 soru) + 10 kapsam dışı
  işi → 571 örnek, 55 çağrı.
- **Sorun:** "Son başarılı modeli önce dene" kuralı, Flash modeller anlık yoğunken yedek lite modele geçip ona
  takıldı; 46 iş `gemini-3.5-flash-lite` ile üretildi. Ölçüm: lite cevaplar ortalama ~410 karakter (Flash
  ~1.050), kanıt kontrolünden geçme %68 (Flash %96), yazım hataları var.
- **Karar:** lite modeller yalnızca tüm Flash modellerinin günlük kotası bittiğinde kullanılır; anlık 503'te
  lite'a düşülmez. Lite ile üretilmiş Stack Exchange işleri, doküman işleri bittikten sonra kota kalırsa Flash
  ile yeniden üretilecek; kalmazsa yalnız tüm kontrolleri geçen lite örnekleri tutulup kartta belirtilecek.

## 23.10.2026 — Corpus ilk tam çalıştırma ve düzeltmeler
İlk tam çalıştırma: 17.520 ham → 16.797 doküman, 18,1 M token. Sonuçlar gözden geçirilince iki sorun bulundu:

**1. Kaynakça/yayın listesi sayfaları.** En uzun dokümanlar "Voyager Bibliography" (242 bin token), "LRO
Publications" gibi yüzlerce satırlık makale listeleriydi. Wikipedia metinlerinde de "Selected publications"
bölümleri ve kaynak listesi kalıntıları vardı. Doküman düzeyinde "atıf oranı" denemesi işe yaramadı: metin içi
atıflı düzgün düzyazıyı da ("Eridanus II": "...(Bechtol et al., 2015)") liste sanıyordu.
- **Çözüm:** satır düzeyinde kural: "Soyadı, A. B. (yıl). Başlık. Dergi, cilt, doi" biçimiyle *başlayan*
  satırlar silinir; metin içi atıflar korunur. 5.522 satır silindi; düzyazı dokümanlarından silinen 45 rastgele
  satırın 45'i de gerçek kaynakça girdisiydi. Satırlarının yarısından fazlası kaynakça olan 5 sayfa
  `reference_list` nedeniyle elendi. Wikipedia bölüm listesine "Publications", "Selected works", "Yayınları",
  "Eserleri" eklendi.

**2. Wikipedia'da alan dışı maddeler.** Kategori gezintisi alt kategorilere indiği ve en uzun maddeler önce
seçildiği için "Warhammer 40,000" (Milky Way in fiction), "Hanford Site" (Astrophysics altı), Doctor Who
bölümleri, bayraklar (yıldızlı bayrak kategorileri), genel spektroskopi ve jeomorfoloji maddeleri girmişti.
Terim yoğunluğu filtresi bunları yakalamıyordu: "space", "earth", "radio", "mission" gibi genel kelimeler
alan dışı metinlerde de geçiyor. Giriş paragrafında hiç astronomi terimi olmayan 272 madde vardı.
- **Çözüm:** her maddenin kendi Wikipedia kategorileri çekildi (`page_categories.json`) ve
  `out_of_domain_category` kuralı eklendi: en az bir kategori astronomi/uzay konulu olmalı; kurgu, film, oyun,
  bayrak, arma, mitoloji kategorileri sayılmaz; sözde bilim, ezoterik ve dinî kozmoloji kategorileri maddeyi
  doğrudan dışarıda bırakır. Çok kategorili maddede tek astronomi kategorisi varsa giriş paragrafına da bakılır
  (Hanford: 22 kategoriden yalnız biri, girişte astronomi yok). Kategorisi kendine özgü olan az kategorili
  maddelerde ("Viking programı", "Superbubbles") karar giriş paragrafına göre verilir.
- **Kalibrasyon sırasında yakalanan hatalar** (her turda elenen/tutulan farkı elle incelendi):
  - `re.IGNORECASE`, Türkçe "ı" ile "i"yi eşit sayıyor: "takımyıldızı" kalıbı "dizi"ye uydu ve "Kalp Bulutsusu"
    gibi maddeler eleniyordu. Bu yüzden büyük-küçük harf duyarlı eşleşmeye geçildi.
  - Türkçe "kozmoloji" "kozmolog" kalıbına uymuyordu ("Kozmoloji" maddesinin kendisi eleniyordu).
  - Alt dizgi tuzakları: "pluto" ⊂ "plutonium", "rover" ⊂ "controversies", "meteor" ⊂ "meteorology". Kelime
    sınırı ve olumsuz ileriye bakma ile düzeltildi.
  - "Astrology" kategorisini doğrudan dışlamak yanlıştı: Wikipedia ekliptik, tutulma, Ay evresi ve Tycho Brahe
    maddelerini de "Technical factors of astrology" altına koyuyor. Astroloji kategorileri yalnız *sayılmıyor*.
- Sonuç: 356 madde elendi. Bilinen sınır vakaları: "Albedo" (Wikipedia'da yalnız iklim kategorilerinde) elendi;
  "Spectral line", "Doppler effect" gibi genel fizik maddeleri de elendi (kategorileri yalnız spektroskopi/fizik).

**Son durum (Corpus v1.0):** 16.436 doküman, 16,29 M token (train 14.790 / val 828 / test 818). Önceki en uzun
doküman 242 bin token iken artık 58 bin token ("Dawn Mission Status", görev günlüğü, gerçek içerik).
İngilizce Wikipedia token'ların %48'i, dokümanların %20'si: maddeler uzun. Ansiklopedik kapsam için tutuldu;
CPT'de kaynak bazlı örnekleme yapılabilir (kartta not edildi).

## 23.10.2026 — Doküman işleri
- İlk iş oluşturma, kotayı doküman başına 12 örnek varsayarak doküman sayısına çeviriyordu. Gerçekleşen ortalama
  11,7 olunca 369 örnek açık kaldı. Bu yüzden aday doküman sayısı bilerek fazla tutuluyor ve kota dolunca duruluyor.
  Sonuç: 243 doküman, 2.856 örnek (kota tam). Henüz üretilmiş doküman örneği olmadığı için iş listesi yeniden
  kuruldu.
- APOD dokümanlarından iş çıkmadı: en uzun APOD metni ~350 token; bir işten 6–14 örnek için en az 3.000
  karakter gerekiyor.

## 23.10.2026 — Ücretsiz katman kapasitesi ve lite modeller
- 23.10 kota gününde (10:00–13:51) dört Flash modeli de "günlük kota doldu" (429, PerDay) yanıtı verdi. Kayıtlara
  göre model başına yalnız 7–13 istek yapılmıştı (başarılı + 503), yani 20'lik sınırdan az. SDK'nın gizli
  tekrar denemesi yapmadığı kontrol edildi (`HttpRetryOptions(attempts=1)` → `stop_after_attempt(1)`). Sonuç:
  503 ile geri çevrilen istekler de kotadan düşüyor ve sayım bizim gördüğümüzden hızlı ilerliyor. Bir günde
  Flash ile yalnız 15 iş başarıyla tamamlandı. Bu hızla kalan 237 doküman işi ~16 gün sürerdi.
- Lite modellerle 4 doküman işi ayrı bir dosyada denendi (veri setine alınmadı):

  | Model | Örnek | Kanıt kontrolü | Ort. cevap |
  | --- | --- | --- | --- |
  | Flash (mevcut 71 doküman örneği) | 71 | %100 | 745 karakter |
  | gemini-3.5-flash-lite | 24 | %100 | 406 karakter |
  | gemini-3.1-flash-lite | 10 | %100 | 349 karakter |

  Lite cevaplar kaynağa sadık ve akıcı ama daha kısa; tek tük yazım/terim hatası var ("bır", "inflaton" için
  "şişkin").
- **Karar (Eda):** ücretsiz katmanda kalınır; her gün önce Flash kullanılır, Flash'ın günlük kotası bitince lite
  modellerle devam edilir. Kodda bir eksik vardı: Flash kotası bir çağrının içinde bitince program lite'a
  geçmeden duruyordu (`llm.py` kademe mantığı). Bu düzeltildi ve sahte istemciyle 5 durum test edildi. Anlık 503'te
  yine lite'a inilmez. Her örneğin `generator_model` alanı kartta model dağılımı olarak raporlanır.
- **Kota sıfırlanma varsayımı yanlıştı.** Döngü yeniden başlatılınca, 13:51'de "günlük kota doldu" diyen
  gemini-3.7-flash 14:20'de normal yanıt verdi. Belgelere göre sınır Pasifik gece yarısı sıfırlanıyor, ama
  gözlenen davranış son 24 saati sayan kayan bir pencere. Önceki gün öğleden sonra yapılan istekler 24 saati
  doldurdukça hak geri geliyor. Kod buna göre değiştirildi:
  - kotası dolan model 30 dk sonra yeniden denenir (`quota_recheck_minutes`); reddedilen 429 istekleri kotadan
    düşmez;
  - tüm modeller doluysa döngü sabahı beklemez, 60 dk sonra yeniden dener;
  - teşhis için 429 hatasının kota kimliği ve değeri `logs/llm.log`'a yazılır.

## 23.10.2026 — Lite modelde Türkçe karakter kaybı
- Lite ile toplu üretimden sonra rastgele örnek okunurken bazı çıktıların ç, ğ, ı, ö, ş, ü olmadan yazıldığı
  görüldü: "Asagidaki metne gore baslangic duzeyinde bir coktan secmeli soru olustur", "Adim 1: ... dogrulanmis
  otegezegen". Dil tespiti bunları Türkçe saydığı için hiçbir kontrol yakalamıyordu.
- Ölçüm: gemini-3.5-flash-lite örneklerinin %19,7'si (225/1.140), Flash örneklerinin %0'ı (0/171). Sorun çağrı
  düzeyinde: kusurlu örneklerin 214/225'i, çıktısının ≥%70'i kusurlu 20 işten geliyor; 80/105 lite işi tamamen temiz.
- Tespit kuralı (`scripts/turkish_check.py`): (a) cevapta Türkçe'ye özgü harf oranı < %1,5 (doğal Türkçede
  ~%8–11; çoktan seçmeli JSON anahtarları sayılmaz) veya (b) doğru Türkçede kelime olarak geçmeyen
  karaktersiz biçimler ("icin", "gore", "yildiz", "olustur"...). Talimatın yalnız ilk 300 karakterine bakılır,
  çünkü özetleme talimatları İngilizce kaynak metin içerebilir. İlk sürümde "sonuc\w*" kalıbı doğru yazılmış
  "sonucu"/"sonucunda"yı da yakaladı (Flash'ta 1 yanlış alarm); kalıp yalnız "sonuc" olarak daraltıldı.
- **Çözüm:** üç katman:
  1. `10_generate_instructions.py`: bir işin örneklerinin ≥%30'u kusurluysa çıktı kaydedilmez ve iş yeniden
     denenir (3 başarısız denemeden sonra atlanır);
  2. `11_verify_instructions.py`: kalan tek tük kusurlu örnekler `turkish_chars_missing` ile elenir;
  3. `scripts/requeue_jobs.py`: önceden üretilmiş 24 kusurlu işin (239 örnek; 19 doküman, 4 Stack Exchange,
     1 kapsam dışı) örnekleri `data/interim/archive/`'e taşındı ve işler yeniden kuyruğa alındı
     (`removed_instructions.csv`, stage=regen).
- İlk yeniden denemede kuyruğa alınan 24 işin 14'ü temiz çıktı, 10'u yine kusurluydu. Yeni işlerde reddetme
  nadirdi. Yani bazı işler lite'ta tekrar tekrar kusur üretiyor. Üç başarısız denemede iş kalıcı olarak
  atlanacağı için kural eklendi: lite'ta iki kez Türkçe karakter kusuru veren iş yalnız Flash ile denenir. O an
  Flash kotası yoksa iş atlanmaz, ertelenir (`llm.force_exclude`, sahte istemciyle test edildi).

## 23.10.2026 (akşam) — Döngünün sürekliliği, geçici hata sınıflaması, ek paket
- **Döngü oturumla birlikte kapandı.** VS Code içinden arka planda başlatılan döngü, oturum kapanınca 16:17'deki
  45 dakikalık beklemede sonlandı ve 20:09'a kadar hiçbir şey üretilmedi. Döngü artık Windows Görev
  Zamanlayıcı ile oturumdan bağımsız çalışıyor (`AstroTutorInstructionLoop`, oturum açılınca da başlar;
  `scripts/windows/run_loop_hidden.vbs`). İki döngünün aynı dosyalara yazmaması için işletim sistemi kilidi
  (`logs/instruction_loop.lock`) eklendi. İş bitince `logs/instruction_loop.DONE` yazılır, sonraki
  tetiklemeler hiçbir şey yapmaz. Kilit iki süreçle test edildi.
- **Geçici hata kalıcı sanılıyordu.** `JOB_SE_0022` için iki Flash modeli 503, ikisi 429 (kota) verdi. İstemci
  yalnız son hatayı (429) bildirdiği için üretim script'i bunu kalıcı hata sayıp işi üçüncü denemede atladı.
  - `TransientError` eklendi: çağrıdaki bütün hatalar geçiciyse (503, kota, dakikalık sınır, bağlantı kopması
    WinError 10054) iş kalıcı hata sayılmaz.
  - Kalıcı sayılan tek durum, dört denemede de geçersiz JSON.
  - 12 durumla sahte istemci testi yapıldı.
  - `JOB_SE_0022`'nin yanlış "atlandı" ve 429 kayıtları geri alındı (yedek: scratchpad).
- **Ön doğrulama (yargıçsız, `11 --no-judge`).** 2.956 ham örnekten 2.806'sı kural ve kanıt kontrolünden geçti.
  Başlıca elenme nedenleri: Türkçe karakter eksik 51, bozuk çoktan seçmeli JSON 34, kaynakta olmayan kanıt 20,
  görülmeyen metne atıf 17. Tahmini toplam (kalan 36 Flash işiyle) ~3.190, yargıç ve insan kontrolünden önce.
  Çoktan seçmeli türde lite'ın verimi %74 (tahmini 368, hedef 476).
- **Karar: ek paket `ek1`.** 3.000 alt sınırı, 36 Flash işinin tamamlanmasına bağlı kalmasın ve tür dağılımı
  hedefe yaklaşsın diye, henüz işi olmayan 33 dokümandan 283 örneklik ek doküman işi eklendi (128 çoktan
  seçmeli; iş başına aynı türden en fazla 4). Kotalar `config.yaml: instruction.supplement`'te. Var olan işler
  değişmedi; aynı doküman iki kez kullanılmadı.
- Seviye alanında bir örnekte baş boşluğu (" ileri") görüldü. Doğrulamada normalleştiriliyor; geçersiz seviye
  `invalid_level` ile eleniyor.

## 24.10.2026 — Gece uykusu
- Bilgisayar 00:38'de uykuya geçti, 09:33'te uyandı ("Uyku Nedeni: Application API", yani açık bir uyku komutu;
  boşta kalma süresi zaten "asla"). Uykuda bekleme sayacı da durduğu için 9 saat hiçbir deneme yapılmadı. Döngü
  artık `SetThreadExecutionState` ile Windows'un kendiliğinden uykuya geçmesini engelliyor. Kullanıcının açık uyku
  komutu bununla engellenemez.

## 24.10.2026 — Near-duplicate eşiğinin incelenmesi ve ikinci geçiş (06b)
- 50 aday çift (25'i Jaccard ≥ 0.85, 25'i altı) tam metinleriyle karşılaştırıldı (Claude ön incelemesi,
  `reports/qc/near_dup_pairs_review.csv`; Eda'nın kararı ayrı sütunda):

  | | Gerçek tekrar | Farklı doküman |
  | --- | --- | --- |
  | Eşik üstü (elendi) | 25 | 0 |
  | Eşik altı (tutuldu) | 18 | 7 |

  (Son örneklem. 05 inceleme örneklemini LSH sorgu sonuçlarının sırasına göre seçiyordu; bu sıra çalıştırmadan
  çalıştırmaya değiştiği için aynı seed ile farklı çiftler çıkıyordu. Listeler örneklemeden önce sıralanınca
  örneklem tekrarlanabilir oldu (iki çalıştırmada aynı imza). Yeni örneklemin 12 çifti önceki incelemeyle
  ortaktı, 38 çift yeniden incelendi. Tekrar ayıklama kararları sıralı yapıldığı için bu sorundan etkilenmiyordu.)

  Eşik hiç yanlış eleme yapmadı, ama APOD'un aynı açıklamayı yıllar sonra küçük düzeltmelerle ("above" →
  "featured", başlık satırı, altbilgi) yeniden yayımladığı sayfaları ve NASA şablon sayfalarını kaçırdı. Kelime
  5-gram Jaccard'ı, kısa metinlerde dağınık küçük düzeltmelere çok duyarlı.
- Corpus taraması (LSH 0.5): Jaccard 0.6–0.85 aralığında 190 çift, bunların 46'sı farklı kümelerde (sızıntı riski).
  APOD'da 0.5–0.65 aralığındaki çiftler bile çoğunlukla aynı başlıklı yeniden yayın (karakter benzerliği 0.83–0.94).
- Genel eşik **düşürülmedi**: NASA'nın Jüpiter/Neptün uydu sayfaları ortak şablon paragrafına rağmen farklı uyduların
  keşif tarihi, keşfeden kişi ve boyut bilgisini taşıyor ve Jaccard 0.74'e kadar çıkıyor. Wikipedia'da da farklı
  NGC/uydu taslak maddeleri benzer şablonlu.
- **Çözüm (`scripts/06b_repost_dedup.py`):**
  - APOD: kelime Jaccard ≥ 0.5 ve karakter dizisi benzerliği (difflib) ≥ 0.85; NASA Science: ≥ 0.75 ve ≥ 0.90.
    Wikipedia'ya uygulanmaz.
  - 139 doküman çıkarıldı (136 APOD, 3 NASA Science); 33 çift farklı kümelerdeydi. Karakter benzerliği en düşük
    çıkarılan çiftler elle kontrol edildi, hepsi yeniden yayındı.
  - Çiftten en son yayımlanan tutuldu: yeniden yayında bilgiler güncelleniyor (Veil Nebula yaşı 2009'da "7,500",
    2012'de "9,000" yıl). İlk sürüm ilk yayımlananı tutuyordu, düzeltildi.
  - Ayrıca 84 APOD dokümanından site duyurusu satırları silindi ("Follow APOD on...", "Gallery: ...",
    "Open Science: Browse ...").
- **Neden ayrı adım:** bu sorunlar instruction üretimi başladıktan sonra bulundu. 03 veya 05 değiştirilseydi
  `DOC_` kimlikleri kayacak ve instruction örneklerinin kaynak bağı kopacaktı. 06b, 06'dan sonra çalışıyor,
  kimlikleri ve kümeleri değiştirmiyor, yalnız satır ve doküman çıkarıyor. Hiçbir instruction kaynağı çıkarılmadı
  (kontrol edildi: eksik kaynak 0). İkinci çalıştırmada değişiklik yapmıyor ve kayıtları ezmiyor.
- Corpus v1.0 (bu aşamada): 16.297 doküman, 16,26 M token. Son hâli için aşağıdaki bölümlere bakın.

## 24.10.2026 — Kaybolmuş üsler (corpus elle incelemesinde bulundu)
- İncelenen ilk dokümanlardan "Magnetar" (Wikipedia EN): "~109 to 1011 T". Doğrusu 10^9–10^11 T.
  Wikipedia'nın düz metin servisi (TextExtracts) HTML üst simgelerini (<sup>) siliyor; trafilatura (NASA Science)
  ve PyMuPDF (OpenStax, üs yazı konumuyla verilmiş) da aynısını yapıyor. 03'teki "üs koruma" kuralı yalnız Unicode
  üst simge karakterleri (²³) içindi ve bu durumu kapsamıyordu.
- Taramada etkilenen doküman: Wikipedia EN 602, TR 117, OpenStax 20, NASA Science 6, arXiv 2. Bilim öğreten bir
  model için ağır bir hata ("Güneş'e uzaklık 1.5 × 108 km").
- **Çözüm (`scripts/exponent_fix.py`, 06b adım 0):** yalnız belirsizliği olmayan kalıplar düzeltilir:
  (A) "<sayı> × 10NN" (harf "x" yalnız ondalıklı ve en fazla 2 basamaklı katsayıdan sonra),
  (B) "10NN–10NN <birim>", (C) "~10NN <birim>". 25 birim testi yazıldı. Bulunan yanlış pozitifler testlere eklendi:
  - "1024×1024 pixels" ve "103 × 104 miles": 3+ basamaklı ondalıksız katsayı bilimsel gösterim değil;
  - "1076.8 x 1057.4 x 1052.6 kilometers": üssün arkasından ondalık gelemez;
  - arXiv "R ~ 10-11 kpc" (10 ile 11 kpc): aralık ve "~" kalıplarında negatif üs yalnız Unicode eksi (−) ile kabul edilir.
  - Zincirleme çarpım ("6.7 × 10−8×10−18") ilk sürümde iki geçişte tamamlanıyordu. Artık tek çalıştırmada
    kesinleşiyor (tüm corpus'ta ikinci geçiş 0 değişiklik).
- Sonuç: 747 dokümanda 1.934 ifade düzeltildi. Belirsiz kalanlar (ör. "(1031 erg/s)", "10-16 ila 10-7 gram")
  düzeltilmedi.
- **Instruction verisine etkisi:** Gemini'ye bu metinler üssüz verilmişti. Taramada 3.305 ham örnekten yalnız 2'sinde
  üs kaybı vardı (ör. "Güneş'in kütlesi 1.99 x 1030 kg"); `11_verify`'a `exponent_loss` kuralı eklendi. Kanıt
  kontrolü "^" işaretini yok sayıyor, çünkü alıntılar eski metinden kopyalandı ("108" = "10^8").
- **NASA sözlük sayfalarında terim kaybı (corpus incelemesi).** "Glossary - B" yalnız tanımları içeriyordu; "biomass",
  "bow shock" gibi terimler yoktu. Neden: 03'teki "kısa yalnız satır" kuralı (rakamsız < 20 karakter) terim satırlarını
  da siliyordu. Sözlük sayfalarında bu kural artık uygulanmıyor ve "A | B | C | ..." harf dizini siliniyor.
  03–08 yeniden çalıştırıldı; kimlik kümesi, raw_id eşlemesi ve kümeler birebir aynı kaldı, yalnız 20 sözlük
  sayfasının metni değişti (yedekle karşılaştırıldı).
- **NASA basın bülteni künyeleri ve kişisel veri (corpus incelemesi).** NASA Science metinlerinin sonunda "Text
  credit: ...", "Media Contact: ⏎ <ad> ⏎ <merkez> ⏎ <telefon>", "For more information ... visit: <URL>" satırları
  vardı. Taramada **348 e-posta adresi ve 183 telefon numarası** bulundu. Bunlar kamuya açık basın iletişimleri,
  ama kişisel veri ve alan bilgisi taşımıyor.
  - Çözüm (`scripts/press_boilerplate.py`, 06b adım 1b; yalnız NASA kaynakları): iletişim blokları, e-posta/telefon
    içeren kısa satırlar, kredi satırları, kısa "daha fazla bilgi" çağrıları, yalnız bağlantı satırları, "###"
    ayraçları silinir. Uzun (düzyazı) satırlardaki e-posta/telefon "[e-posta]"/"[telefon]" ile maskelenir.
  - **Hata ve düzeltme:** ilk sürüm "Contact:" başlığından sonra boş satıra kadar bütün kısa satırları siliyordu.
    Satırları ~70 karakterde kırılmış ve boş satırı olmayan eski bir bültende (DOC_009307, Io) başlık ve tarih
    dışındaki bütün metni sildi. Rastgele 45 silinen satır incelenirken yakalandı. İletişim bloğu artık en fazla
    6 satır ve satır başına en fazla 8 kelime ile sınırlı; bu durum için test eklendi. 06b, bu adımda metninin
    %30'undan fazlasını kaybeden dokümanları uyarı olarak logluyor. Kalan tek doküman bir iletişim/bağlantı
    sayfası (DOC_011295, Lucy media resources).
  - Sonuç: 478 dokümanda künye/iletişim satırları silindi (aşağıdaki iki kural eklendikten sonraki son hâl: 531 doküman;
    `reports/dedup2_summary.json`). NASA kaynaklarında kalan e-posta/telefon: 0.
    Instruction örneklerinde e-posta/telefon yoktu (tarandı); yine de `11_verify`'a `contains_pii` kuralı eklendi.
  - Künye satırları kalkınca bir APOD çifti daha yeniden yayın eşiğini geçti (toplam 140).
  - İnceleme sırasında iki kalıntı daha görüldü ve dar kurallarla eklendi: tek başına duran merkez künyesi satırı
    ("NASA's Goddard Space Flight Center, Greenbelt, Md."; en fazla 10 kelime; 160 satır) ve paragraf sonuna yapışmış
    "For the full text and image link to:". "## " ile işaretli başlıklar korunuyor (testli).
  - Temizlikten sonra içeriği yalnız iletişim kalan dizin sayfaları ("/media-contacts/", "/media-resources/",
    "/contact/"; 1000 karakterden kısa) `contact_page` nedeniyle çıkarıldı (7 doküman). Bu sayfalarda tablolarda
    personel adları kalıyordu. 1000 karakterden uzun "Eclipses media resources" sayfası gerçek içerik taşıdığı için
    tutuldu. 300 karakterin altına düşen 1 doküman `too_short_after_06b` ile çıktı.
- Corpus (bu aşamada): 16.288 doküman, 16,25 M token. Son hâli aşağıda.

## 24.10.2026 — Corpus elle incelemesi: ön tur, düzeltmeler ve final örneklem
- **Ön inceleme turu.** İlk örneklemin incelenmesi sırasında bulunan sorunlar corpus genelinde düzeltildi:
  kaybolmuş üsler, sözlük terimleri, NASA künye satırları ve kişisel veri, APOD yeniden yayınları, iletişim
  sayfaları. Hepsi 06b'de, kimlikler korunarak yapıldı (yukarıdaki bölümler). Ek olarak:
  - **Kurgu/eser maddeleri:** "Treasure Planet" (Disney filmi) ve 3 eser maddesi, kendi adlarını taşıyan tek bir
    "astronomi" kategorisiyle filtreyi geçiyordu. Madde bir eser kategorisi (film/roman/şarkı) taşıyor ve kendi
    adlı kategori dışında astronomi kategorisi yoksa çıkarılıyor (06b 1d; 4 madde). Kendi adlı kategoriyi genel
    olarak saymamak "Astronomi tarihi" ve "Light pollution" maddelerini de eleyeceği için yapılmadı.
  - **arXiv alt konuları:** 05'te arXiv kategorisi yalnız ek puandı; astro-ph.HE makalelerinin %92'si (kuasar ve
    blazarlar dahil) "stars", astro-ph.GA'nın 246'sı "stars" etiketi almıştı. 06b 1e: GA→galaxies, CO→cosmology,
    IM→observatories_telescopes doğrudan; SR (yıldız/Güneş), EP (ötegezegen/gezegen/Güneş Sistemi) kategoriye
    uygun alt konular arasında anahtar kelimeyle; HE için ayrı terimler (güçlü AGN işareti ≥ 2 → galaxies; yoksa
    kompakt nesne/AGN/kozmoloji puanı; sinyal yoksa general_astronomy). 1.307 arXiv dokümanı yeniden etiketlendi.
    Wikipedia'da tarama kategorisini belirleyici yapmak denendi ama örneklemde yeni hatalar üretti (Messier 13 →
    galaxies), uygulanmadı.
- **Örneklemin değişmesi.** 13 tabakalı örneklemi kaynak içindeki karıştırma sırasıyla seçtiği için corpus'tan
  doküman çıktıkça örneklem değişti. Final ölçüm, corpus dondurulduktan sonraki örneklem üzerinde yapıldı.
- **Corpus dondu** (24.10.2026 10:59): 16.284 doküman, 16,23 M token; train 14.660 / validation 819 / test 805;
  md5 (ilk 12): train `088a165bf97b`, validation `3f9a0eca2f20`, test `da9a92c050c8`.
- **Final örneklem (100 doküman), Claude ön incelemesi:** 88 uygun / 12 sorunlu.

  | Ölçüt | Başarılı |
  | --- | --- |
  | okunabilir | 100 |
  | doğru alan | 98 |
  | extraction doğru | 95 |
  | header/footer temiz | 100 |
  | bozuk karakter yok | 100 |
  | metadata doğru | 93 |

  Sorunların dağılımı:
  - alt konu hatası 7 (arXiv dışı kaynaklarda, anahtar kelime yöntemi);
  - Wikipedia formül kalıntısı (MathML'den başıboş rakam satırları) 2;
  - alan dışı 2 (Ay festivali maddesi, NASA'nın Yer bilimi kısaltma sözlüğü);
  - SSS sorularının çıkarılmaması 1;
  - tablo eksik liste sayfası 1.

  Ayrıca 5 küçük kelime birleşmesi/bölünmesi (APOD bağlantı metinleri) not edildi ama sorunlu sayılmadı. Nihai
  karar Eda'nın (`son_karar`).
- Bilinen küçük kusur (düzeltilmedi): kaynaktaki bozuk kodlanmış kesme işareti "¹" → "^1" ("Saturn^1s"; 4 örnek).
- 06b'nin tekrar çalıştırılması kayıtları iki kez ezdi (yedekten geri alındı). Sebebi, adımın işlenmiş veriye
  ikinci kez uygulanabilmesiydi. Artık her doküman `postprocess: "06b"` işareti taşıyor; işaretli veriye adım
  uygulanmıyor. 07 bu alanı koruyor.

### 24.10.2026 — Corpus ve near-duplicate incelemeleri: nihai karar
Eda, ön inceleme kararlarını onayladı: corpus örneklemi (100 doküman: 88 uygun / 12 sorunlu) ve near-duplicate
eşik tablosu (50 çift). `son_karar` / `son_karar_tekrar_mi` = ön inceleme kararı, `insan_notu` = "onay: ...".
14 ve 15 bunu "grup üyesinin onayı" olarak yazar; onaylanan kararlar için ayrıca uyuşma oranı hesaplanmaz.

## 24.10.2026 — Çoktan seçmeli örneklerde cevabı talimatta verilmiş örnekler
- Sunum için örnek seçerken bir çoktan seçmeli örneğin talimatının "Bu bilgilere dayanarak hazırlanan çoktan
  seçmeli soruyu cevapla: ... A) William Herschel - 1785 ..." biçiminde olduğu görüldü. Görev türü "metinden soru
  üretme" olduğu hâlde soru, şıklar ve bazen doğru cevap talimatın içindeydi; cevap talimatın JSON kopyasıydı.
  Böyle bir örnek modele soru üretmeyi değil, verilen soruyu kopyalamayı öğretir. Hiçbir kontrol yakalamıyordu
  (JSON geçerli, kanıt kaynakta var).
- Ölçüm (446 doğrulanmış çoktan seçmeli örnek): soru kökü talimatta 45, şıklar da talimatta 33, doğru cevap da
  talimatta (`"dogru_cevap": "B"`) 29 → toplam 107 (%24). 96'sı lite, 7'si Flash örneği.
- **Çözüm:**
  1. `11_verify_instructions.py`: `mcq_answer_in_instruction` kuralı (cevaptaki soru kökü ≥ 25 karakter
     normalize edilmiş hâliyle talimatta geçiyorsa, talimatta 3+ şık satırı veya doğru cevap anahtarı varsa elenir).
     Kuraldan geçen örneklerden rastgele 20'si okundu: 3'ü yine sorunluydu ("Soru: ..." etiketli kök farklı
     kelimelerle; soru olmadan "ilgili soruyu yanıtlayınız" diyen tutarsız talimat). Kural genişletildi (satır içi
     şıklar, "Soru:" etiketi, "soruyu/soruları ... yanıtla/cevapla" kalıbı; "soru hazırlayıp JSON formatında
     yanıtlayın" ve "bazı soruları yanıtlayamaz" gibi doğru ifadeler 11 durumlu testte yakalanmıyor). Ek elenen
     40 örneğin 40'ı da elle kontrol edildi, hepsi gerçek kusur. Yeni rastgele 20'lik örneklemde kusur yok.
     Ayrıca 12 talimatın sonundaki tek başına "{" artığı doğrulamada atılıyor (normalleştirme).
  2. Prompt `v1.1` (`prompts/v1.1/`): v1'in kopyası; yalnız çoktan seçmeli tanımına "talimatta soru, seçenek
     veya doğru cevap yer almaz" kuralı eklendi. Bundan sonraki üretimde (kalan 13 iş + ek2) v1.1 kullanılır;
     her örneğin `prompt_version` alanı hangi sürümle üretildiğini gösterir. ek2 başlar başlamaz lite'ın ilk 8
     çıktısı Türkçe karakterleri düşürülmüş olduğu için reddedildi (ret mekanizması çalıştı). Teşhis için aynı iş
     kaydedilmeden bir kez daha üretildi: bu kez 5 örneğin 5'i temiz. Kusur çağrıdan çağrıya değişiyor ve belli
     saatlerde yoğunlaşıyor (23.10'da 14-16 arası 90 ret). v1.1 sistem prompt'una ayrıca "Türkçeye özgü harfleri
     ASCII karşılıklarıyla değiştirme" kuralı (10. kural) eklendi.
  3. Doğrulanan örnek 3.308 → 3.180 (yargıçsız); çoktan seçmeli 446 → 305, payı %13,5 → %9,6 (hedef %14). Ürünün ana işlevi soru
     üretmek olduğu için **ek paket `ek2`**: henüz işi olmayan 34 dokümandan 170 çoktan seçmeli örnek
     (doküman başına en fazla 5; seed 13). Lite'ın bu türdeki verimi ~%57 (Flash ~%86) olduğu için kota hedefin
     üzerinde tutuldu. Var olan işler değişmedi; aynı doküman ikinci kez kullanılmadı.
- `09`: `supplement` artık paket listesi; tek türlü pakette aday doküman sayısı doküman başına kapasiteye göre
  hesaplanıyor (ek1 ve ana iş listesi için hesap değişmedi, yeniden üretilebilirlik korunuyor).
- **v1.1'in etkisi (ilk 100 ek2 örneği, lite):** kural kontrolünde temiz 89, talimatta soru 10, bozuk JSON 1
  (v1'de çoktan seçmeli lite örneklerinin ~%24'ü sızıntılıydı). 10 sızıntının 10'u 2 işten geliyor; sorun Türkçe
  karakter kaybı gibi çağrı düzeyinde. Bu yüzden:
  - kontrol `scripts/mcq_check.py` modülüne taşındı (10 ve 11 aynı kuralı kullanıyor);
  - `10_generate_instructions.py`: bir işin çoktan seçmeli örneklerinin ≥ %30'u sızıntılıysa çıktı kaydedilmez,
    iş yeniden denenir (3 başarısız denemede atlanır);
  - v1.1 ile üretilip sızıntılı çıkan 4 ek2 işi (20 örnek) `requeue_jobs.py --reason mcq --prompt-version v1.1`
    ile arşivlenip yeniden kuyruğa alındı (`removed_instructions.csv`, stage=regen). v1 ile üretilmiş 73 sızıntılı
    iş yeniden üretilmedi: bu işlerin ~600 sağlam örneği de atılacaktı; sızıntılı örnekler 11'de tek tek elenir.
- **Envanter ve özetler:** `reports/source_inventory.csv` 23.10'daki kısmi veriyle yazılmış kalmıştı (çoğu kaynak 0);
  15 her çalıştırmada final veriden yeniden yazıyor, ham doküman ve token sütunları eklendi. `split_summary.json`
  06b öncesi sayıları taşıyordu; 08 artık final kümelerle yeniden yazıyor. `instruction_sources_summary.json`
  ek paket eklenirken Stack Exchange eleme nedenlerini `{}` olarak yazıyordu (kayıtlar CSV'de duruyordu); düzeltildi.

## 24.10.2026 — Görünmeyen metne atıf (sınıflandırma ve cevaplar) ve ek paket ek3
- Görev türü uzunluk taraması: sınıflandırma talimatlarının çoğu kısa (medyan 150 karakter) ama "metinde geçen
  molekülleri sınıflandır" diyor; talimatta ne metin ne öğe listesi var. Kural, sınıflandırmayı "metin içeren tür"
  saydığı için yakalamıyordu. Ayrıca metin verilmeyen türlerde 52 cevap "Kaynakta verilen bilgiye göre ...",
  "Kaynak metne göre ..." diyordu (çoğu adım adım problem çözme). Eğitimde cevaplar öğrenildiği için model
  görünmeyen bir kaynağa atıf yapmayı öğrenirdi. Prompt'un 5. kuralı bunu yalnız talimatlar için yasaklıyordu.
- **Çözüm (11):** (a) sınıflandırmada talimat 300 karakterden kısa (pasaj yok), atıf ifadesi var ve 3'ten az öğe
  ayırıcısı varsa `references_unseen_text`; (b) metin içermeyen türlerde cevapta atıf ifadesi varsa
  `response_references_unseen_text`. Atıf kalıbına "kaynaktaki", "metindeki", "dokümandaki", "kaynak metin..."
  eklendi; "kaynaktan" eklenmedi (taramada çoğunlukla "ışık kaynağından" anlamında). Öğeleri sayan sınıflandırma
  talimatları ("Metinde adı geçen Uranüs, Neptün, Jüpiter ve Satürn'ü ... sınıflandır") cevapta atıf yoksa tutuldu.
  Elenenlerden rastgele 15'i okundu, hepsi gerçek kusur.
- Sonuç (yargıçsız): 3.184 doğrulanmış; sınıflandırma %2,2 (hedef %4), adım adım problem çözme %5,4 (hedef %7).
  Çoktan seçmeli ek2 ile %14,0'a çıktı.
- **Prompt v1.2** (`prompts/v1.2/`): v1.1 + kural 11 (cevaplarda da atıf ifadesi yok), kural 5'te sınıflandırma
  pasajlı türlerden çıkarıldı, sınıflandırma tanımına "öğeleri talimatta açıkça say", problem çözme tanımına
  "gerekli sayısal değerleri talimatta ver" eklendi. Bundan sonraki tüm üretim v1.2.
- **Ek paket ek3:** henüz işi olmayan 23 dokümandan 90 sınıflandırma + 75 problem çözme örneği (iş başına aynı
  türden en fazla 4; seed 14).

## 24.10.2026 — Değerlendirme seti sızıntı kontrolündeki hata
- Corpus ile değerlendirme setlerinin örtüşmesi ölçülürken toplam n-gram sayısı (5.853) dört set için az göründü.
  Neden: `eval_ngrams` yalnız `dtype == object` sütunlara bakıyordu; pandas 3.1'de metin sütunları `str` tipinde.
  Astrobench (3.846 soru), Hubble MCQ (1.052) ve Astro-mcqa (200) hiç okunmuyordu; yalnız astro-mcq'nun liste
  sütunları giriyordu. Yani Stack Exchange seçimi (09) ve instruction doğrulaması (11) sızıntıyı bir set için
  kontrol ediyordu.
- **Düzeltme:** metin tipi `is_object_dtype or is_string_dtype`; kimlik/etiket sütunları ve manifest dosyaları
  dışarıda; Hubble MCQ'nun soruların üretildiği bağlam pasajı (`source_document`) ayrı tutuluyor. Yeni toplam:
  203.375 soru/seçenek/açıklama 8-gram'ı (+65.771 bağlam 8-gram'ı).
- **Yeniden ölçüm:**
  - Instruction (doğrulanmış 3.184): 4 özetleme örneği 1–3 adet 8-gram paylaşıyor → 11'de `eval_overlap` ile elenir.
  - Örnekler Türkçe olduğu için n-gram kontrolü çeviriyi yakalayamaz; bu yüzden İngilizce kaynaklar da tarandı:
    449 Stack Exchange kaynak sorusundan 5'i yalnız 1–2 genel ifade paylaşıyor ("upper limit to the mass of a
    star", "black hole at the center of our galaxy"), aynı soru yok. 333 kaynak dokümandan 3'ü ≥ 3 paylaşıyor;
    biri "True anomaly" maddesinin bir değerlendirme sorusunda geçen tanım cümlesi, diğerleri genel ifadeler.
  - Corpus: 75 doküman ≥ 3 adet 8-gram paylaşıyor (52'si İngilizce Wikipedia; değerlendirme soruları kısmen
    Wikipedia'dan üretilmiş). Corpus'tan çıkarılmadı (meşru alan bilgisi: "Hubble Space Telescope" maddesi gibi);
    bunun yerine ters yönde, corpus ile ≥ 3 adet 8-gram paylaşan **60 değerlendirme sorusu** (~%1)
    `reports/eval_contamination.csv`'ye yazılıyor (`validate_datasets.py`). Final dönemi karşılaştırmasında
    bu sorular ayrıca raporlanacak.

## 24.10.2026 — Baştan sona denetim (Rehber §5–§19'a göre)
Corpus, instruction, kod ve belgeler gereksinim listesiyle karşılaştırıldı. Bulunan ve düzeltilenler:
- **HTML kalıntısı (corpus):** 1 `<br>` (NASA Science), 2 `<sub id="...">⊕</sub>` ve 4 `&amp;` (Türkçe Wikipedia).
  `scripts/html_residue.py` (testli; `<sup>x</sup>` silinmez, `^x` olur, üs kaybolmasın; "1.338<p<1.746" gibi
  matematik etiket sayılmaz). Kök çözüm 03'e kural olarak eklendi (ham çıktıda 7 dokümanda 45 kalıntı; hiçbiri
  300 karakter eşiğini geçmiyor, filtre kararları ve kimlikler değişmez). Mevcut final veride 06b'nin idempotent
  düzeltmesi uygulandı: 5 train dokümanında 7 kalıntı; validation ve test birebir aynı kaldı.
- **Chunk'larda paragraf sınırı kayboluyordu:** satırlar tek `\n` ile birleştiriliyordu, chunk metni dokümanda
  aranınca bulunamıyordu (33.703 chunk'ın 19.613'ü). Chunk artık dokümanın birebir alt dizisi (`char_start`,
  `char_end`), token sayısı birleştirilmiş metin üzerinden kesin hesaplanıyor. Test: 420 dokümanda alt dizi
  hatası 0, metin kaybı 0, en uzun chunk 1.019 token (sınır 1.024). Yeni: 33.997 chunk.
- **Instruction kimlik kararlılığı:** `INS_` numaraları doğrulanmış örneklerin sırasından veriliyordu; yargıç
  veya kalite kontrol bir örneği elediğinde kayabilir ve 150 örneklik inceleme kararları yanlış örneklere
  uygulanabilirdi. İnceleme tablosuna `raw_example_id` eklendi, 14 kararları bu sütunla eşleştiriyor.
- **Stack Exchange / kapsam dışı grupların kümesi:** grup listesi karıştırılıp sıraya göre bölünüyordu; bir grubun
  tüm örnekleri elenirse diğer grupların kümesi değişirdi. Artık her grubun kümesi seed + grup kimliği hash'inden
  (sonuç: 494 / 33 / 27 grup ≈ %89 / %6 / %5).
- **İnceleme tablosunda kaynak metin:** yalnız ilk 3.000 karakter yazılıyordu, üretici 9.000 karakter görüyordu;
  inceleyen kişi doğru bir cevabı kaynakta bulamayabilirdi. Artık üreticinin gördüğü metnin tamamı.
- **run_pipeline.py:** ek paketleri (ek1–ek3) oluşturan `09 --part doc_supplement` adımı eksikti; eklendi. 08,
  kalite kontrolünden sonra yeniden çalışıyor: istatistik raporunun özet tablosuna Rehber §12'deki manuel kontrol
  ve instruction satırları eklendi.
- **requirements:** doğrudan import edilen `pyarrow` ve `pydantic` eklendi; birebir sürümler için
  `requirements-lock.txt` (pip freeze, Python 3.13).
- **Testler:** `mcq_check.py` ve `turkish_check.py` kendi testlerini çalıştırıyor (gerçek örneklerden 13 + 4 durum).
- **README:** "kişisel veri toplanmamıştır" ifadesi gerçeği yansıtmıyordu (NASA künyelerinde vardı, silindi);
  düzeltildi, yapay zekâ kullanımı belirtildi, eksik raporlar listeye eklendi.
- **Yeniden üretilebilirlik testi:** corpus adımları (03 → 04 → 05 → 06 → 06b → 07, ardından 06b bir kez daha)
  ayrı bir klasörde extraction çıktısından (`data/extracted/*.jsonl` + `openstax_pages_meta.json`, Wikipedia
  `page_categories.json`, `instruction_jobs.jsonl`) sıfırdan çalıştırıldı. Sonuç final dosyalarla **birebir aynı**
  (train/validation/test ve chunk dosyalarının md5'i eşit; 16.284 doküman, aynı eleme sayıları); ikinci 06b
  çalıştırması 0 değişiklik yaptı. (İlk denemede `openstax_pages_meta.json` kopyalanmamıştı ve 166 OpenStax
  dokümanında altbilgi kaldı; kurulum hatasıydı, pipeline değil.)
- **Corpus v1.0 son hâli** (24.10.2026 15:24): 16.284 doküman, 16.231.969 token, 33.997 chunk; md5 (ilk 12):
  train `b22ac7b4bc54`, validation `3f9a0eca2f20`, test `da9a92c050c8` (validation ve test 10:59'daki
  dondurulmuş hâlle aynı; train'de yalnız 5 dokümanın HTML kalıntısı düzeltildi).
- **SFT hazırlık testi ölçmüyordu:** `validate_datasets.py` chat template testinde her örnek "2 token" görünüyordu;
  transformers 5'te `apply_chat_template(tokenize=True)` sözlük döndürüyor ve kod sözlüğün uzunluğunu ölçüyordu.
  Şablon artık metin olarak üretilip token'lanıyor ve talimatın/cevabın şablonda birebir geçtiği, rol işaretlerinin
  bulunduğu kontrol ediliyor: hatalı 0; örnek başına medyan 231, p95 484, en fazla 971 token (Qwen2.5-7B-Instruct).
- **Kayıt mutabakatı:** corpus 16.284 final + 1.236 elenen = 17.520 ham (her elenen tek kez, final ile kesişim 0);
  instruction 3.831 ham = 3.340 doğrulanmış + 491 elenen (kesişim 0).
- **Ham veri bütünlüğü:** manifestlerdeki SHA-256 diskteki dosyalarla karşılaştırıldı: her dosyanın son kaydı
  eşleşiyor (APOD 2.720, NASA Science 3.109, Wikipedia EN 3.576, TR 1.737, OpenStax, arXiv; boş dosya 0). NASA Science manifestinde 862 `raw_id` iki kez yazılmış (22.10'da iki indirme süreci aynı
  URL'leri eşzamanlı indirdi); 265 satırda hash dosya yazılmadan alınmış (boş dosya hash'i). Her `raw_id`'nin son
  başarılı kaydı dosyayla eşleşiyor ve 02 bu kaydı kullanıyor; veri akışı etkilenmedi. Ham kayıtlar değiştirilmedi,
  durum `data/raw/README.md`'ye yazıldı.

## 24.10.2026 — Akşam denetimi: otomatik adımların takılma riskleri ve belge düzeltmeleri
- **Yargıç döngüsü bitmeyebilirdi:** 11, yargıç örneklemindeki bir iş için model eksik index'li veya bozuk JSON
  döndürürse o işi "bekliyor" sayıyor, döngü de 11'i her saat yeniden çalıştırıyordu; 12 ve 13'e hiç
  geçilemeyebilirdi. Artık her yargıç denemesi `data/interim/instruction_judge_attempts.jsonl`'e yazılıyor; kota dışı
  nedenle (bozuk JSON, eksik index) tamamlanamayan iş en fazla 2 kez deneniyor, değerlendirilemeyen örnekler
  `llm_judged=false` olarak sette kalıyor ve sayıları özete ve karta yazılıyor. Geçici yoğunluk (503) deneme
  sayılmıyor; üst üste 3 kez olursa kota yanmasın diye çalıştırma durup sonra devam ediyor. Gerçek veri kopyası ve
  sahte yargıçla (API çağrısız) test edildi: hatalı/eksik işler 2 denemede bırakıldı, döngü 0 koduyla bitti.
  Yargıç kararındaki `verdict` alanı küçük harfe çevriliyor ("Pass" yanlışlıkla başarısız sayılmasın).
- **Örneklem 150'nin altına düşebilirdi:** 13'te görev türü payları ayrı ayrı yuvarlanıyordu; toplam n'nin altında
  kalırsa tablo 149 örnekle çıkabilirdi (Rehber alt sınırı 150). Eksik kalırsa en büyük küsuratlı türlerden
  tamamlanıyor. Toplam zaten n olduğunda hiçbir şey değişmiyor: onaylanmış corpus örneklemi (100) birebir aynı.
- **Türkçe ekler:** otomatik belgelerde sayıya eklenen ekler sabit "'i" idi ("%16,9'ini", "%36,6'i", "%60'i",
  "100/100'i"). `common.tr_ek` sayının okunuşuna göre eki seçiyor ("%16,9'unu", "%36,6'sı", "%60'ı", "100/100'ü").
- **Kaynak envanteri:** sızıntı kontrolünde kullanılan 4 değerlendirme seti envantere eklendi (soru sayısı, erişim
  tarihi, lisans: Astro-mcqa ve astro-mcq CC BY 4.0, Astrobench MIT, HubbleSpaceTelescope-MCQ kartında lisans yok;
  hepsi "eğitime girmez, dağıtılmaz").
- **Çıktı kararlılığı:** `eval_contamination.csv`'de eşit puanlı satırların sırası Python'un küme sırasına bağlıydı
  (çalıştırmadan çalıştırmaya değişiyordu); sıralama sabitlendi, iki farklı `PYTHONHASHSEED` ile çıktı birebir aynı.
- **Küçük düzeltmeler:** kullanılmayan import/değişkenler temizlendi (pyflakes temiz); QC raporunda sayılar binlik
  ayraçla; kartta seviye adları Türkçe; alt konu etiketi hatası (100'de 7) kartın bilinen problemlerine eklendi;
  `run_pipeline.py` kota nedeniyle duran adımı "hata" değil "kota" olarak bildiriyor; README'de prompt sürümleri ve
  `check_gemini.py`. Sunum taslağındaki hata türü satırı kalite raporuyla birebir eşitlendi.
- Yeniden üretilen belgeler: kartlar, QC raporu, kaynak envanteri; `statistics.md` ve `data/samples/` değişmedi.
  `validate_datasets.py`: tüm kontroller geçti.

## 25.10.2026 — Cevapsız kalan Gemini isteği döngüyü durdurdu (zaman aşımı eklendi)
- Bilgisayar 24.10 akşamı kapandığı için döngü gece çalışmadı; 25.10 08:18'de oturum açılınca kendiliğinden başladı.
  08:24'te 2 iş (15 örnek) üretildi, Flash kotaları yine doldu. 24.10'daki Flash kullanımı 09:35–11:51 arasında
  olduğundan (kota kayan 24 saat penceresi), boşa 503 almamak için döngü durdurulup 11:24'te tek seferlik görevle
  yeniden başlatıldı. 11:24–11:37 arasında 11 işin 10'u tamamlandı (1'i üçüncü kez çoktan seçmeli sızıntısı
  verdiği için kural gereği atlandı), 102 örnek üretildi.
- **Sorun:** son iş gemini-3.8-flash'a gönderildikten sonra istek 80 dakika cevapsız kaldı; `google-genai`
  istemcisinin varsayılan zaman aşımı sınırsız olduğu için 10 sonsuza kadar bekledi.
- **Çözüm:** `llm.py` istemcisine zaman aşımı eklendi (`config.yaml` → `request_timeout_seconds: 600`; normal çağrı
  1–3 dk). Süresi dolan istek bağlantı hatası sayılır, sıradaki modele geçilir; iş kalıcı hata sayılmaz. Takılan
  süreç sonlandırıldı (henüz bir şey yazmamıştı, veri kaybı yok); döngü 10'u yeni kodla yeniden başlattı.
- 24.10'daki sahte yargıç testinin (API çağrısız) satırları gerçek `logs/11_verify_instructions.log` dosyasına
  yazılmıştı; karışıklık olmasın diye `logs/11_verify_instructions.TEST_sahte_yargic_24-10.log` dosyasına taşındı.
  Test yalnız geçici klasöre veri yazmıştı; proje verisi etkilenmedi.

## 25.10.2026 — LLM yargıç sonuçlarının denetimi ve üç kural açığının kapatılması
- **Yargıç (ilk tur):** 37 işlik örneklemin 15'i (150 örnek) değerlendirildi, Flash kotaları dolunca kalan 22 iş
  ertesi güne kaldı (aynı modellerle sürdürülecek; yöntem tutarlı kalsın diye lite yargıç kullanılmadı). Başarısız:
  22/150 (%14,7); 22'sinin hepsi gemini-3.5-flash-lite üretimi. Hiçbir örnek kendi üreticisiyle değerlendirilmedi.
- **Başarısız kararların elle kontrolü (22/22 doğru):** kaynakla çelişen bilgi (Adams 1843, Halley/Newton,
  meteor-asteroit karışıklığı, H2O4), çeviri/kelime hatası ("bulge" → "bulgur", "parlarını"), İngilizce kalan
  açıklama, yazım/dil bilgisi bozukluğu, istenen cümle sayısına uymama, problem içermeyen "adım adım" örnekleri,
  talimatta olmayan metne atıf. 2–3 karar katı (genel doğru bilgi ama kaynakta yok) ama güvenli yönde.
- **Geçen kararların elle kontrolü:** rastgele 12 örneğin 12'si kaynakla tutarlı; 1'inde küçük yazım eksiği
  ("13,8 milyar önce").
- **Yargıcın gösterdiği kural açıkları, bütün sette tarandı:**
  1. Çoktan seçmeli talimatta öğretim metni yok ("Kaynak metne dayanarak ... soru hazırla"): uzunluk ≥ 250 olduğu
     için geçiyordu. Yeni ölçüt: istek cümleleri ve JSON şablonu dışındaki metin < 100 karakter → `invalid_mcq_json`
     / `ogretim_metni_yok`. 4 örnek; metni olan en kısa talimatta değer 117 (yanlış alarm 0).
  2. Öğrenciye sorulacak soru talimatta hazır ("... Bu metne göre, ... kimdir?"): `mcq_check.py`'ye eklendi
     (`icerik_sorusu_talimatta`, istek cümleleri "soru hazırlar mısın?" sayılmaz). 7 örnek, 7'si gerçek kusur.
  3. Yalnız "ı" harfi düşmüş metin ("yakin kizilötesi", "kaynaklarinin"): kelime listesi ve harf oranı kaçırıyordu.
     Türkçe cümleler ≥ 200 harf içerip hiç "ı" yoksa `turkish_chars_missing`. Doğrulanmış 3.653 metinde 3 örnek,
     yanlış alarm 0 (doğal Türkçede "ı" oranı medyan %4,8).
- **Düzeltme (eleme değil):** öğeleri talimatta sayılmış 35 sınıflandırma talimatının başındaki "Metinde adı geçen",
  "Kaynak metinde bahsedilen" gibi atıf ifadesi silindi (35'i de okundu, hepsi doğal; öğesiz talimatlar
  düzeltilmez, eskisi gibi elenir). Görev türü alanına "karsilastirma, level=ileri" yazılmış 2 örnekte tür
  düzeltildi (yazım hatalı "sviyeli_anlatim" elenmeye devam eder). Düzeltilen örnekler `postprocess` alanında.
- **Yargıç örneklemi sabitlendi:** 2 işin bütün örnekleri yeni kurallarla elendiği için iş listesi kısalıyor ve
  rastgele seçim baştan değişiyordu (değerlendirilmiş 15 iş örneklemden çıkabilirdi). İlk turdaki 37 işlik örneklem
  birebir yeniden kuruldu (değerlendirilmiş 15 işin hepsi içinde; elenen 2 iş örneklemde değil) ve
  `data/interim/instruction_judge_sample.json`'a yazıldı; 11 artık bu dosyayı kullanıyor.
- Sonuç (yargıcın ilk turu dahil): 3.962 üretilen = **3.435 doğrulanan** + 527 elenen. Yeni kurallar 14 örnek eledi,
  2 örneği geri kazandırdı. Değişiklikler önce veri kopyasında (yargıçsız, loglar ayrı) denendi.

## 26.10.2026 — Yargıç örnekleminin tamamlanması, ek kurallar ve 150 örneklik inceleme (Instruction v1.0 kesinleşti)
- Bilgisayar 10:05'te kapalı olduğu için döngü 10:49'da oturum açılınca başladı; Flash kotaları açıktı (Google'ın
  belgelediği Pasifik gece yarısı = TR 10:00 sıfırlaması ile tutarlı). Yargıç kalan 22 işi 11:46'da bitirdi:
  örneklem 37 iş / 348 örnek, başarısız 40 (%11,5). Üreticiye göre: lite 40/318 (%12,6), Flash 0/30. Hiçbir örnek
  kendi üreticisiyle değerlendirilmedi; bugünkü 7 başarısız kararın 7'si elle kontrol edildi, yerinde (yazım
  hatası, mantık hatası, kaynakta olmayan ekleme, görev türüne uymama, bağlamsız talimat).
- Döngü 12 ve 13'ü çalıştırıp bitti (`instruction_loop.DONE`); Görev Zamanlayıcı görevleri kaldırıldı.
- **İnceleme sırasında bulunan iki kural açığı:** (1) 20 cevapta "Adım" yerine "Adim" (lite); Türkçe karakter
  kontrolünün kelime listesi yalnız küçük harfli yazımları yakalıyordu. "Adim" kesin ve tek kelimelik olduğu için
  düzeltildi (`postprocess: adim_yazimi_duzeltildi`), örnek elenmedi. (2) Büyük harfle başlayan ASCII'leşmiş
  kelimeler ("Asagidaki", "Gokadalar"): kontrol artık yalnız ASCII büyük harfleri küçültüp arıyor (`re.I`
  kullanılmadı: Python'da "i" ile "ı" eşdeğer sayılıyor, doğru "yıldız" da eşleşiyordu); 5 örnek elendi. Kurallar
  değişince 150'lik tablo henüz doldurulmamışken yeniden çekildi (ilk çekim `logs/` altında saklı).
- **150 örneklik inceleme** (görev türü oranında tabakalı, her örnek kaynak metniyle karşılaştırıldı; yapay zekâ
  destekli ön inceleme, nihai karar grup üyesinin onayıyla): uygun 126 (%84,0), sorunlu 24. Ölçütler: talimat
  anlaşılır 149, kaynakla tutarlı 141, talimatı karşılıyor 142, görev türü doğru 147, Türkçe akıcı 146. Hata
  türleri: dil 4, talimata uymama 4, kaynaktan gelen olgusal hata 4 (TR Wikipedia'da "1921'de Birleşmiş Milletler
  Radyum Kurumu", Büyük Patlama'nın "milimetrelik noktadan patlama" diye anlatılması, eksik Stack Exchange
  açıklamaları), kaynakta olmayan iddia 3, olgusal 3 (ör. karanlık uçuş hızı, varsayımsal krater çapının kesin
  bilgi gibi verilmesi), görev türü 3, alan dışı 2 (Sufi kozmolojisi, ekosistem standartları), diğer 3.
  En zayıf tür `adim_adim_problem_cozme` (11'in 5'i): bilgiler adım gibi sıralanmış, hesap/süreç yok.
  "Adım adım" kararları tutarlı olsun diye tanıma (hesap veya bir sürecin/gözlemin adımları) göre verildi.
- 24 sorunlu örnek çıkarıldı (14). **Instruction v1.0: 3.388 örnek** (train 3.078, validation 146, test 164);
  3.962 üretilen = 3.388 + 574 elenen (kesişim 0). `validate_datasets.py`: tüm kontroller geçti (chat template
  hatası 0, maks 971 token, değerlendirme setleriyle örtüşme 0).
- Ek yargıç modu (`--extended`, varsayılan kapalı) yazıldı ve sahte yargıçla test edildi: örneklem dışındaki 290
  lite işini değerlendirir, örneklem istatistiklerini değiştirmez, elenenleri `judge_ext_fail` ile ayrı kaydeder.
  Final dönemi öncesi v1.1 için çalıştırılacak.
- **Son denetim (26.10.2026 öğleden sonra), yalnız raporlama düzeltmeleri; veri dosyaları değişmedi (SHA-256 aynı):**
  (1) Kalite kontrol raporunun otomatik kontrol tablosu, 24 örnek çıkarılmadan önceki seti (3.412 örnek, 455 çoktan
  seçmeli) sayıyordu; artık final set üzerinde (3.388, 451/451) ve elenme tablosu `qc_fail(insan)` 24 satırı ve
  toplam 574 ile 3.962 = 3.388 + 574 mutabakatını gösteriyor. (2) Kart, "Adim" düzeltmesi yapılan 20 örnekten
  birinin sonradan incelemede elendiğini (final sette 19) belirtiyor. (3) Ortalama doküman uzunluğu 996,8 kırpılıp
  996 yazılıyordu, 997'ye yuvarlandı; istatistik raporundaki ondalıklar Türkçe biçimde ("996.8" → "996,8"; nokta
  binlik ayırıcı olduğu için yanlış okunabiliyordu), metindeki eşik ve parametreler de virgülle (0,85; 0,7).
  (4) Sunum 13. slayt: corpus incelemesindeki 12 sorunun 6'sı yalnız alt konu etiketi (önce yanlışlıkla 7 yazılmıştı;
  7, alt konu hatası geçen doküman sayısıydı, biri ayrıca formül kalıntısı taşıyor).

## 27.10.2026 — Vize Rehberi'ne göre son uygunluk denetimi
- Rehber §5–§19 madde madde kontrol edildi (klasör yapısı, kaynak envanteri, extraction başarısızlık oranı, temizlik
  kuralları ve 20+ öncesi/sonrası örnek, dil dağılımı, dedup eşiği ve gerekçesi, metadata alanları, token dağılımı,
  doküman düzeyinde ayrım, instruction taksonomisi ve dağılımı, kaynak izlenebilirliği, kaynak dokümana göre ayrım,
  100 + 150 elle inceleme, elenme nedenleri, sayısal özet tablosu, config/requirements/log/seed/sürüm, kartlar,
  sunum akışı, "neden?" soruları). Eksik madde bulunmadı; `validate_datasets.py` başarılı.
- Corpus'ta bilgi taşımayan 7 liste/galeri sayfası bulundu (~7.200 token, %0,04; ör. NASA "Archived Nuggets",
  tek `publication_year`'ı boş doküman). Etkisi ihmal edilebilir olduğu için v1.0 değiştirilmedi; DATASET_CARD
  "Bilinen problemler"e yazıldı, sonraki sürümde liste sayfası filtresiyle çıkarılacak. Kısa satırlı ölçütün
  yakaladığı diğer adaylar (formül ağırlıklı Wikipedia maddeleri, asteroit yörünge bilgileri, sözlük) bilgi taşıyor.
- Sunum taslağındaki "Bkz. slayt N" atıfları taslak bölüm numaralarıydı; PowerPoint slayt numaralarıyla düzeltildi.
  Ek yargıç süresi gerçek hızla güncellendi (503 yoğunluğu nedeniyle günde ~25 iş). Ek yargıç ara sonucu: 31/290 iş,
  164 örnekten 25 başarısız (%15,2), örneklemdeki lite oranına (%12,6) yakın.
- Kart değiştiği için veri zip'i yeniden paketlendi (veri dosyaları aynı); README'deki SHA-256 güncellendi.

## 28.10.2026 — Ek yargıçta ağ hataları deneme hakkı yakıyordu
- Wi-Fi değişince 15 işte DNS (`getaddrinfo failed`), SSL (`self-signed certificate`) ve erişilemeyen ağ hataları
  alındı. `ssl.SSLError` aynı zamanda `ValueError` olduğu için `llm.py` bunu "geçersiz JSON" sayıyor, 11 de işin
  deneme hakkını yakıyordu (2 hak bitince iş kalıcı olarak atlanır). Durduruldu; hiçbir işin hakkı bitmemişti.
  Ağ kontrolü JSON kontrolünden önceye alındı ve DNS/SSL/erişilemeyen ağ desenleri eklendi (testli); 15 hatalı
  deneme kaydı silindi (yedek `logs/extended_judge_attempts.yedek_28-10.jsonl`). SSL doğrulaması hiçbir zaman kapatılmaz.

## 30.10.2026 — Kalan 5 basın telefonu maskelendi (Corpus v1.0 düzeltmesi)
- Son kişisel veri taramasında NASA/SwRI basın bültenlerinde 5 kurumsal iletişim numarası bulundu ("(617) 555-0142."
  gibi). Neden: `press_boilerplate.PHONE` ondalık sayıları telefon sanmasın diye numaradan sonra nokta gelmesine izin
  vermiyordu; cümle sonundaki numaralar kaçmıştı. Kartta ve sunumda yazan "kalan: 0" bu yüzden doğru değildi.
- Düzeltme: sondan sonra cümle noktası serbest, ondalık devamı (".3142") değil; alan kodundan sonraki ayraç ile ikinci
  ayraç aynı olmalı ("6 356 752.3142" gibi sayısal veriler eşleşmez, "+01 303 555 0100" eşleşir). Testler eklendi.
  İlk denemede eklenen "önünde rakam olmasın" koşulu "+01 303 555 0100" satırının silinmesini engelledi; karşılaştırmada
  görüldü ve kaldırıldı.
- Corpus 06 → 06b → 06b (ikinci geçiş: HTML kalıntısı; v1.0 da böyle üretilmişti) → 07 ile yeniden üretildi ve eski
  hâliyle doküman doküman karşılaştırıldı: yalnız 5 dokümanda numara → `[telefon]`; doküman sayısı (16.284), kimlikler,
  kümeler ve chunk sayısı (33.997) aynı; toplam token 16.231.969 → 16.231.916 (−53). Instruction dosyaları değişmedi.
  Kalan telefon 0; e-posta biçiminde tek eşleşme bir Wikipedia biyografisindeki çalışmayan Usenet takma adı (kartta).
- Sunum 6. slayt "188 telefon → 0" (183 + 5); 15. slayt "ek yargıç başladı". Veri zip'i ve SHA256SUMS yeniden üretildi.

## 01.11.2026 — Rehber'e göre genel denetim: kart ifadeleri netleştirildi
- Rehber §3–§19 maddeleri dosyalara ve veriye karşı yeniden kontrol edildi: `validate_datasets` BAŞARILI; `data/final`
  dosyaları teslim zip'indeki SHA256SUMS ile birebir aynı; Drive'dan indirilen zip'in SHA-256'sı README'dekiyle aynı;
  kart, istatistik, kalite raporu ve sunum sayıları birbirini tutuyor (huni 16.572 − 46 − 90 − 140 − 12 = 16.284;
  instruction 3.962 − 574 = 3.388). Veri değişmedi.
- DATASET_CARD'da üç ifade netleştirildi (15_write_cards.py): 06b'nin 12 ek elemesi (iletişim sayfası 7, kurgu/eser
  maddesi 4, temizlik sonrası kısa 1) artık deduplication paragrafında da yazıyor (önceden yalnız istatistik
  raporundaydı); yeniden yayın kuralının NASA Science eşikleri (0,75 / 0,9) eklendi; "kalan e-posta/telefon: 0" ifadesi
  Lisans bölümündeki Usenet takma adı açıklamasıyla uyumlu hâle getirildi; 30.10 düzeltmesinde 06b'nin iki geçişi yazıldı.
- INSTRUCTION_CARD'daki yargıç modeli dağılımı (toplam 306) 348'lik örneklemin değil, yargıçtan geçip final sette kalan
  örneklerin dağılımıdır; metin buna göre düzeltildi.

## 01.11.2026 — Sunumda "yalnız train dokümanlarından" ifadesi düzeltildi
- Slayt 10, notu ve `reports/sunum_taslagi.md` instruction örneklerinin "yalnız corpus train dokümanlarından"
  üretildiğini söylüyordu. Veride 320 kaynak dokümanın 290'ı train (2.590 örnek), 16'sı validation (113), 14'ü test
  (137); her örnek kaynak dokümanın kümesini miras alıyor (uyumsuz 0, `validate_datasets`). Sızıntı önlemi doğruydu,
  yalnız ifade yanlıştı. Slayt, not ve taslak doğru ifadeyle düzeltildi; taslağın soru-cevap bölümüne "Test
  dokümanlarından da örnek ürettiniz mi?" cevabı eklendi. Kartlar zaten doğruydu. Veri ve zip değişmedi.

## 02.11.2026 — Sunuma "Kısaca" bantları ve Instruction v1.1 slaytı eklendi
- Her içerik slaytının başlığı altına slaytın ana mesajını sade dille veren bir "Kısaca" bandı eklendi (sunarken
  hızlı hatırlatma; jüri için de ana mesaj). İçerik ve sayılar değişmedi, yalnız yerleşim sıkıştırıldı.
- Yeni slayt 15 "Instruction v1.1: neden ve v1.0'dan farkı": yargıcın v1.0'da yalnız %10 örneklemi denetlemesi, lite
  %12,6 / Flash %0 hata oranı, v1.0–v1.1 karşılaştırma tablosu ve sıradaki dört adım; ek yargıç ilerlemesi 02.11
  itibarıyla 196/290 iş (1.641 örnekten 182'si başarısız, %11,1). Sunum 17 slayt oldu; plan slaytı (16) ve
  `reports/sunum_taslagi.md` buna göre güncellendi. Veri değişmedi.

## 04.11.2026 — Sunum adım adım anlaşılır hâle getirildi (24 slayt)
- Rehber §16 akışı korunarak yedi slayt eklendi: corpus kaynakları (ne, hangi dil, neden), instruction kaynakları
  (corpus 2.840 / Stack Exchange 401 / kapsam dışı 147; 320 kaynak dokümanın 280'i İngilizce, 40'ı Türkçe), neden
  Türkçe instruction (örneklerin %85'i İngilizce kaynaktan Türkçe üretildi), corpus ve instruction adımlarının sade
  açıklaması ve sonuç sayıları, görev türlerinin gerekçesi, Rehber'in altı "neden?" sorusunun kısa cevapları ve v1.0 /
  v1.1 karar zinciri. Pipeline şemasında her adımın altına o adımdan sonra kalan sayı yazıldı (05 sonrası 16.436 =
  16.572 − 46 − 90; 06b sonrası 16.284).
- Doğrulanan sayılar: 300–500 karakter arasındaki 283 dokümanın 110'u Türkçe Wikipedia; APOD instruction kaynağı
  değil (kaynak doküman için en az 3.000 karakter şartı); ek yargıç 04.11 itibarıyla 209/290 iş, 1.782 örnekten 198'i
  başarısız (%11,1). Veri değişmedi; `reports/sunum_taslagi.md` slayt haritasıyla güncellendi.

## 09.11.2026 — Yön değişikliği: AstroTutor AI İngilizce konuşacak; Domain Corpus v2.0
- **Karar (Eda):** Model İngilizce konuşan bir eğitim asistanı olacak. Instruction v1.1 yapılmayacak; instruction seti
  tamamen İngilizce olarak yeniden üretilecek (v2.0). Vize teslimi (Corpus v1.0 EN+TR 16.284 doküman, Türkçe
  Instruction v1.0 3.388 örnek) değiştirilmeden Git etiketi `v1.0` ve `data/archive_v1.0/` (hash doğrulamalı kopya)
  altında korunur.
- **Türkçe Wikipedia çıkarıldı** (`config.yaml → corpus.sources`, `filtering.allowed_languages: [en]`). DOC kimlikleri
  (05) ve kümeler (06) kaynak sırasıyla atandığı için ve wikipedia_tr en sonda olduğu için İngilizce dokümanların
  kimlikleri ve kümeleri değişmedi: düzeltmelerden önce v2.0 çıktısı v1.0'ın İngilizce alt kümesiyle birebir aynıydı.
- **06b koruma listesi dosyaya sabitlendi** (`reports/06b_protected_documents.txt`, v1.0 instruction kaynağı 333
  doküman): instruction yeniden üretilince corpus kendiliğinden değişmesin. 05'teki near-duplicate inceleme tablosu
  son karar doluyken artık yeniden yazılmıyor.
- **Dört düzeltme (Eda'nın seçimi):**
  1. OpenStax "Key Terms": PyMuPDF yazı tipi bilgisiyle (terim NotoSans-Bold, başlık Dosis-Bold) "terim: tanım"
     paragrafları; 03'te sözlük için sayfa birleştirme kapalı. Eski çıktıda sayfa başlığında kesilen terimler
     ("Wien's law", "X-rays") kayboluyordu. Final'de 26 bölüm; 300 sınırını geçen/düşen doküman yok.
  2-4. Basın bülteni sonu (`press_boilerplate.clean_tail`, testli): yalnız ad satırları 38, yönlendirme ("Learn
     more…") satırları 72, bağlantı cümleleri 106. Bağlantı satırında bilgi taşıyan cümle varsa yalnız bağlantı
     cümlesi silinir (DOC_009858 "Saturn is nearing opposition…" korunur). Metni değişen 210 doküman tam olarak
     hedeflenen kümedir; 2 doküman 300 karakterin altına düştü (DOC_009457, DOC_010263).
  3. Liste/haber sayfaları: NASA Science ve APOD'da cümle oranı < 0,25 olan 56 aday + elle eklenen 1 galeri sayfası
     (`scripts/list_page_candidates.py` → `reports/qc/list_page_review.csv`). Yapay zekâ destekli ön inceleme 40
     "çıkar", 17 "tut" dedi; Eda onayladı (09.11.2026). 06b 38 sayfayı çıkardı (`list_page_06b`); 2'si zaten kısa
     kaldığı için elenmişti. DOC_011112 koruma listesindeydi ama yalnız Türkçe v1.0 instruction'ın kaynağıydı; çıkarıldı.
     Çıkarma öncesi/sonrası karşılaştırma: tam olarak bu 38 doküman çıktı, kalan 14.683 dokümanın hiçbiri değişmedi.
- **Kalite kontrol örneklemi:** v1.0'ın 100 dokümanlık örnekleminin 90 İngilizce satırı ve kararları korundu; 10 Türkçe
  satır yerine aynı yöntemle (kaynak oranında, seed'li) 10 İngilizce doküman eklendi (`13 --corpus-topup`). Ön
  inceleme 9 uygun, 1 sorunlu (DOC_013712 "more than 1055 J" = 10^55 J, belirsiz kalıp olduğu için üs düzeltmesi
  dokunmuyor); Eda onayladı. Örneklem başarısı %89.
- **Sürüm farkındalığı:** `instruction_version: "2.0"`; 12/13/14/15/16 ve `validate_datasets` instruction dosyasını
  `common.instruction_file()` ile buluyor. v2.0 yokken 14 Türkçe v1.0 incelemesini İngilizce corpus raporuna
  karıştırmıyor, 15 INSTRUCTION_CARD'ı değiştirmiyor (v1.0 kartı kalır), 16 eski Türkçe instruction örneğini
  `data/samples/`'tan siliyor (Git geçmişinde duruyor), `validate_datasets.py --corpus-only` yalnız corpus doğruluyor.
- **Kart:** Türkçe gerekçeler kaldırıldı; 300 karakter sınırının v2.0 gerekçesi yazıldı (300–500 aralığında 168
  doküman, çoğu kısa ama bilgi taşıyan); v1.0'ın "Watch Online" ve "aşağıda listelenmektedir" örnekleri v2.0 verisinde
  olmadığı için gerçek İngilizce örneklerle değiştirildi; sürüm geçmişindeki v1.0 satırları artık sabit "v1.0".
- **Sonuç (Corpus v2.0):** 14.683 doküman, 13.438.685 token (Qwen2.5-7B), train 13.223 / validation 735 / test 725;
  dil %100 İngilizce; `validate_datasets.py --corpus-only` başarılı. Düzeltmelerden sonra 02 → 07 zinciri baştan iki kez
  çalıştırıldı, final ve cleaned dosyaları birebir aynı (tekrar üretilebilirlik).

## 10.11.2026 — Instruction v2.0 (İngilizce) için pipeline uyarlandı (Adım 2; Gemini'ye istek gönderilmedi)
- **Eda'nın kararları:** hedef 3.800 üretim (elemelerden sonra ≥ 3.000); Stack Exchange seviyesini LLM yargıç atar;
  yargıç **aşamalı**: önce işlerin rastgele %20'si (iş türü × üretici türü tabakalı), sonra aşama 1'de hata oranı
  ≥ %5 olan ya da 20'den az örneği olan grubun (üretici türü flash/lite × görev türü) tamamı; Stack Exchange'in tamamı.
  Gerekçe (v1.0 ölçümü): üretimin %86'sı lite modelle yapıldı, lite örneklerinin %12,6'sı yargıçtan kaldı; Flash'ta 30
  örnekte 0 hata (az örnek, kesin değil). Yargıç günde ~22–25 iş değerlendirebiliyor: hepsini kontrol ~2,5–3 hafta,
  aşamalı yöntemle ilk sonuç ~4 günde. Grup kararı aşama 1 bitince `instruction_judge_plan.json`'a sabitlenir.
- **Türkçe v1.0 dosyaları arşive:** çalışma dosyaları `data/interim/archive_instruction_v1.0/` (önce
  `data/archive_v1.0` ile hash karşılaştırması: hepsi aynı), raporlar ve kart `reports/archive_v1.0/` (git mv; kartın
  bağlantıları düzeltildi, v1.0'a ait olanlar GitHub `v1.0` etiketine gider), `logs/instruction_loop.DONE` →
  `instruction_loop.v1.0.DONE`. v1.0'a özgü `turkish_check.py`, `requeue_jobs.py`, `run_extended_judge.py` kaldırıldı.
- **İngilizce adlar:** görev türleri `definition_explanation, leveled_explanation, mcq_generation, question_answering,
  comparison, cause_effect, summarization, step_by_step_problem_solving, classification, out_of_scope_refusal` (oranlar
  v1.0 ile aynı); seviyeler `beginner / intermediate / advanced`; çoktan seçmeli JSON
  `{"questions": [{"question", "options": {A–D}, "answer", "explanation"}]}`.
- **prompts/v2.0:** v1.2'nin kuralları İngilizceye aktarıldı (görülmeyen metne atıf yok, çoktan seçmeli soruda cevap
  talimatta yok, sınıflandırmada öğeler açıkça sayılır, üsler 10^30, LaTeX yok, kelimesi kelimesine alıntı); Türkçeye
  özgü kurallar (Türkçe harfler, terim karşılıkları) çıkarıldı. Stack Exchange prompt'u yok.
- **Stack Exchange (Gemini yok, metin değiştirilmez):** v1.0 filtrelerine ek olarak LaTeX, e-posta/telefon,
  @kullanıcı, bağlantı, HTML/kod, dipnot, kaybolmuş üs ve boşta kalan atıf ("this answer", "see below", "EDIT",
  "comments") içeren kayıtlar elenir (`not_usable_verbatim`). Ölçüm: 10.568 adaydan ~5.700 temiz; gereken ~500.
  v1.0'daki üs düzeltmesi yerine üs kaybı olan kayıt elenir (metin değiştirilmesin diye).
- **Kaynak payları:** NASA Science %30, Wikipedia %30, OpenStax %25, arXiv %15 (config `source_share`; APOD'da
  3.000 karakteri geçen doküman yok). Config'teki Gemini model adları API listesinden doğrulandı (üretim kotası harcanmadı).
- **Doğrulama (11):** İngilizce dil kontrolü; kısa talimatlarda dil tespiti güvenilmediği için ("What is a pulsar?" →
  İspanyolca, "Compare Mars and Venus." → Fransızca) cevap her zaman, talimat yalnız ≥ 8 kelimeyse kontrol edilir.
  "according to the text" türü atıf kalıpları, sınıflandırmada atıf silme ve çoktan seçmeli sızıntı kontrolü
  (`mcq_check.py`) İngilizceye uyarlandı; Türkçe karakter ve "Adım" düzeltmeleri kaldırıldı. Yargıç ölçütü
  `fluent_english`; Stack Exchange'de kanıt kontrolü yok (cevap kaynağın kendisi), seviyesi atanamayan SE örneği
  sete girmez (`level_unassigned`).
- **Bulunan ve düzeltilen hatalar:** `check_gemini.py` argümansız çalışınca config'te olmayan `generator_model`
  anahtarını okuyordu (v1.0'dan); 14 yeniden çalışınca `verified_by` ekini ikinci kez yazacaktı; 09'da düzenli ifade
  bayrağı (`(?m)`) kalıbın ortasındaydı (Python 3.13'te yükleme hatası); SE filtresi e-posta adresini kaçırıyordu.
  Commit 6649780'deki kartta PyMuPDF hız oranı "74 kat" yazıyordu, karşılaştırma raporu "64 kat" (son yeniden
  çalıştırmada rapor güncellenmiş, kart yeniden üretilmemişti); kart yeniden üretildi. Envanterdeki Stack Exchange
  kayıt sayısı (33.519) özet dosyası yokken ham dosyadan okunuyor.
- **Testler (Gemini'siz, geçici klasörde):** `scripts/tests/test_verify_rules.py` (İngilizce kurallar; 0 hata),
  `mcq_check.py` (21 vaka; 0 hata), SE filtresi (15 vaka; 0 hata) ve `scripts/tests/test_instruction_pipeline.py`:
  gerçek corpus alt kümesi ve sahte modelle 09 → 10 → 11 → 12 → 13 → 14 → validate; 44 kontrolün hepsi geçti (SE metni
  orijinalle birebir; bilerek eklenen kusurlar yakalandı; lite grupları tam kontrole alındı, hatasız ve yeterli
  örnekli Flash gruplarında durdu; 11 tekrar çalışınca çıktı birebir aynı; küme sızıntısı yok). Gerçek veride corpus
  raporları yeniden üretildi; yalnız beklenen farklar (kart bağlantısı, hız oranı) var.

## 10.11.2026 — Instruction v2.0 pilotu (Adım 3) ve tam üretim hazırlığı
- **Pilot:** 2 doküman işi (Wikipedia "Marsquake", "Rotating reference frame"), 1 Stack Exchange işi, 1 kapsam dışı işi
  = 53 örnek (3 başarılı üretim çağrısı; Gemini 3.6/3.5 Flash). Kural ve kanıt kontrolü 53/53; LLM yargıç 39/39 geçti
  (birçok 503 yoğunluk hatası, otomatik model değişimiyle aşıldı). Üretim bitmediği için örneklem ve grup kararı
  sabitlenmedi (beklendiği gibi). Yapay zekâ destekli ön inceleme: kontrol edilen bütün sayı ve olgular kaynakta var;
  bir örnek kaynaktan biraz fazlasını söylüyor ("Mars'ta aktif levha yayılması yok"; kaynak: "bu bölgede belirgin
  sırt bulunamadı") ve yargıç bunu geçirdi (yargıç hoşgörülü; 150 örneklik elle inceleme bu yüzden önemli).
- **Bulunan hata:** Stack Exchange'de boşta kalan atıf kontrolü yalnız cevaba uygulanıyordu; seçilen 502 sorunun 50'si
  silinmiş görsel/video/bağlantıya veya başka cevaba atıf içeriyordu ("such as this:", "In the video ...", "This
  answer notes ..."). Kontrol sorulara da uygulandı (`dangling_reference_in_question`; tek başına "image"/"video"
  kelimesi aranmaz); temiz aday 5.557 → 5.007 (testler: `scripts/tests/test_se_filter.py`).
- **Eda'nın kararları:** pilot onaylandı; üretim prompt'una (v2.0 kural 11) "örnekleri astronomi/uzay bağlamında tut,
  Dünya'nın hava durumu, rüzgârları, okyanusları, iklimi ve jeolojisi üzerine örnek yazma" kuralı eklendi (pilotta
  "Rotating reference frame" dokümanından rüzgâr/okyanus akıntısı örnekleri çıktı; Tasarım'da Dünya bilimleri kapsam
  dışı); tam üretim Windows Görev Zamanlayıcı ile çalışacak.
- **Tam üretime temiz başlangıç:** pilot dosyaları `data/interim/pilot_v2.0/` altına taşındı (pilot örnekleri sete
  girmez; bütün örnekler aynı prompt ve yöntemle üretilsin). İş listesi yeniden kuruldu: 287 doküman işi (3.192
  örnek), 51 Stack Exchange işi (502 soru, kurala takılan 0), 12 kapsam dışı işi (180 örnek); doküman ve kapsam dışı
  işleri pilottakiyle birebir aynı (seçim tekrar üretilebilir).

## 10.11.2026 — Denetim: tekrar üretilebilirlik, yargıç eşiği, Stack Exchange lisansı ve insan sesi
Tam üretim başladıktan sonra yapılan denetimde üç sorun bulundu; döngü durduruldu (o ana kadar doküman işi
üretilmemişti: 51 SE + 9 kapsam dışı işi; yarım çalışma `data/interim/run_v2.0_aborted_20261110/`).
- **Tekrar üretilebilirlik (hata):** 09, config'teki satır SIRASINA bağlıydı: görev kotaları ve kaynak payları
  sözlük sırasıyla rastgele sayı tüketiyordu; içerik aynıyken anahtarlar alfabetik sıralanınca 283, config sırasıyla
  287 doküman işi çıkıyordu (aynı config dosyasıyla sonuç sabitti, ama satır sırasına duyarlıydı). 09 sözlükleri artık
  ada göre sıralı okur. `scripts/tests/test_reproducibility.py`: 09 üç farklı config sırası ve üç farklı
  PYTHONHASHSEED ile bit bit aynı iş listesini veriyor. Corpus tarafında veriyi etkileyen benzer bağımlılık yok
  (06 sıralı; 03'teki yalnız temizleme örnekleri raporunu etkiler).
- **Yargıç eşiği (yanıltıcıydı):** "gözlenen hata < %5 ve ≥ 20 örnek ise dur" kuralı, gerçek hatası %8 olan 30
  örnekli grubu %30, 60 örnekli grubu %13 olasılıkla yanlışlıkla durduruyordu (aşama 1'de gruplar ~15–120 örnek;
  ayrıca pilotta yargıcın hoşgörülü olduğu görüldü ve aynı işin örnekleri bağımsız değil). **Eda'nın kararı:** grup
  YALNIZ hata oranının tek yönlü %95 üst güven sınırı (Clopper–Pearson, kesin binom) %5'in altındaysa durdurulur
  (0 hatada ≥ 59, 1 hatada ≥ 93, 2 hatada ≥ 124 örnek); aksi hâlde tamamı. Sınır standart kütüphaneyle hesaplanıyor
  (scipy ile fark < 1e-15). Raporda kalan hata hem nokta tahmini hem üst sınırla verilir.
- **Stack Exchange lisansı (yanlıştı):** hepsine "CC BY-SA 4.0" yazılıyordu; Stack Exchange içeriğinin lisansı gönderi
  tarihine bağlı (2011-04-08 öncesi 2.5, 2018-05-02 öncesi 3.0, sonrası 4.0). Seçilen 502 cevabın ~270'i 3.0.
  Lisans artık cevabın tarihinden her örneğe yazılıyor. **Eda'nın kararı:** yazar adı API'den alınmaz; kaynak veri
  setinde (juliensimon/stackexchange-space-qa) yazar adı yok, atıf soru bağlantısı + lisansla yapılır, kartta yazılır.
- **İnsan sesi (Eda'nın kararı: dışla):** seçilen cevapların 107/502'sinde kişisel deneyim ("I remember", "my
  daughter"), kişisel görüş ("I think"), forum dili ("the OP", "TL;DR", "thanks") ve 41'inde zamana bağlı ifade
  ("currently", "recently") vardı; model kişisel anısı olan bir forum kullanıcısı gibi konuşmayı veya eskimiş bilgiyi
  öğrenebilirdi. Bu cevaplar artık alınmıyor (`human_voice`; yalnız cevapta aranır, metin düzeltilmez; "thanks to",
  "OPERA" gibi zararsız kullanımlar serbest). Temiz aday 5.007 → 3.777.
- **Yeniden kurulan iş listesi:** 283 doküman işi (3.192 örnek; NASA 92, Wikipedia 82, OpenStax 69, arXiv 40),
  51 SE işi (502 soru; 270 CC BY-SA 3.0, 232 CC BY-SA 4.0), 12 kapsam dışı işi; canlı liste testteki listeyle bit bit
  aynı. Testler: SE filtresi/ses/lisans 41 vaka, doğrulama kuralları, çoktan seçmeli 21 vaka, uçtan uca 47/47,
  tekrar üretilebilirlik; hepsi geçti.

## 10.11.2026 — Final Rehberi uyum denetimi: yanlış öncüllü sorular ve 1.024 token sınırı
- **Final Rehberi okundu.** Veri biçimi uyumlu: CPT train 12,2M token (< 20M, tamamı kullanılır), instruction
  train/val/test kaynak dokümana göre ayrılmış, `messages` + `task_type` var (sistem mesajı Final Adım 6'da eklenir).
- **Dil:** Rehber genel yetenek kaybını Türkçe ölçüyor (TurkishMMLU, Türkçe Vikipedi perplexity, %10 Türkçe replay,
  Türkçe sistem mesajı). Danışmanın İngilizceye geçişi onayladığı Eda tarafından bildirildi (10.11.2026). Final'de
  karşılıkları: İngilizce MMLU (lm-eval `mmlu`), İngilizce Vikipedi (wikimedia/wikipedia 20231101.en) ile genel
  perplexity ve replay, İngilizce sistem mesajı; Final deney günlüğünde sapma olarak yazılacak.
- **Model:** Rehber Qwen3-1.7B-Base / Qwen3-1.7B kullanıyor (kartlarda Qwen2.5-7B yazıyor; Adım 6'da güncellenecek).
  Qwen3 ve Qwen2.5 tokenizer'ları aynı token dizisini veriyor; corpus token sayıları geçerli.
- **Yanlış öncüllü sorular (Eda kararı):** Rehber değerlendirmede yanlış bilgi içeren soruları ve modelin bunu
  düzeltmesini ("doğru ret") ölçüyor; eğitim verisinde yoktu. Kapsam dışı prompt'una (v2.0) kural eklendi: her işin
  15 mesajından 5'i yanlış öncüllü astronomi sorusu, cevap öncülü nazikçe düzeltir (yalnız yerleşik temel bilgiyle).
  Yargıç prompt'u: öncülü düzeltmeyen cevap başarısız. Döngü durdurulmadan hemen önce eski prompt'la tamamlanan 1
  kapsam dışı işi (JOB_REF_000, 15 örnek) canlı dosyalardan çıkarıldı (yedek ve kayıtlar
  `data/interim/run_v2.0_aborted_20261110/ref_old_prompt/`); yeniden üretilecek.
- **1.024 token (Eda kararı):** Rehber SFT'de sequence length 1024; aşan örnek kesilir ve `<|im_end|>` kaybolur.
  11'e `too_long_for_training` kuralı: örnek Qwen3-1.7B chat template'iyle (düşünme kapalı, sistem mesajı dahil)
  ölçülür, 1024 − 48 (Final sistem mesajı payı) = 976 token'ı aşan elenir. Mevcut 502 SE örneğinden 1'i aşıyor
  (medyan 389, en uzun 1.007).
- **Final Adım 1 notu:** test kümesinde planlanan örnek görev başına 6–25 (adım adım ~6, sınıflandırma ~10, özetleme
  ~11); her türün 15'e tamamlanması Rehber'in istediği ≥ 50 elle yazılmış soruyla yapılacak.
- Testler: kurallar (uzunluk dahil), SE filtresi, çoktan seçmeli, uçtan uca 49/49, tekrar üretilebilirlik; hepsi geçti.
- **Düzeltme (aynı gün):** yeni prompt'la üretilen ilk 4 kapsam dışı işinde (lite) yanlış öncüllü 5 sorunun 3'ü
  prompt'taki örnek cümlelerin neredeyse aynısıydı (her işte tekrar → tekrar kontrolü eler, çeşitlilik kaybolur).
  Örnek cümleler kaldırıldı; yerine `prompts/v2.0/misconceptions.json` (iyi bilinen, düzeltmesi tartışmasız 60
  astronomi yanlış kanısı) eklendi: JOB_REF_k işine k*5..k*5+4 sıradakiler atanır (12 iş × 5 = 60, tekrar yok),
  model soruyu kendi cümleleriyle yazar; atanan kanılar her örneğe `misconceptions` alanıyla kaydedilir. Prompt'taki
  diğer örnek soru da genel tarife çevrildi. Bu 4 iş canlı dosyalardan çıkarıldı (yedek:
  `data/interim/run_v2.0_aborted_20261110/ref_copied_examples/`), yeniden üretilecek. Uçtan uca test 49/49.
- **Ara denetim (10.11.2026 14:40; 189 iş / 2.078 örnek):** dosya tutarlılığı temiz (iş listesi birebir, tekrar/yetim
  kayıt yok). Canlı üretimin kopyasında kural + kanıt kontrolü (yargıçsız): doküman/kapsam dışı örneklerinin %6,7'si
  elendi (Flash %0, 3.1-lite %5, 3.5-lite %14); elemeler tek tek okundu, yanlış eleme görülmedi. **Bulunan açık:**
  sınıflandırma talimatında "based on their descriptions in the provided text" ifadesi atıf silme kalıplarına uymadı
  ("provided" sıfatı) ve sınıflandırmada talimat kontrolü yalnız öğe sayısı < 3 iken yapılıyordu → 1 talimat görülmeyen
  metne atıfla geçiyordu. Kalıplar "provided/given/above/source/original" sıfatlarını kapsayacak şekilde genişletildi
  ve güvenlik ağı eklendi (silme sonrası atıf kalırsa `references_unseen_text`). Yeniden denetimde kalan atıf 0.

## 11.11.2026 — Tam üretim bitti; kaynak kapsam denetimi (22 kaynak dışarıda)
- **Üretim:** 346 işin tamamı bitti (doküman 283, Stack Exchange 51, kapsam dışı 12); 3.856 benzersiz örnek. Üreticiler:
  lite 3.315 (%86; gemini-3.1-flash-lite 2.807, gemini-3.5-flash-lite 508), Flash 39, Stack Exchange 502 (Gemini'siz).
  Kural kontrolünden 3.694, kanıt kontrolünden 3.629 örnek geçti. Kural elemeleri (162): görülmeyen metne atıf 52 +
  cevapta 17, değerlendirme setiyle 8-gram örtüşmesi 46, çoktan seçmeli JSON 27, tekrar 13, uzunluk 3, eğitim uzunluğu
  1, kişisel veri 1, URL 1, dil 1. Kural kontrolü ayrı bir süreçte yeniden çalıştırıldığında aynı sonuç (3.694).
- **Değerlendirme seti örtüşmesi (46, v1.0'da 4):** örtüşen 8 kelimelik diziler genel İngilizce ifadeler ("the average
  distance between the earth and the", "the discovery of the cosmic microwave background radiation"); v1.0'da örnekler
  Türkçe olduğu için neredeyse hiç çıkmıyordu. Kural temkinli bırakıldı (maliyet %1,2; Final karşılaştırması temiz kalsın).
- **Kapsam denetimi:** yargıcın ölçütleri "alan içi mi?" sorusunu içermiyor. Kural elemelerinde Wikipedia "Chuseok"
  (Kore hasat bayramı; corpus'ta planets_moons etiketli) kaynaklı bir örnek görüldü; bunun üzerine 283 kaynak dokümanın
  hepsi örnek talimatlarıyla incelendi (`scripts/instruction_source_review.py` → `reports/qc/instruction_source_review.csv`).
  Yapay zekâ destekli ön inceleme 22 kaynağı kapsam dışı buldu (265 ham örnek): bayram, ödül haberi, tutuklanma konulu ve
  teoloji ağırlıklı biyografiler, uzay şirketleri, mikrobiyoloji/biyokimya haberleri, astronomiye bağlanmayan genel mekanik,
  ileri matematiksel/spekülatif fizik, etkinlik ve öğretmen rehberleri, OpenStax 8.3 Dünya atmosferi ve 8.4 yaşam/iklim
  (Eda'nın 10.11 "Dünya bilimleri yok" kuralı). Eda onayladı (11.11.2026); 11 bu kaynakların örneklerini
  `out_of_scope_source` nedeniyle eler. Kalan 261 kaynak (OpenStax 67, arXiv 40, NASA Science 86, Wikipedia 68) tutuldu.
  Yargıç bu karardan önce yeni kodu bilmeden başlamıştı (aşama 1 örnekleminin 60 işinden 5'i bu kaynaklardan); grup kararı
  kapsam dışı örneklerle hesaplanmasın diye yalnız 11 süreci durduruldu, döngü yeni kodla yeniden başlattı.
- **Etki ve risk:** kural sonrası 3.445 örnek kalır. Yargıç v1.0'daki lite oranı kadar (%13) elerse final ~3.000 olur;
  yargıç sonuçlarından sonra gerekirse ek paket (09 `--part doc_supplement`) değerlendirilecek.
- **Düzeltme:** `instruction_source_review.py` tablo klasörü yoksa yazamıyordu (temiz kurulumda hata); klasör oluşturuluyor.
- **Testler:** `test_instruction_pipeline.py` kapsam incelemesini de deniyor (tablo geçici klasörde; "çıkar" denen
  kaynağın bütün örnekleri eleniyor, finalde yok): 53/53. Diğerleri: kural 50/50, SE filtresi 41/41, çoktan seçmeli
  21/21, tekrar üretilebilirlik 1/1.

## 11.11.2026 — Kalite ölçümü: lite cevapları kısa → üretim tamamen Flash ile yenileniyor (Eda kararı)
- **Ölçüm (kapsam içi Gemini örnekleri, kelime ortancası, lite / Flash):** seviyeli ders anlatımı 91 / 218, neden-sonuç
  59 / 144, karşılaştırma 69 / 132, adım adım 66 / 133, çoktan seçmeli 89 / 140, tanım 56 / 85 (Flash örneği az: 39;
  v1.0'da da aynı yön: ortalama cevap ~380'e karşı ~745 karakter). Lite cevapları doğru ama yüzeysel; yargıç kısa-doğru
  cevabı geçirir. SFT modele en çok cevap biçimini/uzunluğunu/derinliğini öğrettiği için model sığ ders anlatımı
  öğrenebilirdi. Talimat çeşitliliği sorun değil (3.089 talimatta 1.627 farklı ilk-4-kelime başlangıcı).
- **Karar (Eda):** bütün doküman ve kapsam dışı işleri yalnız Flash ile yeniden üret. Lite çıktısı ve 29 yargıç kararı
  `data/interim/run_v2.0_lite_20261111/` altına taşındı (SHA256SUMS.txt ile doğrulandı); iş listesi aynen (aynı
  dokümanlar, görev türleri, seviyeler). `generator_models` yalnız 4 Flash modeli (kota dolunca lite'a geçilmez).
- **10:** kapsam incelemesinde "cikar" kararlı 22 kaynağın işleri üretilmez, "atlandı" diye kaydedilir (kota harcanmaz;
  11'in "üretim bitti mi" kontrolü doğru çalışır). Flash ile üretilecek: 261 doküman işi (2.927 örnek) + 12 kapsam dışı
  işi (180); Stack Exchange 51 işi Gemini'siz, metin aynen. Beklenen final ~3.300–3.450.
- **Süre (düzeltilmiş tahmin):** yargıç iş bazında çalışır ve her işte görev türleri karışıktır; küçük bir grup (ör.
  sınıflandırma %4) aşama 1'de sıkı kuralı geçemezse o türü içeren hemen her iş yargıca gider. Bu yüzden aşamalı yargıç
  pratikte örneklerin neredeyse tamamını kontrol edecek (~325 istek). Üretim ~273 + yargıç ~325 ≈ 600 Flash isteği;
  gerçekleşen hız günde ~25–40 istek → toplam ~3–4 hafta.
- **Görev Zamanlayıcı:** Eda'nın kararıyla devre dışı (Disable-ScheduledTask); üretim onun onayıyla başlatılacak.
- **Testler:** `test_instruction_pipeline.py` üretimden önce kapsam dışı işaretlenen kaynağın atlandığını ve hiç örnek
  üretilmediğini de deniyor; rastlantıya bağlı "durdurulan grupta değerlendirilmemiş örnek var" kontrolü, kesin bir
  kontrolle değiştirildi (örneklemde olmayan ve tam kontrol grubundan örnek içermeyen işler değerlendirilmez, diğerleri
  değerlendirilir; pilot kararları hariç). 58/58 (iki çalıştırmada aynı); kural 50/50, SE 41/41, çoktan seçmeli 21/21,
  tekrar üretilebilirlik 1/1.

## 11.11.2026 — Toplu yargıç (bir çağrıda 3 iş) ve kalibrasyon testi

- **Soru (Eda):** Süre kısalabilir mi? ChatGPT arayüzüyle üretim/kontrol değerlendirildi ve **önerilmedi**: elle
  kopyala-yapıştır tekrar üretilemez (model sürümü, prompt, parametre kaydı yok), ~255 doküman için 15–20+ saat elle
  iş ve kopyalama hatası riski taşır, ikinci bir model ailesi cevap üslubunu karıştırır (lite'ın reddedilme nedeni).
- **Karar (Eda):** Final'e instruction TAM ve hatasız bitmeden geçilmez. Yargıç süresi için "toplu yargıç" seçildi:
  ücretsiz katmanda darboğaz günlük istek sayısı (model başına 20), token değil. Bir çağrıda 3 iş → yargıç isteği
  ~324'ten ~110'a (doküman 261 → ~89, kapsam dışı 12 → 4, SE 51 → 17); tahmini yargıç süresi ~8–13 günden ~3–4 güne.
- **Kod (varsayılan davranış değişmez):** `config judge.jobs_per_call` (1). >1 iken 11 işleri `make_batches` ile
  gruplar: bir çağrıda yalnız aynı iş türü (doc/refusal/se) ve aynı üretici model (yargıç üreticiyi kullanmaz kuralı
  korunur). `prompts/v2.0/judge_batch.txt`: ölçüt metni `judge.txt` ile birebir aynı (testli); her işin kaynağı ayrı
  GROUP bloğunda, örnek numaraları çağrı boyunca benzersiz; "yalnız kendi GROUP'unun kaynağına göre değerlendir".
  Tek iş istemi önceki kodun ürettiği metnin birebir aynısı (testli).
- **Kalibrasyon (önceden belirlenen ölçüt, sonuçlardan önce; Eda onayı):** `scripts/judge_calibration.py`: 6 üçlü
  (12 doküman, 3 kapsam dışı, 3 SE işi), her iş hem tek başına hem üçlüsüyle, **aynı yargıç modeliyle** (~24 istek);
  sonuçlar `data/interim/judge_calibration/` (resmî dosyalara karışmaz). Kabul: (1) karar uyumu ≥ %90; (2) tekli
  yargıcın elediği örneklerin ≥ %90'ı toplu yargıçta da elenir (tekli < 5 eleme → değerlendirilemez = sağlanmadı);
  (3) uyuşmayan örneklerde kaynak karıştırma yok (elle inceleme). Rapor `reports/judge_calibration.md`;
  `jobs_per_call` yalnız Eda onaylarsa 3 yapılır. Kalibrasyon 12 Flash doküman işi tamamlanınca çalıştırılır.
- **Testler:** `test_judge_batch.py` (gruplama, istem yapısı, cevap eşleme, ölçüt metni) hata 0;
  `test_judge_calibration.py` (sahte Gemini: kota/devam, aynı yargıç modeli, gevşek toplu yargıcın reddi) 18/18;
  uçtan uca `test_instruction_pipeline.py` tekli 59/59 (37 yargıç çağrısı) ve `ASTROTUTOR_TEST_JOBS_PER_CALL=3` ile
  61/61 (17 çağrı); kural, SE ve çoktan seçmeli testleri hata 0.

## 12.11.2026 — Üretim döngüsünün sürekliliği

- Döngü 11.11 12:52'den sonra sessizce durdu (Windows'ta çökme kaydı yok; neden belirlenemedi), ~1 günlük üretim
  kaybı. 12.11 10:47'de yeniden başlatıldı; kaldığı yerden devam etti (346 işin 90'ı bitmişti).
- **Karar (Eda):** bilgisayar her açıldığında üretim kendiliğinden sürsün. `AstroTutorInstructionLoop` görevi
  etkinleştirildi: oturum açılışı + saatte bir tetikleyici. Döngü çalışıyorsa yeni kopya kilit nedeniyle hemen çıkar
  (elle tetiklenerek test edildi: süreç sayısı değişmedi), `logs/instruction_loop.DONE` varsa hiç çalışmaz. Saatlik
  tetikleyici, döngü bilgisayar açıkken durursa en geç 1 saatte yeniden başlatır.

## 14–15.11.2026 — Kalibrasyonun ilerleyişi ve toplu yargıç kararı

- Kota gözlemi: günlük kota kayan 24 saat değil, Pasifik gece yarısı (11:00 TR) yenileniyor; 503 ve zaman aşımı
  alan istekler de kotadan düşüyor. Döngü zaten bu saate göre bekliyordu.
- Kalibrasyon yargıç modelleri (gemini-3.7 / 3.8) çok yoğun olduğundan yavaş ilerliyor (15.11: 24 çağrının 7'si).
  Değişiklik (b2cea8c): bir yargıç modeli yoğunken yalnız onun görevleri bekliyor, diğer modelinkiler sürüyor;
  üçlülerin yargıç modeli ve tekli/toplu sırası değişmedi (ölçüm aynı).
- **Karar (Eda, 15.11):** süre önemli; kalitede belirgin fark yoksa toplu yargıçla ilerlenecek. Kalibrasyon raporu
  önceden belirlenen üç ölçütün hepsini sağlarsa (uyum ≥ %90, tekli yargıcın elediklerinin ≥ %90'ı toplu yargıçta
  da elenmiş, uyuşmayan örneklerin incelemesinde kaynak karışması yok) `jobs_per_call: 3` yapılır. Bir ölçüt bile
  sağlanmazsa tekli yargıçla devam edilir ve karar yeniden Eda'ya sorulur. Üretim kalibrasyondan önce biterse yargıç
  tekli başlar; geçiş onaylanınca kalan işler toplu yargılanır (her kaydın `judge_jobs_in_call` alanı yöntemi gösterir).

## 17.11.2026 — Yoğunluk (503) beklemesi

- Gözlem: yoğun günlerde kotanın çoğu 503 / zaman aşımı alan isteklere gidiyor (17.11 üretim: ~28 istek 503, 8 başarılı;
  günün sonunda dört modelin de kotası doldu, 7 iş tamamlandı). Önceki davranış: 503 veren model bir sonraki işte
  hemen yeniden deneniyordu.
- **Değişiklik (Eda onayı):** `llm.Gemini` 503 veya zaman aşımı veren modeli `busy_cooldown_minutes` (15) boyunca
  denemiyor; süre dolunca model yeniden deneniyor (unutulmuyor), her yeni tur bütün modellerle başlıyor. DNS / SSL
  gibi Google'a ulaşmayan ağ hataları beklemeye sokmuyor. Bütün modeller beklemedeyse istek gönderilmiyor ve hata
  "geçici" sayılıyor (iş atlanmıyor, "kota bitti" denmiyor); QuotaExhausted yalnız bütün modellerin kotası dolunca.
  Üretilen örneklerin içeriği değişmez; yalnız modelin ne zaman denendiği değişir.
- Test: `scripts/tests/test_llm_cooldown.py` (sahte istemci) 21/21; toplu yargıç, kalibrasyon, uçtan uca hat, kural
  ve SE testleri hata 0.

## 18.11.2026 — Kalibrasyon ara sonucu ve yargıç yöntemi kararı

- Ara sonuç (6 üçlünün 5'i, 154 örnek, iki modda aynı yargıç modeli): karar uyumu %98,1 (151/154); tekli yargıcın
  elediği 5 örneğin yalnız 2'si toplu yargıçta elendi (yakalama %40, ölçüt ≥ %90) → **ölçüt 2 sağlanmadı**;
  kaynak karışması görülmedi. Kalan SE üçlüsü (29 örnek) sonucu değiştiremez (ölçütün geçmesi için ≥ 25 yeni
  eleme ve hepsinin toplu yargıçta yakalanması gerekir).
- Toplu yargıcın kaçırdığı 3 örnek elle incelendi; üçünde de tekli yargıç haklı: JOB_DOC_DOC_010762_05 (eucrite
  oksijen izotopu ile Vesta tayf gözlemi karıştırılmış), JOB_DOC_DOC_010762_06 (Dawn "evrenin erken tarihi" —
  doğrusu Güneş Sistemi'nin), JOB_DOC_DOC_013345_09 (talimat "metne göre" diyor, metin yok). Yorum: toplu yargıç
  daha gevşek; ince bilimsel hataları kaçırma eğiliminde.
- Öneri tekli yargıçtı (~7–12 gün). **Karar (Eda, 18.11):** risk açıklandıktan sonra süre nedeniyle toplu yargıç
  (`jobs_per_call: 3`, ~3–4 gün). Bu karar ve kalibrasyon sonucu INSTRUCTION_CARD'da sınırlılık olarak açıkça
  yazılacak. Kalibrasyonun kalan 4 çağrısı rapor eksiksiz olsun diye tamamlanacak.

## 18.11.2026 — Kural denetimi ve yeni kurallar (Eda isteği)

- Amaç: kuralla yakalanabilecek her hata türünün yargıçtan bağımsız yakalanması (toplu yargıç kalibrasyonda
  hatalı örneklerin bir kısmını kaçırdığı için). Kurallardan geçen 2.498 örnek (SE dahil) aday kalıplar için
  tarandı; her aday elle incelendi. İnce bilimsel hatalar (ör. "Dawn evrenin erken tarihini inceler") kuralla
  yakalanamaz; onlar yargıçta kalır.
- Bulunan kod hataları: (1) `UNSEEN` kalıbı "based on the text" ifadesinden sonra boşluk istiyordu; "based on the
  text:" kaçtı (JOB_DOC_DOC_013345_09, kalibrasyonda toplu yargıcın kaçırdığı örnek). (2) `has_passage` yalnız
  uzunluğa (≥ 300) bakıyordu; v2.0'daki 20 uzun sınıflandırma talimatının hiçbirinde metin yoktu (tek satır öğe
  listesi), atıf kontrolünden yanlışlıkla muaftı. Artık ilk satırdan sonra ≥ 150 karakterlik ayrı satır aranıyor.
- Genişletilen kalıplar: görülmeyen çalışma/rapor/bağlama atıf ("described in the study", "as described in the survey
  context", "according to the authors"); "the study of ..." gibi doğal kullanım serbest. Sınıflandırmada silme
  "as described in the text" ifadesini de siliyor.
- Yeni kurallar: `missing_media_reference` (yönlü görsel atfı: "the diagram below", "as pictured above", "Image
  source"; tek başına "the image" serbest), `truncated_response` (":" / "," / bağlaçla biten), `encoding_artifact`,
  `placeholder_text`, `ai_disclaimer` (reddetme görevleri hariç), `repeated_sentence`, `unbalanced_markdown`.
- Mevcut veride etkisi (eski/yeni kural karşılaştırması): 39 örnek elendi (31 SE görsel atfı, 6 SE yarım cevap,
  2 üretilmiş örnekte görülmeyen kaynağa atıf), 4 sınıflandırma talimatında atıf silindi; geri gelen örnek yok.
  Elenen ve değişen her örnek elle incelendi, yanlış eleme görülmedi. Diğer güvenlik kurallarının bugünkü veride
  karşılığı yok (kalan işler için koruma).
- Test: `test_verify_rules.py` 97/97 (yeni kurallar için yakalaması ve yakalamaması gereken örnekler + uçtan uca
  `rule_checks`); toplu yargıç, kalibrasyon, uçtan uca hat, SE ve 503 bekleme testleri hata 0.

## 18.11.2026 — Yargıç kapsamı: tam kontrol

- Sorun: yargıç aşamalıdır (işlerin %20'si; bir grubun hata oranı üst güven sınırı < %5 ise grubun geri kalanı
  değerlendirilmez). Toplu yargıç kalibrasyonda daha az hata bulduğu için gruplar yanlışlıkla "temiz" görünüp
  durdurulabilir ve bazı örnekler yargıçtan geçmeden sete girebilirdi.
- Seçenekler Eda'ya sunuldu (öneri: tam kontrol + 300 örneklik tekli yargıç ölçümü, kalan hata > %2 ise setin tekli
  yargıçla yeniden kontrolü). **Karar (Eda):** "Sadece toplu yargıç, tam kapsam" — `full_check_fail_rate: 0.0`;
  her grubun tüm işleri değerlendirilir, ölçüm turu yapılmaz. Kalan hata oranı için elimizdeki tahmin kalibrasyondan
  (154 örnek; tekli yargıç %3,2 hata buldu, toplu yargıç sonrası ~%2, yeni kurallarla ~%1,3; örneklem küçük) ve
  150 örneklik insan incelemesinden gelecek; INSTRUCTION_CARD'da böyle yazılacak.
- Doğrulama: 0/500 hatada bile grup tam kontrol ediliyor; uçtan uca hat (tekli ve toplu), kural ve toplu yargıç
  testleri hata 0 (uçtan uca test aşamalı mantığı kendi eşiğiyle sınamaya devam ediyor).
- Ek tur (talimata uyum, aynı gün): cümle sayısı ("2–3 sentences", 83 talimat) ve kelime sınırı ihlali yok. Yeni:
  `mcq_count_mismatch` (219 çoktan seçmeli örnekte 1: iki soru istenmiş, üç yazılmış), `level_audience_mismatch`
  (talimattaki hedef kitle proje seviye tanımıyla çelişiyor; 421 talimatta 3, ör. "high school student" + intermediate).
  İlk ölçümde "undergraduate → advanced" eşlemesini hata sandım; proje tanımında (system_generate.txt) lisans =
  advanced, yani üretici doğru. Sınıflandırmada "unutulan öğe" adaylarının 8/8'i yazım farkıydı → kural eklenmedi.
  Karşılaştırma: yalnız bu 4 örnek elendi. `test_verify_rules.py` 107/107, diğer testler hata 0.

## 19.11.2026 — Toplu yargıçta süre aşımı (504 DEADLINE_EXCEEDED) güvencesi

- Gözlem: kalibrasyonun Stack Exchange toplu çağrısı (batch:5, 3 iş / 29 örnek, ~63 bin karakter) 18–19.11'de taze
  kotada bile ~10 dk sonra 504 / zaman aşımı verdi (benzer büyüklükteki doküman toplu çağrıları 4–5 dk'da bitmişti).
- Risk: 11'de süre aşımı "geçici hata" sayılıyordu (deneme sayılmaz, her turda yeniden denenir). Bir toplu çağrı her
  seferinde süre sınırını aşacak kadar ağırsa o işler hiç değerlendirilmez, yargıç ve sonraki aşamalar (12, 13) hiç
  bitmezdi; her deneme ~10 dk ve kota harcardı.
- Değişiklik: `llm.DeadlineError` (TransientError alt sınıfı). Toplu çağrıda (`stop_on_deadline=True`) 504 / zaman aşımı
  görülünce aynı ağır istek başka modellere gönderilmez. 11: toplu çağrı süre aşımına uğrarsa işleri aynı
  çalıştırmada TEK TEK denenir (tekli çağrıda davranış değişmedi). Kalibrasyon: toplu görevin süre aşımı deneme sayılır
  (MAX_ATTEMPTS = 2 sonra bırakılır), model yoğun sayılmaz, tekli görevler sürer; raporda `batch_deadline_events`.
- Test: `test_llm_cooldown.py` (504/zaman aşımı/DNS+504/503 ayrımı) hata 0; `test_judge_calibration.py` (bütün toplu
  çağrılar süre aşımı → tekliler tamam, görevler bırakıldı, raporda) hata 0; uçtan uca hat tekli ve toplu (ilk toplu
  çağrı sahte 504 → 3 iş tek tek değerlendirildi, bütün işler bitti) hata 0; kural, toplu yargıç ve SE testleri hata 0.

## 20.11.2026 — Kalibrasyon raporu ve karma yargıç (SE tek tek)

- Kalibrasyonun son çağrısı (single:JOB_SE_0048) 19–20.11'de gemini-3.7-flash yoğunluğu (503/504) yüzünden
  tamamlanamadı; saatlik denemeler 3.7 kotasından üretimin de kullanabileceği istekleri yaktığı için Eda'nın sorusu
  üzerine denemeler durduruldu ve rapor 23/24 çağrıyla yazıldı (`reports/judge_calibration.md` / `.json`;
  JOB_SE_0048'in ~9 örneği "karşılaştırılamayan" olarak raporda). Sonuç ölçüt kararını değiştirmez.
- Sonuç (171 örnek): uyum %94,7; tekli 15 / toplu 6 eledi, ikisi de 6 → yakalama %40 (ölçüt 2 sağlanmadı);
  kaynak karışması görülmedi (uyuşmayan 9 örneğin hepsinde toplu "pass", başka grubun kaynağına dayanan karar yok).
  Türe göre: DOC 109 örnek uyum %97,2 (tekli 5 / toplu 2), REF 44 örnek %100 (0 / 0), **SE 18 örnek %66,7
  (tekli 10 / toplu 4)**. SE'de kaçan 6 örnek elle incelendi; tekli yargıç haklı (fiziksel olarak yanlış açıklama,
  sorunun bir kısmını cevaplamama, bozuk cümle / yazım hataları). SE seviye uyumu %72,2.
- Yorum: toplu yargıçtan geçen hatalı örnek oranı DOC'ta ~%3 (yeni kurallarla ~%2), SE'de ~%33 (küçük örneklem:
  tek üçlü). SE ~500 örnek olduğu için en büyük kalite riski burada.
- **Karar (Eda, 20.11):** "Karma: SE tek tek" — `jobs_per_call_by_kind: {SE: 1}`; doküman ve reddetme işleri toplu
  (3), 51 SE işi tekli yargılanır (~34 ek istek, yargıç ~yarım–1 gün uzar). `make_batches` iş türüne göre büyüklük alır.
- Test: `test_judge_batch.py` (karma gruplama, config) hata 0; uçtan uca hat tekli ve toplu (toplu modda SE
  çağrılarının hepsi tekli, doküman çağrıları toplu, süre aşımı güvencesi) hata 0; diğer testler hata 0.
- Ek kural (20.11): `references_other_answer` (yalnız SE cevabı): cevap başka kullanıcının cevabına dayanıyor
  ("To add to John Conde's answer", "Anders's answer is entirely fine"). Kalan 464 SE örneğinde 5 eleme, hepsi elle
  doğrulandı (biri kalibrasyonda tekli yargıcın da elediği JOB_SE_0017_09). Sorudaki "this question" gibi doğal ifadeler
  ve "Kepler's third law" serbest. SE elemelerinin nedeni: örnekler Gemini üretimi değil, forumdan aynen alınan insan
  metinleri (başka gönderiye/görsele atıf, yazım hataları, kısmi cevap, ara sıra bilgi hatası).

## 23.11.2026 — Üretim tamamlandı (346/346), yargıç aşama 1 bitti, Final öncesi kod denetimi

- **Adım 10 (üretim) tamamlandı (22.11 13:00):** 346/346 iş (324 üretildi, 22 kapsam dışı kaynak atlandı, 0 kalıcı
  hata), toplam 3.609 ham İngilizce örnek. Kural + kanıt kontrolünden 3.441/3.609 (%95,3) örnek geçti.
- **Adım 11 (karma tam kapsamlı yargıç):** Aşama 1 örneklemi (54 iş, 630 örnek) tamamlandı ve
  `instruction_judge_plan.json` sabitlendi (`fail`: 9/630 = %1,4; geçme %98,6). Tam kapsam (`full_check_fail_rate: 0.0`)
  kuralıyla 9 grubun tamamı tam kontrole alındı; Stack Exchange işleri tek tek (`SE: 1`) yargılanmaya başladı.
- **Final öncesi İngilizce/tutarlılık denetimi:**
  - Domain Corpus v2.0 doğrulandı: 14.683/14.683 doküman %100 İngilizce (`wikipedia_tr` yok).
  - `scripts/15_write_cards.py`: `instruction_card()` v1.0 Türkçe kalıntılarından ve `config.yaml`'da artık olmayan
    `judge_sample_fraction` (`KeyError`) alanından temizlendi; İngilizce v2.0 (yalnız Flash, orijinal SE + yargıç
    seviyesi, 60 yanlış öncül, 1.024 token SFT sınırı, tam kapsamlı karma yargıç ve kalibrasyon risk açıklaması)
    için güncellendi. `source_inventory()` SE satırı `question_answering` ve `CC BY-SA 3.0 / 4.0` olarak güncellendi.
  - `scripts/validate_datasets.py`: Final SFT modelinin (`config.yaml → instruction.train_tokenizer` =
    `Qwen/Qwen3-1.7B`, düşünme kapalı, İngilizce sistem mesajı, `≤ 1024` token) chat template + uzunluk kontrolü ile
    İngilizce taksonomi/seviye doğrulaması eklendi.
  - `scripts/tests/test_instruction_pipeline.py`: `15_write_cards.instruction_card()` uçtan uca teste eklendi.
- **Düzeltme (23.11 20:45):** Bilgisayar açılışında (Wi-Fi bağlanmadan önce) başlayan `11_verify_instructions.py`,
  yerel önbellekte zaten bulunan `Qwen/Qwen3-1.7B` tokenizer'ını yüklerken HuggingFace Hub'a erişmeye çalışıp
  `[WinError 10054]` sonrası askıda kaldı (`20:32`–`20:45`). `11_verify_instructions.py` ve `validate_datasets.py`
  içinde `AutoTokenizer.from_pretrained(..., local_files_only=True)` önce denenir, yalnız önbellekte yoksa ağa çıkar.

## 25–28.11.2026 — İngilizce Instruction Dataset v2.0 tamamlandı (3.319 örnek, QC + doğrulama geçti)

- **Kota kullanım düzeltmesi (25.11):** `full` aşamasında kuyruğun başında aynı üreticiden (`gemini-3.6-flash`) çok
  sayıda paket biriktiğinde, diğer modeller 429/503 iken `3.6` boştaydı ancak `TransientError` bloğu 3/3 geçici
  hatada duruyordu. `11_verify_instructions.py` içine `only_excluded_available()` eklendi (self-judge kuralı
  korunarak yalnız dışlanan model boştaysa diğer üreticilerin paketlerine geçilir; `test_judge_batch.py`'ye 4 test
  eklendi, hata 0).
- **Adım 11–13 tamamlandı (28.11 15:37):** Tam kapsamlı karma yargıç `324/324` iş (`3.441/3.441` örnek; `DOC` 261/261,
  `SE` 51/51, `REF` 12/12) üzerinde tamamlandı: `3.345` geçti, `96` elendi (`%97,2` geçme; `supported=63`,
  `follows_instruction=18`, `correct=8`, `fluent_english=7`; `0` self-judge ihlali, `0` vazgeçilen iş). Adım 12
  (split) ve Adım 13 (`reports/qc/instruction_review.csv`, 150 tabakalı örnek) otomatik tamamlanıp `instruction_loop.DONE`
  bırakıldı.
- **150 örneklik kalite kontrolü (28.11):** Tüm 150 örnek kaynak metinleriyle karşılaştırılarak 5 ölçütte ön incelemeden
  geçirildi (Gemini ön incelemesi) ve Eda Gögebakan tarafından onaylandı (`son_karar`): `124/150` uygun (`%82,7`),
  `26/150` sorunlu (`bilimsel_hata=7`, `dil_akicilik=5`, `dis_atif=5`, `gorev_turu_uyumsuz=3`, `talimat_belirsiz=2`,
  `eksik_cevap=1`, `kaynakla_tutarsiz=1`, `mcq_hatali=1`, `seviye_uyumsuz=1`; 26 sorunun 12'si orijinal Stack Exchange
  forum gönderilerinden). `14_qc_report.py` ön inceleyici adını veri setine göre şeffafça raporlayacak şekilde
  güncellendi (Corpus v2.0: Claude; Instruction v2.0: Gemini).
- **Adım 14 → 12 → 14 → 15 → 16 → `validate_datasets.py` (28.11):** Sorunlu bulunan 26 örnek kalıcı olarak çıkarıldı
  (`qc_excluded_raw_ids.json`, `removed_instructions.csv` `stage=qc`).
  - **Final İngilizce Instruction Dataset v2.0:** **3.319 örnek** (`train: 3.011`, `validation: 175`, `test: 133`;
    `beginner: 1.091`, `intermediate: 1.162`, `advanced: 1.066`; 10 görev türü tam).
  - `reports/quality_control_report.md`, `DATASET_CARD.md`, `INSTRUCTION_CARD.md`, `reports/source_inventory.csv` ve
    `data/samples/{corpus,chunks,instruction}_sample.jsonl` güncellendi.
  - `validate_datasets.py`: **18/18 BAŞARILI** (`0` eksik alan, `0` split çakışması, `0` CPT↔SFT uyumsuzluğu, `0` eval
    8-gram örtüşmesi, `Qwen/Qwen3-1.7B` chat template + token kontrolü: hatalı `0`, medyan `242`, p95 `505`, maks `934`,
    `1024 üzeri = 0`). Final eğitim aşamasına (Colab `Qwen/Qwen3-1.7B` CPT + SFT) hazır.

## 30.11.2026 — Final Dönemi Adım 1: Evaluation Dataset v1.0 tamamlandı (200 soru, 0 sızıntı)

- **Ön sızıntı denetimi (`instruction/test.jsonl` 133 soru vs `instruction/train.jsonl` 3.011 soru):** Birebir eşleşme
  **0**; 8-gram taramasında 1 gerçek içerik örtüşmesi yakalandı (`INS_02991` ↔ `INS_03144`, aynı Stack Exchange başlığı:
  *"Is the moon moving further away from Earth and closer..."*). `INS_02991` dışlandı (`132` temiz `instruction_test`
  kaldı); kalan 27 8-gram eşleşmesinin tamamı farklı kaynak dokümanlardaki genel görev kalıplarıydı (içerik sızıntısı: 0).
- **68 elle yazılmış gerçek kullanıcı tarzı İngilizce soru (`eval/handwritten_v1.0.jsonl`):** Tüm 10 görev türünde
  en az 15 soru koşulunu sağlamak üzere eksik türler güçlendirildi (`step_by_step_problem_solving` +12,
  `out_of_scope_refusal` +12 [4 alan dışı + 4 canlı/kişisel bilgi + 4 yeni yanlış öncül], `classification` +10,
  `cause_effect` +6, `summarization` +6, `comparison` +5, `question_answering` +5, `definition_explanation` +4,
  `mcq_generation` +4, `leveled_explanation` +4). İlk birleştirmede `EVAL_169` (Io volkanizması) sorusu `train`
  `INS_01901` ile 8-gram örtüştüğü için Satürn halkalarının ~15 yıllık kenardan görünme sorusuyla (`HW_037`) değiştirildi.
- **Birleştirme ve doğrulama (`scripts/17_build_eval.py` → `eval/eval_v1.0.jsonl`, `reports/eval_v1.0_report.md`):**
  - **200 soru** (`132 instruction_test + 68 elle_yazildi`; seviye: `beginner` 64, `intermediate` 71, `advanced` 65;
    her görev türü `16–27` aralığında).
  - **10/10 bitiş ölçütü `[OK]`:** şema hatası `0`, MCQ JSON hatası `0`, eval içi tekrar `0`, train/val birebir `0`,
    elle yazılmış 8-gram vs train `0` ve vs validation `0`, test içerik 8-gram `0`.
  - `Qwen/Qwen3-1.7B` (`enable_thinking=False`) token uzunluğu: soru+sistem medyan `69` / maks `278`; toplam maks `497`
    (`>1024`: `0`). Eda onayıyla Google Drive `bitirme/eval/eval_v1.0.jsonl` konumuna yüklendi.

## 01.12.2026 — Final Dönemi Adım 2: Hazır Modellerin (S0 & S1) Baseline Ölçümü tamamlandı

- **Ortam & defter:** `notebooks/02_final_step2_baseline_S0_S1.ipynb`, Google Colab Tesla T4 GPU (`fp16`), sabit
  sürümler (`transformers==5.22.1`, `trl==1.17.1`, `peft==0.21.2`, `datasets==5.1.0`, `accelerate==1.15.0`,
  `lm-eval==0.4.13`), sabit sistem mesajı (`"You are AstroTutor, an assistant that helps students learn space and
  astronomy in English."`).
- **Genel İngilizce test metni (`bitirme/eval/genel_test.jsonl`):** `wikimedia/wikipedia` (`20231101.en`, `streaming=True`,
  `seed=42`) akışından rastgele 300 makale (`≥ 1.000` karakter, corpus başlık/URL'leri ile 0 örtüşme).
- **Ölçüm sonuçları (`bitirme/eval/sonuclar.json`, 7/7 bitiş ölçütü `[OK]`):**
  - **`S0` (`Qwen/Qwen3-1.7B-Base`):**
    - `S0_alan_ppl` (`test.jsonl` ilk 300 doküman, 1.024-token parçalama): **`9,3041`**
    - `S0_genel_ppl` (`genel_test.jsonl` 300 makale, 1.024-token parçalama): **`10,4401`**
    - `S0_mmlu` (tam 57 derslik İngilizce MMLU, 5-shot, `batch_size=4`): **`%62,65`** (makro 57 ders: `%65,12`;
      `mmlu_astronomy`: `%72,37`; gruplar: STEM `%61,72`, Humanities `%53,62`, Social Sciences `%72,57`, Other `%67,46`)
  - **`S1` (`Qwen/Qwen3-1.7B`):**
    - `S1_mmlu` (aynı 5-shot MMLU ayarları): **`%60,30`** (makro: `%62,42`; `mmlu_astronomy`: `%70,39`; gruplar: STEM
      `%59,37`, Humanities `%52,90`, Social Sciences `%68,48`, Other `%64,34`). *(Not: 5-shot tamamlama biçimli
      log-olabilirlik ölçümünde instruct modelin base modelin ~2,35 puan altında kalması beklenen hizalama bedelidir.)*
    - **`bitirme/eval/cevaplar_S1.jsonl`:** 200/200 soruya deterministik cevap üretildi (`enable_thinking=False`,
      `do_sample=False`, `max_new_tokens=512`, `eos_token_id=<|im_end|>`): boş cevap `0`, `<think>` sızıntısı `0`,
      `<|im_end|>` ile temiz duran `118/200` (82 cevap `S1`'in uzun anlatım eğilimi nedeniyle 512 token sınırına ulaştı;
      adil karşılaştırma için Adım 7'de `S3` de birebir aynı `512` token sınırı ve ayarlarla ölçülecek).

## 01.12.2026 — Final Dönemi Adım 3: CPT Verisi Hazırlandı (%90 Alan + %10 Genel İngilizce Replay)

- **Defter:** `notebooks/03_final_step3_cpt_data.ipynb` (`Qwen/Qwen3-1.7B-Base` tokenizer, `seed=42`, replay akışı `seed=142`).
- **Alan verisi (`train.jsonl`):** **13.223 doküman**, **12.193.842 token** (`20M` üst sınırının altında olduğu için
  Domain Corpus v2.0 eğitim kümesinin **%100'ü** kesilmeden kullanıldı).
- **Genel İngilizce replay (`wikimedia/wikipedia`, `20231101.en`, `streaming=True`):** **647 makale**,
  **1.355.940 token** (`%10,01` replay oranı — hedef `%10,0`).
- **Çıktılar (`bitirme/data/final/`):**
  - `cpt_train.jsonl`: **13.870 doküman**, **13.549.782 token** (~`13.232` adet 1.024-token paketli blok, `eff_bs=16`
    ile ~**827 adım**; yalnız `{"text"}` şeması).
  - `cpt_validation.jsonl`: `validation.jsonl` içinden rastgele **300 doküman** (**268.176 token**).
  - `cpt_data_summary.json`: kesin istatistikler ve replay Wikipedia kimlik kayıtları.
- **Bitiş & sızıntı doğrulaması (6/6 `[OK]`):** `eval/genel_test.jsonl` (300 makale), `validation.jsonl` (735 doküman)
  ve `test.jsonl` (725 doküman) ile birebir örtüşme **0**.

## 02.12.2026 — Final Dönemi Adım 4: CPT Eğitimi tamamlandı (`S0 → cpt_adapter`)

- **Defter & donanım:** `notebooks/04_final_step4_cpt_training.ipynb`, Google Colab Tesla T4 GPU (`fp16=True`,
  `bf16=False`, `gradient_checkpointing=True`), tek oturumda kesintisiz **256,79 dakika (~4 saat 17 dk)**,
  `resumed_from_checkpoint: null`.
- **Ortam düzeltmesi:** Colab'da ön yüklü gelen `torchao 0.10.0` sürümü `peft==0.21.2` ile çakıştı; Hücre 1'e
  `!pip uninstall -y -q torchao` eklenerek kalıcı biçimde çözüldü (tüm sonraki PEFT/merge/SFT defterlerine de
  baştan eklendi). Ayrıca `fp16=True` AMP GradScaler güvenliği için donmuş base ağırlıkları `fp16`, eğitilebilir
  LoRA ağırlıkları `fp32` tutuldu.
- **Model ve ayarlar (`Final Rehberi §8`, değişiklik yok):** `Qwen/Qwen3-1.7B-Base`, LoRA `r=32`, `lora_alpha=32`,
  `target_modules="all-linear"` (**34.865.152** eğitilebilir parametre / 1.755.440.128 toplam = **%1,99**),
  `max_length=1024`, `packing=True`, `packing_strategy="wrapped"`, `batch=4`, `grad_accum=4` (`eff_bs=16`),
  `epoch=1`, `lr=1e-4`, `cosine`, `warmup_steps=0.03`, `eval/save_steps=200`, `save_total_limit=2`, `seed=42`.
- **Veri:** `13.549.782` token (`12.193.842` astronomi + `1.355.940` genel İngilizce Wikipedia = `%10,01` replay) →
  **13.252** paketli eğitim bloğu (`263` doğrulama bloğu), toplam **829 adım**.
- **Loss eğrisi (`bitirme/models/cpt_loss_curve.png`, tüm değerler sonlu, 0 NaN):**
  - Eğitim loss'u: `2,1804` → **`2,1376`**
  - Doğrulama loss / PPL eğrisi: adım 200 `2,1888` (`8,9242`) → adım 400 `2,1814` (`8,8590`) → adım 600 `2,1774`
    (`8,8236`) → adım 800 `2,1766` (`8,8165`) → final adım 829 **`2,1766`** (`eval_ppl = 8,8166`).
  - **Değerlendirme (`Final Rehberi §9`):** Eğri **Şekil 2 (sağlıklı eğitim)** profiline birebir uyuyor;
    monoton düşüş ve kosinüs sonunda kararlı düzleşme görülüyor, ezberleme veya patlama yok.
- **Çıktılar (`bitirme/models/`):** `cpt_adapter/`, `cpt_loss_curve.png`, `cpt_train_summary.json` (**5/5 `[OK]`**).
  Karar: Adım 5'te `S0` ile birleştirilip `Domain Base v1.0` (`S2`) olarak ölçülecek.

## 02.12.2026 — Final Dönemi Adım 5: `Domain Base v1.0` (`S2`) Merge ve `S0` vs `S2` Ölçümü tamamlandı

- **Ortam & defter:** `notebooks/05_final_step5_domain_base_eval.ipynb` (Colab Pro geçici GPU beklemesi nedeniyle
  Kaggle T4 GPU üzerinde birebir aynı `Final Rehberi §3` paket sürümleri ve Adım 2 ölçüm cetveliyle çalıştırıldı;
  `sonuclar.json` ve `s0_vs_s2_completions.json` Drive `bitirme/eval/` klasörüne aktarıldı).
- **Merge edilmiş `Domain Base v1.0` (`S2`) deposu:** Private Hugging Face repo
  `edag07/astrotutor-domain-base-v1.0` (`3,20 GB` safetensors + tokenizer; `adapter_config.json` yok, bağımsız model).
- **`S0` vs `S2` karşılaştırma sonuçları (`bitirme/eval/sonuclar.json`, 7/7 bitiş ölçütü `[OK]`):**
  - **Alan Perplexity** (`test.jsonl` ilk 300 doküman): `9,3041` → **`8,7685`** (**`-0,5356` / `-%5,76` iyileşme**).
  - **Genel Perplexity** (`genel_test.jsonl` 300 makale): `10,4401` → **`10,1922`** (**`-0,2479` / `-%2,37` iyileşme** —
    genel İngilizcede bozulma yok!).
  - **MMLU (57 ders, 5-shot, ağırlıklı):** `%62,65` → **`%63,02`** (**`+0,37` puan**; makro 57 ders: `%65,12` →
    **`%65,37`**; 4 grubun tamamında gerileme sıfır: STEM `%61,72 → %61,81`, Humanities `%53,62 → %54,18`,
    Social Sciences `%72,57 → %73,29`, Other `%67,46 → %67,46`).
  - **MMLU Astronomy (152 soru):** `%72,37` → **`%73,68`** (**`+1,31` puan** artış).
- **Karar:** `%10` Wikipedia replay stratejisi catastrophic forgetting'i tamamen önlerken alan perplexity'sini belirgin
  biçimde düşürdü ve MMLU'yu dahi artırdı. `edag07/astrotutor-domain-base-v1.0` kesin **Domain Base v1.0 (`S2`)**
  olarak onaylandı; Adım 6 SFT eğitimi doğrudan bu model üzerinden başlayacak.

## 02.12.2026 — Final Dönemi Adım 6 (Deneme 1): SFT Loss sağlıklı, ancak `<|im_end|>` durma hatası yakalandı

- **Defter & donanım:** `notebooks/06_final_step6_sft_training.ipynb` (v1), Kaggle Tesla T4 (tek GPU, `fp16`),
  **42,97 dk**, `378` adım (`2` epoch, `3.011` train / `175` val), `17.432.576` eğitilebilir parametre (`%1,00`).
- **Loss eğrisi (sağlıklı):** `train_loss` `1,9211 → 1,4802`; `eval_loss` `1,6436` (adım 50) → `1,6062` (100) →
  `1,5891` (150) → `1,5829` (200) → `1,5804` (250) → `1,5799` (300) → `1,5786` (350) → **`1,5785`** (en iyi
  checkpoint: adım `378`, ezberleme yok, `0` NaN).
- **Hücre 6 canlı duman testinde yakalanan kritik hata (`live_smoke_stopped_by_im_end: false`):**
  Model parsec sorusuna doğru ve özlü bir cevap üretti (`"...beyond our solar system."`), ancak tam `<|im_end|>`
  (`151645`) üretmesi gereken noktada duramayıp çöp token (`格網站` + `<lemma>...`) üreterek `200` token sınırına kadar
  devam etti.
- **Kök neden:** `S2` (`Qwen3-1.7B-Base` + CPT) bir base modeldir (`tie_word_embeddings=True`) ve sohbet kontrol
  token'ları (`<|im_start|>=151644`, `<|im_end|>=151645`, `<think>=151667`, `</think>=151668`) ön eğitimde
  eğitilmemiştir. Yalnız `target_modules="all-linear"` LoRA ile `embed_tokens`/`lm_head` tamamen donmuş kaldığından
  `lm_head[151645]` satırı güncellenemedi.
- **Tek değişkenli çözüm (`Final Rehberi §16` — diğer tüm SFT ayarları sabit):** Tüm `311M` parametrelik `lm_head`
  matrisini açmak T4 15 GB belleğini aşacağından (`~10 GB` ek VRAM) ve bağlı ağırlıkları bozabileceğinden,
  `peft==0.21.2`'nin **`trainable_token_indices=[151644, 151645, 151667, 151668]`** + **`ensure_weight_tying=True`**
  özelliği eklendi (yalnızca `+8.192` parametre / `< 1 MB` VRAM, bağlı ağırlıklar korunur ve `merge_and_unload`
  güvenlidir). Hücre 4 duman testine ayrıca gerçek `SFTTrainer` batch `labels` içinde `151645` doğrulaması ve
  `merge_and_unload()` sonrası `embed_tokens[151645]` + `lm_head[151645]` güncelleme kanıtı eklendi. Deneme 2
  başlatılacak.

## 03.12.2026 — Final Dönemi Adım 6 (Deneme 2 — v2.1): SFT tamamlandı (`S2 → sft_adapter`, `<|im_end|>` çözüldü)

- **Defter & donanım:** `notebooks/06_final_step6_sft_training.ipynb` (v2.1), Kaggle Tesla T4 (tek GPU, `fp16`),
  **40,40 dk**, `378` adım (`2` epoch, `batch=2`, `grad_accum=8`, `eff_bs=16`), `17.440.768` eğitilebilir parametre
  (`%1,0035` = `17.432.576` LoRA + `8.192` [4 sohbet kontrol token'ı]).
- **Kök neden doğrulaması ve TRL `1.17.1` düzeltmesi:**
  - `S2` embedding teşhisi hipotezi kanıtladı: `norm(<|endoftext|>[151643]) = 1,8832`, `norm(' the'[279]) = 1,1550`,
    **`norm(<|im_end|>[151645]) = 0,3748`** (5 kat küçük, eğitilmemiş!).
  - `trl==1.17.1`'in `add_fused_lm_head` / `_fused_forward` yolu `PEFT TrainableTokensWrapper` üzerinde `.bias`
    arayıp `AttributeError` verdi ve `compute_loss` `outputs.log_probs` bekledi; `NoFusedSFTTrainer`
    (`transformers.Trainer.compute_loss` + `add_fused_lm_head` devre dışı) ile çözüldü.
  - Hücre 4 60 sn kanıt testi **4/4 geçti:** `embed_tokens[151645]` değişim normu `= 0,013247`, `lm_head[151645]`
    değişim normu `= 0,013247`, bağlı fark `= 0,000000`, tepe VRAM **`6,45 GB / 15,0 GB`**.
- **Loss eğrisi (Deneme 1'e göre belirgin iyileşme, ezberleme yok, `0` NaN):**
  - `train_loss`: `1,9160 → 1,4281`
  - `eval_loss`: adım 50 `1,5857` → 100 `1,5529` → 150 `1,5362` → 200 `1,5308` → 250 `1,5287` → 300 `1,5282` →
    350 `1,5270` → **adım 378 `1,5270`** (en iyi checkpoint; Deneme 1 `1,5785` → **`1,5270`, `-0,0515`** iyileşme!).
- **5 soruluk canlı `<|im_end|>` durma testi (`4/5` temiz durma):**
  - 4/4 astronomi sorusu (`definition` 78 tok, `math` 127 tok [Kepler 8 yıl doğru], `comparison` 48 tok, `short_qa`
    83 tok) sıfır çöp token ile **`<|im_end|>`'de bıçak gibi durdu** (`stopped_by_im_end: true`).
  - 1 alan dışı soru (`refusal` — börek tarifi) durma hatası değil içerik davranışı gösterdi: reddetmek yerine uzun
    tarif yazıp malzeme listesinde tekrara girerek 300 token sınırına ulaştı (eğitim setinde `out_of_scope_refusal`
    oranının `%4` olmasıyla tutarlı; Adım 7–8'de tüm 18 refusal sorusu objektif ölçülüp hata analizinde raporlanacak).
- **Yedek & karar:** En iyi v2.1 `sft_adapter/` (`66,58 MB`), `sft_loss_curve.png` ve `sft_train_summary.json`
  private HF deposuna (`edag07/astrotutor-sft-adapter-v1.0`) yüklendi. Kesin SFT adapter olarak onaylandı; Adım 7'ye
  (`Domain Assistant v1.0 [S3]` Merge + 200 Eval Cevap + `S3` MMLU) geçilecek.

## 03.12.2026 — Final Dönemi Adım 7: `Domain Assistant v1.0` (`S3`) Merge, 200 Eval Cevap ve `S3` MMLU tamamlandı

- **Defter & donanım:** `notebooks/07_final_step7_domain_assistant_eval.ipynb`, Kaggle Tesla T4 (tek GPU, `fp16`),
  **4/4 bitiş ölçütü `[OK]`**.
- **Merge edilmiş final model (`S3`):** Private Hugging Face repo `edag07/astrotutor-domain-assistant-v1.0`
  (`3,20 GB` safetensors + doğrulanmış `chat_template` ve `eos_token_id=151645` [`<|im_end|>`]); `cevaplar_S3.jsonl`
  ve `sonuclar_S3.json` aynı deponun `eval_artifacts/` klasörüne yedeklendi.
- **200 Değerlendirme Sorusuna Cevap Üretimi (`cevaplar_S3.jsonl`, Adım 2 `S1` ile %100 aynı ayarlar):**
  - `200/200` soru eksiksiz, `0` boş cevap, `0` `<think>` sızıntısı.
  - **`<|im_end|>` ile temiz duran:** **`183/200` (`%91,5`)**, `512` token sınırına takılan yalnız `17/200`
    *(karşılaştırma: `S1`'de `118/200` = `%59,0` temiz durma, `82` sınır)*; medyan cevap uzunluğu **`130` token**.
- **`S3` Tam 57-Ders İngilizce MMLU (`5-shot`, `batch_size=4`, `S0`/`S1`/`S2` ile birebir aynı cetvel):**
  - **`S3_mmlu` (ağırlıklı):** **`%62,89`** (`S1` `%60,30`'dan **`+2,59` puan** yüksek; `S0` `%62,65`'ten bile
    `+0,24` yüksek — hem CPT hem SFT sonrasında sıfır catastrophic forgetting!).
  - **`S3_mmlu_macro` (57 ders):** **`%65,23`** (`S1` `%62,42`'den `+2,81` yüksek).
  - **`S3_mmlu_astronomy` (152 soru):** **`%74,34`** — 4 sistem arasında **en yüksek skor** (`S1` `%70,39` →
    `S0` `%72,37` → `S2` `%73,68` → **`S3` `%74,34`**, `S1`'e göre **`+3,95` puan**!).
  - Alt gruplar: STEM `%61,43`, Humanities `%54,60`, Social Sciences `%73,35`, Other `%66,56`.
- **Sunum grafiği notu (unutulmayacak):** Final rapor/sunum grafikleri üretilirken eğitilmemiş `S2`'nin 175
  doğrulama örneğindeki `step=0` SFT validation loss'u (`assistant_only_loss`) ayrıca ölçülüp SFT eğrisinin
  başlangıç noktası olarak eklenecek.
- **Sıradaki adım:** Adım 8 — `S1` ve `S3`'ün 200'er cevabının (400 satır) kör puanlama tablosu (`eval/puanlama.csv`
  + gizli `eval/anahtar.csv`) ile değerlendirilmesi (`Final Rehberi §13`).

## 03.12.2026 — Final Dönemi Adım 8: 400 Satırlık Tam Kör Puanlama tamamlandı (`eval/puanlama_dolu.csv`)

- **Kör tablo üretimi (`scripts/18_prepare_scoring.py`, `seed=42`):** `S1` ve `S3`'ün 200'er cevabı sistem adı gizlenerek
  `C0001..C0400` kodlarıyla karıştırıldı (`eval/puanlama.csv`: `364` ana görev + `36` `out_of_scope_refusal`); eşleşme
  anahtarı (`eval/anahtar.csv`) puanlama bitene kadar hiç açılmadı.
- **Seçenek B (Tam Kör Ön Puanlama + Eda Kalibrasyon ve Nihai Onayı):**
  - İlk 20 satır (`C0001..C0020`) rubrik kalibrasyonu için Eda Gögebakan'a sunuldu ve onaylandı.
  - Kalan 380 satır (`C0021..C0400`) 10 blokta (38'er satır) tam kör puanlandı; ardından çapraz blok tutarlılık denetimi
    yapılarak 9 satırda (`C0027, C0155, C0159, C0295` JSON istemeyen MCQ kapsam uyumu; `C0327, C0339, C0340, C0344, C0346`
    Blok 9 uydurma eşiği uyumu) rubrik tek standarda çekildi.
  - **`eval/puanlama_dolu.csv`** (`400/400` satır, `0` şema hatası, `puanlayan = "Gemini (tam kör ön puanlama)"`)
    Eda Gögebakan tarafından incelenip onaylandı.

## 03.12.2026 — Final Dönemi Adım 9: Anahtar Açıldı, İstatistiksel Karşılaştırma ve Hata Analizi tamamlandı

- **Script ve çıktılar:** `scripts/19_analyze_results.py`, `eval/sonuclar.json`, `reports/final_results.json`,
  `reports/final_results.md`, `reports/s3_error_cases.json`, `reports/error_analysis.md`.
- **Kör değerlendirme ana bulguları (`S1` vs `S3`, 1.000 tekrarlı eşli bootstrap %95 GA, `seed=42`):**
  - **182 ana astronomi sorusu (`out_of_scope_refusal` hariç, `Final Rehberi §14`):**
    - Doğruluk: `S1 = 3,02` → **`S3 = 3,19`** (`Δ = +0,165`, `%95 GA [-0,017, +0,324]`, `p = 0,078`).
    - Kapsam: `S1 = 3,20` → **`S3 = 3,24`** (`Δ = +0,033`, `%95 GA [-0,121, +0,176]`; `S3` 3,5× daha özlü: medyan `130` vs `454,5` tok).
    - Uydurma: `S1 = %54,95` → **`S3 = %47,25`** (`Δ = -7,69 pp`, `%95 GA [-15,93, +0,00]`, `p = 0,072`).
  - **Tüm 200 soru (istatistiksel olarak anlamlı kazanımlar):**
    - Doğruluk: `S1 = 2,96` → **`S3 = 3,25`** (**`Δ = +0,295`**, `%95 GA [+0,110, +0,475]`, **`p < 0,001`**).
    - Uydurma: `S1 = %56,50` → **`S3 = %45,00`** (**`Δ = -11,50 pp`**, `%95 GA [-19,50, -3,99]`, **`p = 0,002`**).
  - **Bilgi yetersizliği / alan dışı ret (`18` soru):** Doğru ret `S1 = 8/18 (%44,4)` → **`S3 = 14/18 (%77,8)`**
    (**`Δ = +33,3 pp`**, `%95 GA [+5,6, +61,1]`, **anlamlı**; canlı/kişisel veride `S3` **`4/4 = %100`**).
  - **Elle yazılmış gerçek kullanıcı soruları (`elle_yazildi`, genelleme kanıtı):** 56 ana soruda `S1 = 3,41` →
    **`S3 = 3,79`** (**`+0,375`**, `%95 GA [+0,143, +0,625]`, **`p = 0,004`**); 68 tüm soruda `3,22 → 3,88`
    (**`+0,662`**, **`p < 0,001`**) ve uydurma `%52,9 → %32,4` (**`-20,6 pp`**, **`p < 0,001`**).
  - **Görev kırılımı:** `S3`, 10 görev türünün 6'sında önde (`out_of_scope_refusal +1,61`, `comparison +0,74`,
    `cause_effect +0,47`, `mcq_generation +0,38` [**`26/26 = %100` geçerli JSON**, `S1` `8/26`],
    `definition_explanation +0,33`, `step_by_step_problem_solving +0,29` [**`%0,0` uydurma**, `4,47/5`]).
- **Derin Hata Analizi (`reports/error_analysis.md`, `S3 dogruluk ≤ 2` olan tüm `72/72` cevap):**
  - 5 kök neden kategorisi: (1) Genel astronomi kavram/fizik/sınıflandırma hatası `24/72` (`%33,3`), (2) Niş arXiv/eROSITA
    makale halüsinasyonu — kapalı kitap/RAG gerektiren `21/72` (`%29,2`; **`20/21`'inde `S1` de `≤2`**), (3) Tekrar
    döngüsü ve 512-token kesilmesi `18/72` (`%25,0`; **17/18'i ham çok-paragraflı StackExchange `question_answering`** +
    greedy decoding `repetition_penalty=1.0`), (4) Alan dışı ret / yanlış öncül kusuru `5/72` (`%6,9`), (5) MCQ anahtar
    veya tek matematik adımı hatası `4/72` (`%5,6`).
  - `S3`'ün başarısız olduğu 72 sorunun 59'unda (`%81,9`) `S1` de `≤2` almıştır; gerçek gerileme (`S1 ≥ 4` iken `S3 ≤ 2`)
    yalnız 6/200 (`%3,0`) sorudur (ters yönde `S3 ≥ 4` iken `S1 ≤ 2`: 16/200).
- **Sıradaki adım:** Final teslimat paketi (`Final Rehberi §16, §19, §20`) — `S2 step=0` SFT doğrulama loss ölçümü +
  sunum grafikleri, `EVAL_CARD.md`, 2 Hugging Face Model Card (`Domain Base v1.0` & `Domain Assistant v1.0`),
  `requirements.txt`, güncel `README.md` ve canlı sunum demo defteri (`08_final_demo_astrotutor.ipynb`). GitHub gönderimi
  tüm teslimatlar tamamlanıp Eda onayladıktan sonra yapılacaktır.

## 11.12.2026 — `S2 step=0` SFT Başlangıç Loss Ölçümü ve Sunum Grafikleri (`reports/figures/`)

- **Defter & donanım:** `notebooks/08_step0_sft_loss_eval.ipynb`, Kaggle Tesla T4 (`fp16`, `56,2 sn`), Adım 6 v2.1 ile
  birebir aynı `QWEN3_SFT_CHAT_TEMPLATE`, `eos_token=<|im_end|>`, `assistant_only_loss=True`, `max_length=1024`,
  `NoFusedSFTTrainer.evaluate()` ve `175` doğrulama örneği (`28.061` aktif asistan token'ı).
- **Ölçülen gerçek değerler (`edag07/astrotutor-domain-base-v1.0`, `step=0`):**
  - **`s2_step0_sft_eval_loss`:** **`1,9350`** (`eval_ppl = 6,9239`; token ort. CE çapraz doğrulama: `1,9109`).
  - **SFT toplam düşüş (`step=0 → 378`):** `1,9350 → 1,5857` (adım 50, **`-0,3493`** = toplam düşüşün **`%85,6`**'sı ilk
    50 adımda gerçekleşti!) → **`1,5270`** (adım 378, toplam düşüş **`-0,4080`**).
  - **`<|im_end|>` kök nedeninin nicel kanıtı:** SFT öncesi `S2`'nin 175 `<|im_end|>` bitiş token'ındaki ortalama NLL'si
    **`22,2791`** (`P(<|im_end|>) ≈ 2,1 × 10⁻¹⁰`!) olarak ölçüldü. Bu ölçüm, Deneme 1'de donuk `lm_head` ile modelin neden
    duramadığını ve Deneme 2'deki `trainable_token_indices` düzeltmesinin neden zorunlu olduğunu matematiksel olarak kanıtlar.
- **300-DPI Sunum ve Rapor Grafikleri (`scripts/20_generate_figures.py` → `reports/figures/`):**
  `cpt_loss_curve.png`, `sft_loss_curve.png` (`step=0 = 1,9350` dahil), `system_comparison_mmlu_ppl.png`,
  `blind_eval_s1_vs_s3.png`, `task_breakdown_s1_vs_s3.png` ve `s3_error_analysis.png` üretilip görsel olarak doğrulandı.

## 11.12.2026 — Final Teslimat Belgeleri ve HF `astrotutor-sdu` Organizasyonu Transferi

- **Private HF Organizasyonu (`astrotutor-sdu`):** Kişisel HF depolarında dış kullanıcıya `Read` erişimi tanımlanamadığı
  için danışman (`Asım Sinan Yüksel`) erişimi amacıyla ücretsiz `astrotutor-sdu` organizasyonu oluşturuldu ve iki final
  merge edilmiş model private olarak taşındı:
  - `https://huggingface.co/astrotutor-sdu/astrotutor-domain-base-v1.0` (`S2`, 3,20 GB, private)
  - `https://huggingface.co/astrotutor-sdu/astrotutor-domain-assistant-v1.0` (`S3`, 3,20 GB, private)
- **Final belgeleri ve canlı sunum defteri:** `EVAL_CARD.md`, 2 adet 8 bölümlü HF Model Card (`reports/model_cards/`),
  güncel `requirements.txt` (Final sabit sürümleri), güncel kök `README.md` ve canlı sunum demo defteri
  (`notebooks/09_final_demo_astrotutor.ipynb`, tek-tık HF Model Card yükleyici dahil) hazırlandı ve `astrotutor-sdu`
  bağlantılarıyla hizalandı; güvenlik taramasında `0` sır/token sızıntısı ve `0` büyük dosya doğrulandı.

## 11.12.2026 — Danışman Revizyonu Adım 1: 500 Soruluk `Evaluation Dataset v2.0` Kilitlendi (10 × 50, 0 Sızıntı)

- **Danışman geri bildirimi (Asım Sinan Yüksel):** (1) Değerlendirme setinin `10 × 50 = 500` soruya çıkarılması,
  (2) CPT etkisini izole etmek için `S0 + SFT` (`S4`) ablation eğitimi, (3) halüsinasyonu azaltmak için SFT'ye `150–200`
  İngilizce *"bilmiyorum / kaynakta yok"* örneği eklenmesi, (4) çıkarımda `repetition_penalty=1.1`, (5) private HF Space
  (Gradio) arayüzü.
- **Sıra kuralı (sızıntı güvencesi):** Yeni eğitimlerden **önce** `eval/eval_v2.0.jsonl` oluşturulup kilitlendi
  (`scripts/21_build_eval_v2.py` → `eval/eval_v2.0.jsonl`, izlenebilirlik: `eval/eval_v2_additions.jsonl`, rapor:
  `reports/eval_v2.0_report.md`).
- **Bileşim (`500` soru, `10 × 50` tam dengeli):**
  - Mevcut `eval/eval_v1.0.jsonl` (`EVAL_001..EVAL_200`): **200/200 birebir korundu**.
  - `corpus_test_v2` (`+268` yeni İngilizce soru): CPT ve SFT'de hiç kullanılmamış `data/final/test.jsonl` (`725` doküman,
    `713` kullanılmamış) içinden **268 birbirinden tamamen benzersiz** dokümandan (`wikipedia_en` 79, `nasa_science` 78,
    `nasa_apod` 76, `arxiv_astro_ph` 28, `openstax_astronomy_2e` 7) üretildi (`definition_explanation` +29,
    `leveled_explanation` +23, `mcq_generation` +24, `question_answering` +28, `comparison` +31, `cause_effect` +33,
    `summarization` +33, `step_by_step_problem_solving` +33 [tamamı Python ile doğrulandı], `classification` +34).
  - `elle_yazildi_v2` (`+32` yeni `out_of_scope_refusal` → toplam `50`): `8` saf alan dışı + `8` canlı/kişisel veri +
    `8` yeni yanlış öncül + `8` bilinemez astronomi ayrıntısı (*"bilmiyorum"* kalibrasyonu için).
  - **Seviye dengesi (`500` soru):** `beginner` 166, `intermediate` 165, `advanced` 169 (her görev türünde `16–17` / seviye).
- **15/15 Bitiş ve Sızıntı Ölçütü `[OK]`:** `0` birebir tekrar, `0` `instruction/train.jsonl` 8-gram sızıntısı,
  `0` `instruction/validation.jsonl` 8-gram sızıntısı, `0` `eval_v1.0` ve eval içi 8-gram tekrarı, `50/50` MCQ JSON geçerli,
  `0` Türkçe karakter, `0` görünmeyen metin atfı, `Qwen/Qwen3-1.7B` (`enable_thinking=False`) maks toplam `853 ≤ 1.024`
  token (`soru medyan=77 / maks=392`, `>1024: 0`).
- **SHA-256 Kilidi (`eval/eval_v2.0.jsonl`):** `4b730dcddb2712d534eeb8306430c56a4d5a569303d5e0d89f5253bfdbf2f4e7`.
- **Sıradaki adım (Eda onayıyla):** Adım 2 — `~170` İngilizce *"bilmiyorum / bu bilgiye sahip değilim"* örneği ile
  `Instruction Dataset v2.1` (`eval_v2.0.jsonl` ile `0` 8-gram örtüşmesi garantili). GitHub gönderimi yapılmadı.

## 12.12.2026 — Danışman Revizyonu Adım 2: `Instruction Dataset v2.1` Oluşturuldu (+170 Abstention Örneği, 12/12 `[OK]`)

- **Amaç (Danışman Asım Sinan Yüksel madde 3):** Halüsinasyonu düşürmek amacıyla mevcut İngilizce Instruction Dataset
  v2.0 dosyalarına (`data/final/instruction/{train,validation,test}.jsonl`) hiç dokunmadan, **170 yeni İngilizce**
  *"kaynakta cevabı olmayan / bilmiyorum / alan dışı / yanlış öncül"* örneği ekleyerek versiyonlu
  `data/final/instruction_v2.1/` kümesini oluşturmak (`scripts/22_build_instruction_v2_1.py` →
  `reports/instruction_v2.1_report.md`).
- **Yeni 170 örneğin 6 alt tür × 3 seviye tabakalı yapısı (`155 train + 15 validation`, `seed=42`; seviye `B=55, I=60, A=55`; val: `5 B + 5 I + 5 A`):**
  - `passage_not_mentioned`: **60** (`55` train, `5` val) — yalnız `data/final/train.jsonl` içinden **60 benzersiz**
    doküman (`0` val/test dokümanı), temiz `90–155` kelimelik pasaj + pasajda yer almayan somut soru → metne dayalı
    dürüst *"bilmiyorum / pasajda yok"* cevabı (RAG uyumluluğu).
  - `unmeasured_or_unknowable_astronomy`: **30** (`28` train, `2` val) — bilimin henüz ölçemediği/bilemediği
    astronomik sorular → uydurmadan dürüst ret.
  - `unprovided_paper_or_catalog_detail`: **25** (`23` train, `2` val) — bağlamda verilmeyen niş makale/katalog/kalibrasyon
    parametreleri → kapalı kitap halüsinasyonu önleme.
  - `pure_out_of_domain`: **20** (`18` train, `2` val) — saf alan dışı (5 yemek tarifi dahil: pankek, pizza, köri vb.,
    kod, tıp, hukuk, finans, spor).
  - `live_or_private_data`: **18** (`16` train, `2` val) — gerçek zamanlı/canlı veri ve kişisel hesap/sipariş sorguları.
  - `false_premise`: **17** (`15` train, `2` val) — ilk cümlede yanlış öncülü açıkça düzelten yeni astronomi soruları.
- **Birleştirilmiş küme boyutları ve ret dengesi:**
  - `data/final/instruction_v2.1/train.jsonl`: **3.166** örnek (`3.011` v2.0 + `155` yeni; `out_of_scope_refusal`:
    `157 → 312`, **`%9,85`** — aşırı ret riskini önleyen ~%10 hedef bandında!).
  - `data/final/instruction_v2.1/validation.jsonl`: **190** örnek (`175` v2.0 + `15` yeni; 6 alt türün tamamı temsil edilir).
- **12/12 Bitiş ve Sızıntı Ölçütü `[OK]`:** `0` şema hatası, `0` Türkçe karakter (`%100` İngilizce), `60/60` Grup A
  kaynağı yalnız corpus `train.jsonl` içinden (`0` val/test sızıntısı), kilitli 500 soruluk `eval/eval_v2.0.jsonl` ile
  **`0` birebir ve `0` 8-gram sızıntı**, mevcut `instruction v2.0` (`train+val`) ile **`0` birebir ve `0` 8-gram tekrar**
  *(ilk doğrulamada yakalanan 2 paylaşılan OpenStax/NASA pasaj cümlesi `INS_V21_016` ve `INS_V21_041` temiz biçimde
  yeniden yazılarak 0'a indirildi)*, yeni 170 kendi içinde `0` tekrar, `Qwen/Qwen3-1.7B` (`enable_thinking=False`) chat
  template uzunluğu yeni 170 medyan `174` / maks `475` ve tüm v2.1 (`3.356` örnek) maks **`934 ≤ 1.024`** token (`>1024: 0`).
- **SHA-256 Kilitleri:**
  - `data/final/instruction_v2.1/train.jsonl`: `198bd8b951e126a89e2941da109cfe99f642880b7b8d98c924cab17758851fd3`
  - `data/final/instruction_v2.1/validation.jsonl`: `7d106b1835abd02c91ebbd1e99e8cbe944ceee5daa1b98fe96db41369806a55c`
- **Sıradaki adım (Eda onayıyla):** Adım 3 — Birebir aynı `Instruction Dataset v2.1` ve birebir aynı SFT v2.1
  hiperparametreleriyle iki eğitim: **`S3 v1.1` (`S2 + SFT_v2.1`)** ve **`S4` (`S0 + SFT_v2.1`, CPT'siz ablation)**.
  GitHub gönderimi yapılmadı.

## 12.12.2026 — Danışman Revizyonu Adım 3: Kontrollü SFT v2.1 Eğitimleri ve Kalıcı Merge Tamamlandı (`S3 v1.1` & `S4` Ablation)

- **Defterler & donanım:** `notebooks/10a_sft_v2_1_S3_v1_1.ipynb` (`S3 v1.1`, `44,75 dk`) ve
  `notebooks/10b_sft_v2_1_S4_ablation.ipynb` (`S4`, `40,99 dk`), Kaggle Tesla T4 (tek GPU, `fp16`),
  **birebir aynı** `Instruction Dataset v2.1` (`3.166` train / `190` val; SHA-256 doğrulamalı), **birebir aynı**
  `LoRA r=16, alpha=32, all-linear + trainable_token_indices=[151644, 151645, 151667, 151668]` (`17.440.768`
  eğitilebilir parametre = `%1,0035`), `NoFusedSFTTrainer`, `batch=2, grad_accum=8 (eff_bs=16)`, `2` epoch (`396` adım),
  `lr=1e-4`, `cosine`, `seed=42`. **Tek değişken:** başlangıç modeli (`S2` [CPT'li] vs `S0` [CPT'siz]).
- **1) `S3 v1.1` (`S2 + SFT v2.1` → `astrotutor-sdu/astrotutor-domain-assistant-v1.1`, Private, `3,20 GB`) — `8/8 [OK]`:**
  - `step=0` eval_loss: **`1,9597`** (`eval_ppl = 7,0972`) → `50: 1,6093` → `100: 1,5786` → `150: 1,5593` →
    `200: 1,5514` → `250: 1,5496` → `300: 1,5466` → `350: 1,5453` → **`396: 1,5449`** (en iyi checkpoint;
    toplam düşüş **`-0,4148`**, `train_loss: 1,9372 → 1,5272`, `0` NaN).
  - 7 soruluk canlı test (`repetition_penalty=1.1`, `eval_v2.0` ile 0 örtüşme): **`7/7` `<|im_end|>` temiz durdu**
    (`refusal_passage` 52 tok ve `refusal_unknowable` 72 tok net reddetti).
  - Kalıcı merge: `base_im_end_norm = 0,3748 → merged = 0,4001`, `tied_diff = 0,0`, bağımsız PEFT'siz test **`2/2 [OK]`**.
- **2) `S4` Ablation (`S0` CPT'siz + `SFT v2.1` → `astrotutor-sdu/astrotutor-sft-only-v1.0`, Private, `3,20 GB`) — `7/8 [OK]`:**
  - `step=0` eval_loss: **`1,9690`** (`eval_ppl = 7,1638`) → `50: 1,6097` → `100: 1,5782` → `150: 1,5600` →
    `200: 1,5519` → `250: 1,5492` → `300: 1,5467` → `350: 1,5450` → **`396: 1,5446`** (en iyi checkpoint;
    toplam düşüş **`-0,4244`**, `train_loss: 1,9438 → 1,5289`, `0` NaN).
  - 7 soruluk canlı test (`repetition_penalty=1.1`): **`7/7` `<|im_end|>` temiz durdu** (`refusal_passage` 72 tok ve
    `refusal_unknowable` 86 tok net reddetti).
  - Kalıcı merge: `base_im_end_norm = 0,3748 → merged = 0,4007`, `tied_diff = 0,0`. Hücre 7'deki bağımsız 2 sorudan
    `refusal_cooking` sorusu Hücre 6'da `max_new_tokens=300` ile 204 token'da temiz dururken Hücre 7'deki `max_new_tokens=200`
    sınırına takıldığı için `standalone_merge_check_ok=false` raporlandı; merge ağırlıkları tamamen sağlıklıdır.
- **Ön bilimsel gözlem:** CPT uygulanmış `S2`, SFT öncesinde (`step=0`) `S0`'dan daha düşük doğrulama loss'uyla başladı
  (`1,9597` vs `1,9690`, `-0,0666` PPL); 2 epoch SFT sonunda iki modelin sohbet-biçimi ağırlıklı doğrulama loss'ları
  birbirine yakınsadı (`1,5449` vs `1,5446`). CPT'nin gerçek olgusal bilgi ve halüsinasyon katkısı Adım 4–5'te 500
  soruluk kör değerlendirme + 57-ders MMLU ile nesnel olarak ayrıştırılacak.
- **Sıradaki adım:** Adım 4 — `eval/eval_v2.0.jsonl` (500 soru) üzerinde `repetition_penalty=1.1` ile 4 sistemin
  (`S1`, `S3 v1.0`, `S3 v1.1`, `S4`) cevap üretimi + `S3 v1.1` ve `S4` tam 57-ders İngilizce MMLU (`MMLU_BATCH_SIZE=1`).
  GitHub gönderimi yapılmadı.

## 14.12.2026 — Danışman Revizyonu Adım 4: 4 Sistem × 500 Soru (`rep=1.1`) Cevap Üretimi ve `S3 v1.1` / `S4` MMLU Tamamlandı

- **Defterler & donanım:** `notebooks/11a_eval_v2_S3v1_1_and_S4.ipynb` ve `notebooks/11b_eval_v2_S3v1_0_and_S1.ipynb`,
  Kaggle Tesla T4 (tek GPU, `fp16`), tüm 4 sistemde birebir aynı üretim ayarları (`SYSTEM_MESSAGE`,
  `enable_thinking=False`, `do_sample=False`, `max_new_tokens=512`, **`repetition_penalty=1.1`**,
  `eos_token_id=151645`) ve birebir aynı 57-ders 5-shot MMLU cetveli (`lm-eval==0.4.13`, `MMLU_BATCH_SIZE=1`, `seed=42`).
  *(Not: `find_eval_v2` içindeki `"val" in p.name` filtresi `eval_v2.0.jsonl` adını atladığı için her iki defterde
  `"validation"` olarak düzeltildi.)*
- **İnternet kopmaları sonrası adli bütünlük denetimi (`0` bozulma):** 5 indirilen dosyanın tamamı
  (`eval/cevaplar_v2_{S1,S3_v1.0,S3_v1.1,S4}.jsonl`, `eval/sonuclar_v2_mmlu.json`) satır satır doğrulandı:
  her dosyada tam `500` benzersiz kayıt (`EVAL_001..EVAL_500` sıralı), `0` soru/görev/seviye uyuşmazlığı, `0` boş cevap,
  `0` `<think>` veya `<lemma>` sızıntısı, tüm satırlarda `repetition_penalty=1.1`, 3 AstroTutor modelinde `0` CJK
  karakteri (`S1`'de 5 cevapta Çince karakter), `sonuclar_v2_mmlu.json`'da her iki model için tam `57` ders / `14.042` soru.
- **500 Soruluk Üretim ve Biçim İstatistikleri (`eval/eval_v2.0.jsonl`, `repetition_penalty=1.1`):**
  - **`S3 v1.1` (`CPT + SFT v2.1`):** `500/500`, **`500/500 (%100,0)` `<|im_end|>` temiz durma (`hit_512=0`)**,
    medyan `144` tok, maks `492` tok, tekrar döngüsü (`6-gram ≥ 4`) `2`, **MCQ JSON `50/50 (%100,0)`**.
  - **`S4` (`CPT'siz + SFT v2.1` ablation):** `500/500`, `499/500 (%99,8)` temiz durma (`hit_512=1`), medyan `143` tok,
    tekrar döngüsü `0`, MCQ JSON `49/50 (%98,0)`.
  - **`S3 v1.0` (`CPT + SFT v2.0`):** `500/500`, `499/500 (%99,8)` temiz durma (`hit_512=1`), medyan `148` tok,
    tekrar döngüsü `1`, MCQ JSON `50/50` (`49/50` sıkı `options` şeması).
  - **`S1` (`Qwen/Qwen3-1.7B`):** `500/500`, `257/500 (%51,4)` temiz durma (`hit_512=243`), medyan `496,5` tok,
    tekrar döngüsü `9`, CJK sızıntısı `5`, sıkı `questions+options+answer` MCQ JSON `0/50` (`29/50` ham JSON; Adım 5'teki `question/questions+answer` şemasında `8/50`).
- **`repetition_penalty=1.1` doğrudan etkisi (`EVAL_001..200`, `rep=1.0 → 1.1`):**
  - `S3 v1.0`'da `<|im_end|>` temiz durma `183/200 (%91,5)` → **`199/200 (%99,5)`**, tekrar döngüsü (`6-gram ≥ 4`)
    **`20 → 1` (`-%95` azalma!)**. `S1`'de temiz durma `118/200 → 127/200`, tekrar döngüsü `11 → 6`.
- **Tam 57-Ders İngilizce MMLU Ablation Sonuçları (`5-shot`, `14.042` soru):**
  - **`S3 v1.1` (CPT + SFT v2.1):** Ağırlıklı **`%62,56`**, Makro `%64,88`, **MMLU Astronomy `%73,03`**
    (`STEM %61,08`, `Humanities %54,09`, `Social Sciences %72,70`, `Other %66,82`).
  - **`S4` (CPT'siz + SFT v2.1):** Ağırlıklı **`%62,63`**, Makro `%64,99`, **MMLU Astronomy `%72,37`**
    (`STEM %61,40`, `Humanities %53,99`, `Social Sciences %73,03`, `Other %66,69`).
  - **İlk MMLU Ablation Yorumu:** Genel MMLU'da `S3 v1.1` ve `S4` neredeyse eşit (`%62,56` vs `%62,63`, ikisi de
    `S1` `%60,30`'un `>+2,2` puan üstünde — sıfır catastrophic forgetting!); buna karşılık **MMLU Astronomy**'de
    CPT'siz `S4` ham `S0` seviyesinde (`%72,37`) kalırken, CPT uygulanan **`S3 v1.1` (`%73,03`, `+0,66` puan)** ve
    **`S3 v1.0` (`%74,34`, `+1,97` puan)** CPT'nin alan bilgisindeki doğrudan katkısını doğrulamaktadır.
- **Sıradaki adım:** Adım 5 — `scripts/23_prepare_scoring_v2.py` ile 2.000 cevaplık (`4 × 500`) tam kör puanlama
  tablosu (`eval/puanlama_v2.csv` + gizli `eval/anahtar_v2.csv`), kalibrasyon onayı, tam kör puanlama, eşli bootstrap
  ve `asiri_ret` (aşırı ret oranı) analizi. GitHub gönderimi yapılmadı.

## 17.12.2026 — Danışman Revizyonu Adım 5: 2.000 Satırlık Tam Kör Puanlama, 6 Sistemli Analiz ve Eşli Bootstrap Tamamlandı

- **Kör Puanlama Protokolü ve Denetim (`eval/puanlama_v2_dolu.csv`, `2.000 / 2.000`):**
  - `scripts/23_prepare_scoring_v2.py` ile `eval/puanlama_v2.csv` (`C0001..C2000`, rastgele karıştırılmış `seed=42`,
    `1.800` cevaplanabilir astronomi + `200` `out_of_scope_refusal`, `asiri_ret` sütunu ekli) ve gizli `eval/anahtar_v2.csv`
    üretildi.
  - İlk 25 kalibrasyon satırı (`C0001..C0025`) Eda'nın geri bildirimiyle hizalandı (`C0005`, `C0010`, `C0019`, `C0021`),
    kalan 1.975 satır 40 kör blokta puanlandı. Bloklar-arası adli denetimde yakalanan 5 ret tutarsızlığı (`C0058`, `C1970`,
    `C0653`, `C1455`, `C1345`) ve 1 özdeş-cevap eşleştirmesi (`C1504`) `anahtar_v2.csv` açılmadan düzeltildi; `0` şema hatası,
    `0` `dogruluk=5 & uydurma=evet` çelişkisi ve `0 / 1.800` gerçek `asiri_ret` doğrulandı (`reports/blind_review_v2_for_eda.md`).
  - Eda'nın açık onayıyla `eval/anahtar_v2.csv` kilidi açıldı ve `scripts/24_analyze_results_v2.py` ile tüm 6 sistem
    (`S0`, `S1`, `S2`, `S3 v1.0`, `S3 v1.1`, `S4`) + `1.000` tekrarlı eşli bootstrap (`seed=42`) hesaplandı
    (`eval/sonuclar_v2.json`, `reports/final_results_v2.md`, `reports/error_analysis_v2.md`, `reports/s3_v1_1_error_cases.json`).
- **6 Sistemli Ana Özet (`eval_v2.0.jsonl`, `500` soru, `repetition_penalty=1.1` | 57-Ders MMLU):**
  - **`S0` (`Qwen3-1.7B-Base`):** Alan PPL `9,3041`, Genel PPL `10,4401`, MMLU `%62,65`, MMLU Astro `%72,37`.
  - **`S2` (`Domain Base v1.0`, CPT):** Alan PPL **`8,7685`** (`-0,5356`), Genel PPL **`10,1922`** (`-0,2479`), MMLU **`%63,02`**, MMLU Astro `%73,68`.
  - **`S1` (`Qwen/Qwen3-1.7B`):** MMLU `%60,30`, MMLU Astro `%70,39` | `450` cevap. Doğruluk **`2,958`**, Kapsam **`3,100`**, Uydurma **`%55,33`**, Aşırı Ret `%0,00` | `50` Ret `dogru_ret` `%30,0` | `500` Doğruluk **`2,876`**, Uydurma **`%57,20`** | EOS `%51,4` (`257/500`), MCQ JSON `8/50`.
  - **`S3 v1.0` (`CPT + SFT v2.0`):** MMLU `%62,89`, MMLU Astro **`%74,34`** | `450` cevap. Doğruluk `2,416`, Kapsam `2,909`, Uydurma `%73,11`, Aşırı Ret `%0,00` | `50` Ret `dogru_ret` `%58,0` | `500` Doğruluk `2,472`, Uydurma `%69,20` | EOS `%99,8` (`499/500`), MCQ JSON **`50/50`**.
  - **`S3 v1.1` (`CPT + SFT v2.1`):** MMLU `%62,56`, MMLU Astro `%73,03` | `450` cevap. Doğruluk `2,442`, Kapsam `2,889`, Uydurma `%71,33`, Aşırı Ret **`%0,00`** | `50` Ret `dogru_ret` **`%78,0`** (`pure_out_of_domain` `12/13=%92,3`, `live_or_private` `12/12=%100`, `unknowable` `8/8=%100`, `false_premise` `7/17=%41,2`) | `500` Doğruluk `2,524`, Uydurma `%68,20` | EOS **`%100,0` (`500/500`)**, MCQ JSON **`50/50`**.
  - **`S4` (`CPT'siz + SFT v2.1` Ablation):** MMLU `%62,63`, MMLU Astro `%72,37` | `450` cevap. Doğruluk `2,471`, Kapsam `2,904`, Uydurma `%71,11`, Aşırı Ret **`%0,00`** | `50` Ret `dogru_ret` **`%80,0`** | `500` Doğruluk `2,578`, Uydurma `%67,80` | EOS `%99,8` (`499/500`), MCQ JSON `49/50`.
- **Başlıca Eşli Bootstrap (`1.000` tekrar, `seed=42`) Bulguları:**
  1. **Saf `+170` Abstention Etkisi (`S3 v1.1` vs `S3 v1.0`):** 50 soruluk `dogru_ret` **`%58,0 → %78,0` (`+20,0` puan, %95 GA `[+6,0, +34,0]`, `p = 0,0060 *`)** ile istatistiksel olarak anlamlı biçimde sıçradı; **`%0,00` aşırı ret** (`0/450`) ile sıfır yan etki!
  2. **Saf CPT Ablation (`S3 v1.1` vs `S4`):** Çoktan seçmeli MMLU Astronomy'de CPT pozitif sinyal verdi (`%73,03` vs `%72,37`, `+0,66` puan; `S2` `%73,68`, `S3 v1.0` `%74,34`; Domain PPL `-0,5356`). Buna karşılık `500` soruluk açık uçlu değerlendirmede `S3 v1.1` ve `S4` arasında istatistiksel olarak anlamlı fark çıkmadı (`450` Doğruluk `2,442 vs 2,471`, `diff=-0,029`, %95 GA `[-0,113, +0,053]`, `p = 0,5300 ns`; Uydurma `%71,33 vs %71,11`, `p = 0,9840 ns`; Ret `%78,0 vs %80,0`, `p = 0,8220 ns`). Dolayısıyla biçim, temiz durma ve kapsam reddi kazanımlarının ana kaynağı **SFT**'dir; `13,55M`-token `r=32` LoRA CPT açık uçlu doğrulukta tek başına anlamlı fark oluşturacak ölçeğin altındadır.
  3. **`S3 v1.1` vs `S1` (`Qwen/Qwen3-1.7B`):** `S3 v1.1`, kapsam reddinde (`%78,0 vs %30,0`, `+48,0` puan, `p < 0,001 *`), temiz durmada (`%100,0 vs %51,4`, `+48,6` puan, `p < 0,001 *`), MCQ JSON'da (`50/50 vs 8/50`) ve MMLU'da (`%62,56 vs %60,30`; Astro `%73,03 vs %70,39`) açık ara öndedir; buna karşılık `rep=1.1` altında `450` cevaplanabilir açık uçlu doğrulukta `S1` öne geçmiştir (`2,958 vs 2,442`, `p < 0,001 *`).
  4. **Kritik `repetition_penalty=1.0 vs 1.1` Ödünleşimi (`EVAL_001..200`):** Aynı `S3 v1.0` modelinde `rep=1.0 → 1.1` geçişi tekrar döngülerini `20 → 1 (-%95)` düşürüp EOS durmasını `%91,5 → %99,5` (`p < 0,001 *`) yükseltirken, `182` cevaplanabilir soruda doğruluğu **`3,187 → 2,511` (`-0,676`, %95 GA `[-0,863, -0,483]`, `p < 0,001 *`)** düşürmüş ve uydurmayı `%47,25 → %71,43` (`+24,18` puan) artırmıştır. Aynı sorularda `S1` sabit kalmıştır (`3,022 → 3,038`, `p = 0,8420 ns`), bu da etkinin puanlama sapması değil, `RepetitionPenaltyLogitsProcessor`'ın prompt/pasaj token'larını da cezalandırarak yumuşak logitli LoRA-SFT modellerinde olgusal kaymaya yol açması olduğunu kanıtlar.
- **Sıradaki adım (Eda onayıyla):** Adım 6 — Güncellenmiş 300-DPI grafikler, `EVAL_CARD.md` (körlük sınırı notuyla birlikte), `INSTRUCTION_CARD.md` (v2.1), `README.md`, 2 yeni HF Model Card (`S3 v1.1` ve `S4`), private Gradio **Hugging Face Space** (`space/app.py`, `repetition_penalty` ayarlı, varsayılan `1.05`) ve en son Eda'nın açık onayıyla GitHub gönderimi. GitHub gönderimi yapılmadı.

## 17.12.2026 — Revizyon Adım 6: 300-DPI Grafikler, Kart/README Güncellemeleri, 2 Yeni Model Card ve Gradio HF Space Hazırlandı

- **5 Yeni 300-DPI Rapor/Sunum Grafiği (`scripts/25_generate_figures_v2.py` → `reports/figures/`):**
  - `v2_six_system_mmlu_and_eval.png` (6 sistem 57-ders MMLU + 4 sistem davranış kontrol metrikleri)
  - `v2_refusal_4subtypes.png` (50 ret sorusunun 4 alt türe kırılımı + sıfır aşırı ret)
  - `v2_sft_ablation_loss_curve.png` (`S3 v1.1` vs `S4` SFT v2.1 doğrulama loss + eşli bootstrap %95 GA)
  - `v2_task_breakdown_10x50.png` (10 görev türü × 50 soru doğruluk ve uydurma kırılımı)
  - `v2_rep_penalty_tradeoff.png` (`EVAL_001..200` üzerinde `repetition_penalty=1.0 vs 1.1` ödünleşimi)
  - Tüm 5 PNG görsel olarak denetlendi (`0` metin taşması / çakışma).
- **Belge ve Kart Güncellemeleri:**
  - `EVAL_CARD.md`: `Evaluation Dataset v2.0` (`500` soru, `10 × 50`, `2.000` kör satır, `asiri_ret` metriği ve üslup kaynaklı `S1` körlük sınırı notu) eklendi.
  - `INSTRUCTION_CARD.md`: `Instruction Dataset v2.1` (`+170` abstention, `3.166` train / `190` val, `%9,85` ret, SHA-256 kilitleri) eklendi.
  - `README.md`: 6 sistemli nihai tablo, 4 private HF modeli + Model Card bağlantıları, private Gradio Space bölümü ve 5 yeni v2.0 grafiğiyle güncellendi.
  - 2 yeni Hugging Face Model Card hazırlandı: `reports/model_cards/domain_assistant_v1.1_README.md` (`S3 v1.1`) ve `reports/model_cards/sft_only_v1.0_README.md` (`S4`).
- **Gradio Hugging Face Space (`space/` — `edag07/astrotutor-demo`, Public, ZeroGPU Free → Private `S3 v1.1`):**
  - `space/app.py`, `space/requirements.txt`, `space/README.md` (`sdk_version: 5.49.1`, `colorTo: blue`, `transformers>=5.0.0`, `huggingface_hub>=0.33.5,<2.0.0`, `@spaces.GPU(duration=60)` + yerel fallback, import anında sıfır CUDA çağrısı, `TextIteratorStreamer` akışlı üretim, `enable_thinking=False`, `<|im_end|>` durma, varsayılan `repetition_penalty=1.05` [`1.00–1.20` ayarlanabilir], 6 hazır örnek soru, `HF_TOKEN` yalnız Space Secret'tan okunur, `py_compile` ile doğrulandı).
- **Tamamlanan HF yüklemeleri ve kalan son adım:** 2 yeni Model Card (`astrotutor-sdu/astrotutor-domain-assistant-v1.1` ve `astrotutor-sdu/astrotutor-sft-only-v1.0`) HF'ye `README.md` olarak yüklendi; `edag07/astrotutor-demo` Space'i açılıp `HF_TOKEN` (Read) eklendi. Güncel 3 `space/` dosyası yüklenip canlı test edildikten sonra Eda'nın onayıyla GitHub'a (`origin/main`) gönderilecek. GitHub gönderimi yapılmadı.
