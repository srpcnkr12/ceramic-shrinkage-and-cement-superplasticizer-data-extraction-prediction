# FitTakip – iPhone uygulaması

Kendi beslenme ve antrenman takibin için kişisel bir iPhone uygulaması. Siyah zemin üzerine açık yeşil tema, alt menüden 7 sayfa:

| Sayfa | Ne yapar |
|---|---|
| **Özet** | Kalori halkası (alınan / limit), kalan-yakılan-net kalori, makro pasta grafiği, protein-karbonhidrat-yağ-lif çubukları, limit aşım uyarıları |
| **Yemek** | Kahvaltı / öğle / akşam / ara öğün günlüğü, besin veritabanı (senin yediklerin hazır), gram ya da porsiyonla ekleme, “dünü kopyala”, besin ekleme/düzenleme |
| **Su** | Hızlı ekleme butonları, günlük en fazla 10 L, hedef çizgili şişe, 7 günlük grafik |
| **Kardiyo** | Tür + dakika + kalori girişi, kilona göre kalori tahmini, 7 günlük grafik |
| **Esneme** | Boyun ağırlıklı tüm vücut rutini (18 hareket, ~14 dk), sayaçlı rehber, 12:00 ve 00:00 seansları, seri sayacı |
| **İlaç** | Günlük ilaç ve vitamin listesi; zamanına göre gruplu, dokunarak tik at. Hassas mideye göre vitamin saatleri ve açıklamaları |
| **Kilo** | Tartım girişi, değişim grafiği (30 gün / 3 ay / 1 yıl / tümü), artış-azalış tablosu, hedef kilo |

**Gerçek iPhone bildirimleri** (uygulama kapalıyken de gelir):

- Esneme: 12:00 ve 00:00
- Öğün kontrolü: kahvaltı 12:30, öğle 16:30, akşam 21:30. O öğünü logladıysan bildirim gelmez.
- Su: 11:00 – 23:00 arası 3 saatte bir. Su hedefinin gerisindeysen gelir, yetiştiysen gelmez.
- İlaç & vitamin: her saat dilimi için, işaretlemediysen gelir
- Kilo ve kardiyo hatırlatıcıları (isteğe bağlı, varsayılan kapalı)
- Uygulama imzasının bitmesine 1 gün kala hatırlatma (aşağıya bak)

Bütün saatler ve limitler **sağ üstteki dişli > Ayarlar** bölümünden değiştirilebilir.

---

## Mac'te yapılacaklar (bir kerelik kurulum, ~20 dk)

### 1. Gerekli programlar

1. **Xcode**: App Store'dan ücretsiz indir (büyük bir indirme). Bir kez aç, lisansı kabul et ve iOS bileşenini yüklemesine izin ver.
2. **Node.js 24 (LTS)**: <https://nodejs.org> adresinden macOS yükleyicisini indirip kur. Capacitor 9, Node 24 veya üstünü ister.
   Terminal'de kontrol et: `node -v` → `v24.x` ya da daha yeni bir sürüm görmelisin.

### 2. Projeyi Mac'e çek

Terminal'i aç:

```bash
git clone https://github.com/srpcnkr12/ceramic-shrinkage-and-cement-superplasticizer-data-extraction-prediction.git
cd ceramic-shrinkage-and-cement-superplasticizer-data-extraction-prediction
git checkout claude/gallant-fermat-7px07e
cd fittakip
npm install
npm run ios
```

`npm run ios` web dosyalarını hazırlar, iOS projesine kopyalar ve Xcode'u açar. Xcode ilk açılışta paketleri indirir (sol altta “Resolving packages”). Bitmesini bekle.

### 3. Ücretsiz Apple ID ile imzala (99 $ ödemeden)

1. Xcode menüsü **Xcode > Settings > Accounts > “+” > Apple ID** ile normal Apple ID'nle giriş yap.
2. Sol tarafta mavi **App** projesine, ortada **TARGETS > App**'e tıkla, **Signing & Capabilities** sekmesine geç.
3. **Automatically manage signing** işaretli kalsın. **Team** listesinden **Adın (Personal Team)** seçeneğini seç.
4. “Failed to register bundle identifier” hatası çıkarsa **Bundle Identifier** alanını benzersiz bir şeyle değiştir, örneğin `app.fittakip.seninadin`.

### 4. iPhone'a yükle

1. iPhone'u kabloyla Mac'e bağla, telefonda **Bu bilgisayara güven** de.
2. iPhone'da **Ayarlar > Gizlilik ve Güvenlik > Geliştirici Modu**'nu aç. Telefon yeniden başlar, sonra “Aç” de.
   (Bu seçenek, telefon Xcode'a bir kez bağlandıktan sonra görünür.)
3. Xcode'un üst çubuğunda hedef cihaz olarak **kendi iPhone'unu** seç ve **▶ (Run)** düğmesine bas.
4. İlk açılışta “Güvenilmeyen geliştirici” uyarısı çıkarsa iPhone'da **Ayarlar > Genel > VPN ve Cihaz Yönetimi > Apple ID'n > Güven** yolunu izle ve uygulamayı tekrar aç.
5. Uygulama bildirim izni sorduğunda **İzin Ver** de. Kontrol etmek için **Ayarlar > Test bildirimi**'ne bas ve uygulamayı arka plana al. 5 saniye içinde bildirim gelmeli.

### 5. Kablosuz yükleme (önerilir)

Xcode'da **Window > Devices and Simulators**'ı aç, iPhone'unu seç ve **Connect via network** kutusunu işaretle. Bundan sonra Mac ile iPhone aynı Wi‑Fi'deyken kablo gerekmez.

---

## Ücretsiz hesap kısıtı: 7 günde bir yenileme

Ücretli geliştirici hesabı olmadan Apple, kendi yüklediğin uygulamanın imzasını **7 gün** geçerli tutar. Süre dolunca uygulama açılmaz ama **verilerin silinmez**. Yenilemek 1 dakika sürer:

```bash
cd ceramic-shrinkage-and-cement-superplasticizer-data-extraction-prediction/fittakip
npm run ios        # sonra Xcode'da ▶ Run
```

- Uygulamayı silme. Üstüne yüklemek verileri korur.
- Uygulama, imzanın bitmesine 1 gün kala sana bildirim atar. Kalan gün sayısı **Ayarlar > Uygulama imzası** bölümünde yazar.
- Xcode'da ▶ düğmesine `npm run ios` çalıştırmadan doğrudan bastıysan sayacı **“Bugün Xcode'dan yeniden yükledim”** düğmesiyle sıfırla.

**Otomatik yenileme istersen:** [SideStore](https://sidestore.io) ya da [AltStore](https://altstore.io) da aynı ücretsiz Apple ID'yi kullanır. Uygulamayı Wi‑Fi üzerinden arka planda kendileri yeniler. Kurulumları biraz daha uğraştırıcı. Xcode yöntemi en sorunsuz olanı.

Ücretsiz hesapta aynı anda en fazla 3 kendi uygulamanı yükleyebilirsin. Bu uygulama yalnızca **yerel bildirim** kullandığı için ücretli “Push Notifications” özelliğine ihtiyaç duymaz.

---

## Verilerin

- Tüm kayıtlar yalnızca telefonunda, uygulamanın kendi klasöründe saklanır. İnternet gerekmez.
- **Ayarlar > Yedekle** düğmesi bir JSON yedeği oluşturur. Yedeği **Dosyalar > iPhone'umda > FitTakip** altında bulursun.
- **Yedeği geri yükle** ile bu dosyayı (ya da başka bir cihazdan aldığın yedeği) geri alabilirsin.

## İlaç ve vitamin düzeni (varsayılan)

| Saat | Ne zaman | Ne |
|---|---|---|
| 11:30 | Uyanınca, aç karnına | Çiğneme tableti |
| 12:30 | Kahvaltı sonrası | Bağırsak hapı |
| 16:30 | Öğle yemeğiyle | D3K2 damla, C vitamini |
| 21:30 | Akşam yemeği sonrası | Bağırsak hapı, Magnezyum malat |
| 23:45 | Yatmadan önce | Çiğneme tableti |

İlaç saatleri sana söylendiği gibi duruyor. Vitaminler ise hassas mide için yemeklere dağıtıldı ve çiğneme tabletinden en az ~2 saat uzak tutuldu. Saatler varsayılan; **İlaç > Düzenle**'den kendi öğün saatlerine göre değiştir. Gece 05:00'e kadar işaretlenenler bir önceki güne sayılır. Bu bilgiler genel öneridir, doktor ya da eczacı tavsiyesinin yerini tutmaz.

## Besin veritabanı

Hazır gelen besinler (değerler 100 g içindir; her ürünün değeri nereden aldığım ürün ekranında **Kaynak** olarak yazar):

- **Etiketten:** Harras basmati (topluluk veritabanı), Migros yağsız süt, Ezine peyniri, Cumhuriyet fermente sucuk, Dardanel light ton (suda), Tat ketçap, Tat mayonez, Heinz hardal, Heinz sarımsaklı mayonez, Proteinocean / Bahs / Züber protein barlar
- **Etiketi bulunamadı, tahmini:** Migros yağsız yoğurt, Harras süzme peynir (Pınar değerleri), Namet kuzu şiş, Sek kuark, Proteinocean ve HiQ whey
- **Genel değerler:** tavuk göğsü, %7 kıyma, yulaf, yumurta, zeytinyağı, tereyağı, sebze-meyveler, makarna, salçalar, turşu, yoğurt

> Tahmini olanları ve paketin farklıysa diğerlerini düzelt. **Yemek > Besinler** sekmesinde ürüne dokunup ambalaj etiketindeki değerleri gir. Kendi porsiyonlarını da ekleyebilirsin, örneğin “1 ölçek = 32 g”.

Varsayılan besinler ve esneme rutini `www/js/foods.js` dosyasında, varsayılan ilaç listesi `www/js/app.js` içindeki `DEFAULTS` bölümünde.

## Bilgisayarda tarayıcıda denemek

```bash
cd fittakip
npm run serve      # http://localhost:8080
```

Tarayıcı sürümünde bildirimler yalnızca sayfa açıkken çalışır. Gerçek bildirimler için iPhone uygulamasını kullan.

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| `The Capacitor CLI requires NodeJS >=24` | nodejs.org'dan Node 24 LTS'i kur, Terminal'i kapatıp yeniden aç |
| Xcode'da “Missing package product” / paket hataları | **File > Packages > Reset Package Caches**, ardından Terminal'de `npm run sync` |
| “Failed to register bundle identifier” | Signing ekranında Bundle Identifier'ı benzersiz bir adla değiştir |
| “Untrusted Developer” | iPhone: Ayarlar > Genel > VPN ve Cihaz Yönetimi > Güven |
| Telefon Xcode listesinde yok | Kabloyla bağla, kilidi aç, “Güven” de, Geliştirici Modu'nu aç |
| Bildirim gelmiyor | iPhone Ayarlar > FitTakip > Bildirimler açık mı? Odak / Rahatsız Etme modu kapalı mı? Uygulamayı bir kez aç; bildirimler her açılışta 5 gün ileriye planlanır |
| Uygulama açılmıyor (7 gün doldu) | `npm run ios` ve ▶ Run. Verilerin yerinde kalır |

## Proje yapısı

```
fittakip/
├─ www/                 # Uygulamanın kendisi (HTML/CSS/JS, framework yok)
│  ├─ index.html
│  ├─ css/styles.css
│  ├─ js/app.js         # Tüm ekranlar, grafikler, bildirim planlayıcı
│  ├─ js/foods.js       # Besin veritabanı + esneme rutini
│  └─ fonts/, icons/
├─ ios/                 # Capacitor Xcode projesi (Swift Package Manager)
├─ capacitor.config.json
├─ scripts/build.mjs    # www'yi hazırlar (font + derleme damgası)
└─ package.json         # npm run ios / sync / serve
```
