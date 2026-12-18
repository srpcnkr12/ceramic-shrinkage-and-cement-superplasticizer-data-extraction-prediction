/*
 * FitTakip – varsayılan besin veritabanı
 * Değerler 100 g başınadır (kcal, protein p, karbonhidrat c, yağ f, lif fib).
 * Markalı ürünlerin değerleri yaklaşıktır: uygulamada "Besinler" sekmesinden
 * ambalaj etiketine göre düzenleyebilirsin.
 * units: hızlı porsiyon seçenekleri (ad + gram).
 */
window.FT_DEFAULT_FOODS = [
  // --- Karbonhidrat ---
  { id: 'basmati-cig', name: 'Basmati pirinç (çiğ)', cat: 'Karbonhidrat', kcal: 355, p: 7.5, c: 78, f: 0.9, fib: 1.3,
    units: [{ n: 'Yarım su bardağı', g: 90 }, { n: '1 su bardağı', g: 180 }] },
  { id: 'basmati-pismis', name: 'Basmati pirinç (pişmiş)', cat: 'Karbonhidrat', kcal: 130, p: 2.7, c: 28, f: 0.3, fib: 0.4,
    units: [{ n: '1 yemek kaşığı', g: 20 }, { n: '1 kase', g: 150 }, { n: '1 tabak', g: 250 }] },
  { id: 'yulaf', name: 'Yulaf ezmesi', cat: 'Karbonhidrat', kcal: 372, p: 13.5, c: 59, f: 7, fib: 10,
    units: [{ n: '1 yemek kaşığı', g: 10 }, { n: 'Yarım su bardağı', g: 40 }, { n: '1 su bardağı', g: 80 }] },
  { id: 'makarna-cig', name: 'Makarna (çiğ)', cat: 'Karbonhidrat', kcal: 371, p: 13, c: 75, f: 1.5, fib: 3.2,
    units: [{ n: '1 porsiyon', g: 100 }, { n: 'Yarım paket', g: 250 }] },
  { id: 'makarna-pismis', name: 'Makarna (pişmiş)', cat: 'Karbonhidrat', kcal: 158, p: 5.8, c: 31, f: 0.9, fib: 1.8,
    units: [{ n: '1 kase', g: 150 }, { n: '1 tabak', g: 250 }] },

  // --- Protein ---
  { id: 'kiyma-7', name: 'Kıyma %7 yağlı (çiğ)', cat: 'Protein', kcal: 152, p: 21, c: 0, f: 7, fib: 0,
    units: [{ n: '250 g paket', g: 250 }, { n: '500 g paket', g: 500 }] },
  { id: 'tavuk-gogus-cig', name: 'Tavuk göğsü (çiğ)', cat: 'Protein', kcal: 120, p: 22.5, c: 0, f: 2.6, fib: 0,
    units: [{ n: '1 adet fileto', g: 180 }] },
  { id: 'tavuk-gogus-pismis', name: 'Tavuk göğsü (ızgara/pişmiş)', cat: 'Protein', kcal: 165, p: 31, c: 0, f: 3.6, fib: 0,
    units: [{ n: '1 porsiyon', g: 150 }] },
  { id: 'kuzu-sis-namet', name: 'Kuzu şiş', brand: 'Namet', cat: 'Protein', kcal: 195, p: 18, c: 1, f: 13.5, fib: 0,
    units: [{ n: '1 porsiyon', g: 150 }] },
  { id: 'yumurta', name: 'Yumurta (bütün)', cat: 'Protein', kcal: 143, p: 12.6, c: 0.7, f: 9.5, fib: 0,
    units: [{ n: '1 adet orta boy', g: 50 }, { n: '1 adet büyük boy', g: 60 }] },
  { id: 'yumurta-beyazi', name: 'Yumurta beyazı', cat: 'Protein', kcal: 52, p: 10.9, c: 0.7, f: 0.2, fib: 0,
    units: [{ n: '1 adet', g: 33 }] },

  // --- Takviye ---
  { id: 'whey-proteinocean', name: 'Whey protein tozu', brand: 'Proteinocean', cat: 'Takviye', kcal: 390, p: 76, c: 7, f: 6, fib: 0,
    units: [{ n: '1 ölçek', g: 30 }] },
  { id: 'whey-hiq', name: 'Whey protein tozu', brand: 'HiQ Nutrition', cat: 'Takviye', kcal: 385, p: 75, c: 8, f: 5.5, fib: 0,
    units: [{ n: '1 ölçek', g: 30 }] },

  // --- Süt ürünleri ---
  { id: 'sek-kuark', name: 'Kuark protein', brand: 'Sek', cat: 'Süt ürünü', kcal: 62, p: 11, c: 3.8, f: 0.2, fib: 0,
    units: [{ n: '1 yemek kaşığı', g: 25 }, { n: '1 kase', g: 200 }] },
  { id: 'yogurt-tam', name: 'Yoğurt (tam yağlı)', cat: 'Süt ürünü', kcal: 61, p: 3.5, c: 4.7, f: 3.3, fib: 0,
    units: [{ n: '1 yemek kaşığı', g: 20 }, { n: '1 kase', g: 200 }] },
  { id: 'yogurt-light', name: 'Yoğurt (yarım yağlı)', cat: 'Süt ürünü', kcal: 49, p: 3.9, c: 5, f: 1.5, fib: 0,
    units: [{ n: '1 yemek kaşığı', g: 20 }, { n: '1 kase', g: 200 }] },

  // --- Yağ ---
  { id: 'zeytinyagi', name: 'Zeytinyağı', cat: 'Yağ', kcal: 884, p: 0, c: 0, f: 100, fib: 0,
    units: [{ n: '1 çay kaşığı', g: 4.5 }, { n: '1 tatlı kaşığı', g: 7 }, { n: '1 yemek kaşığı', g: 13.5 }] },
  { id: 'tereyagi', name: 'Tereyağı', cat: 'Yağ', kcal: 717, p: 0.9, c: 0.1, f: 81, fib: 0,
    units: [{ n: '1 çay kaşığı', g: 3 }, { n: '1 tatlı kaşığı', g: 5 }, { n: '1 yemek kaşığı', g: 14 }] },

  // --- Sebze & meyve ---
  { id: 'brokoli', name: 'Brokoli', cat: 'Sebze & meyve', kcal: 34, p: 2.8, c: 6.6, f: 0.4, fib: 2.6,
    units: [{ n: '1 kase', g: 90 }, { n: '1 porsiyon', g: 150 }] },
  { id: 'havuc', name: 'Havuç', cat: 'Sebze & meyve', kcal: 41, p: 0.9, c: 9.6, f: 0.2, fib: 2.8,
    units: [{ n: '1 orta boy', g: 60 }] },
  { id: 'domates', name: 'Domates', cat: 'Sebze & meyve', kcal: 18, p: 0.9, c: 3.9, f: 0.2, fib: 1.2,
    units: [{ n: '1 orta boy', g: 120 }, { n: '1 dilim', g: 20 }] },
  { id: 'yesillik', name: 'Yeşillikler (marul, roka, maydanoz)', cat: 'Sebze & meyve', kcal: 20, p: 1.8, c: 3.3, f: 0.3, fib: 2,
    units: [{ n: '1 avuç', g: 30 }, { n: '1 kase', g: 80 }] },
  { id: 'blueberry', name: 'Yaban mersini (donmuş)', cat: 'Sebze & meyve', kcal: 51, p: 0.4, c: 12.2, f: 0.6, fib: 2.7,
    units: [{ n: '1 avuç', g: 50 }, { n: '1 kase', g: 140 }] },
  { id: 'cilek', name: 'Çilek (donmuş)', cat: 'Sebze & meyve', kcal: 35, p: 0.4, c: 9.1, f: 0.1, fib: 2.1,
    units: [{ n: '1 avuç', g: 60 }, { n: '1 kase', g: 150 }] },

  // --- Sos & diğer ---
  { id: 'domates-sosu', name: 'Domates sosu', cat: 'Sos & diğer', kcal: 38, p: 1.6, c: 6.5, f: 0.5, fib: 1.5,
    units: [{ n: '1 yemek kaşığı', g: 15 }, { n: 'Yarım su bardağı', g: 100 }] },
  { id: 'domates-salcasi', name: 'Domates salçası', cat: 'Sos & diğer', kcal: 82, p: 4.3, c: 18.9, f: 0.5, fib: 4.1,
    units: [{ n: '1 tatlı kaşığı', g: 8 }, { n: '1 yemek kaşığı', g: 16 }] },
  { id: 'biber-salcasi', name: 'Biber salçası', cat: 'Sos & diğer', kcal: 75, p: 3, c: 13.5, f: 1, fib: 3,
    units: [{ n: '1 tatlı kaşığı', g: 8 }, { n: '1 yemek kaşığı', g: 16 }] },
  { id: 'tursu', name: 'Turşu (karışık)', cat: 'Sos & diğer', kcal: 15, p: 0.6, c: 2.5, f: 0.2, fib: 1.2,
    units: [{ n: '1 adet salatalık', g: 35 }, { n: '1 kase', g: 100 }] }
];

window.FT_CATEGORIES = ['Protein', 'Karbonhidrat', 'Süt ürünü', 'Takviye', 'Sebze & meyve', 'Yağ', 'Sos & diğer'];

/*
 * Esneme rutini – tüm vücut, boyun ağırlıklı (~12 dk)
 * sec: süre (saniye). sides: true ise süre her taraf için ayrı, ortada taraf değiştirilir.
 */
window.FT_STRETCHES = [
  { id: 'chin-tuck', name: 'Çene içe çekme', area: 'Boyun', sec: 40,
    how: 'Dik otur, omuzlar gevşek. Çeneni yere paralel tutarak başını geriye kaydır (çift çene yap), 3 sn tut, bırak. Yavaşça tekrarla.' },
  { id: 'neck-side', name: 'Boyun yana eğme', area: 'Boyun', sec: 30, sides: true,
    how: 'Sağ kulağını sağ omzuna doğru indir. İstersen sağ elinle başının üstüne çok hafif ağırlık ver; sol omzu aşağı bastır.' },
  { id: 'neck-rot', name: 'Boyun çevirme', area: 'Boyun', sec: 25, sides: true,
    how: 'Çeneni yatay tutarak başını yavaşça omzunun üstünden bakacak kadar çevir. Ağrı sınırına gitmeden tut, nefes al-ver.' },
  { id: 'levator', name: 'Levator scapula esnetmesi', area: 'Boyun', sec: 30, sides: true,
    how: 'Burnunu koltuk altına doğru çevir ve başını 45° aşağı eğ. Aynı taraftaki elinle başını hafifçe aşağı yönlendir; diğer elinle sandalyeyi tut.' },
  { id: 'neck-flex', name: 'Boyun öne esnetme', area: 'Boyun', sec: 30,
    how: 'Ellerini başının arkasında kenetle, çeneni göğsüne doğru yavaşça indir. Dirseklerin ağırlığı yeterli, bastırma.' },
  { id: 'scm', name: 'Boyun ön-yan açma', area: 'Boyun', sec: 20, sides: true,
    how: 'Elini köprücük kemiğinin üstüne koy, cildi hafifçe aşağı sabitle. Başını karşı tarafa çevirip hafifçe yukarı bak.' },
  { id: 'shoulder-roll', name: 'Omuz çevirme', area: 'Omuz', sec: 30,
    how: 'Omuzlarını kulaklarına kaldır, geriye ve aşağıya doğru büyük daireler çiz. Kürek kemiklerini sıkıştırarak bitir.' },
  { id: 'doorway', name: 'Kapı aralığında göğüs açma', area: 'Göğüs', sec: 40,
    how: 'Ön kollarını kapı pervazına 90° açıyla yasla, bir adım öne çık. Göğsün ve omuz önünde gerilme hissedilmeli.' },
  { id: 'cross-arm', name: 'Kolu çapraz çekme', area: 'Omuz', sec: 25, sides: true,
    how: 'Bir kolunu göğsün önünden karşı tarafa uzat, diğer kolunla dirsek üstünden kendine çek. Omzunu düşük tut.' },
  { id: 'triceps', name: 'Triceps esnetme', area: 'Kol', sec: 25, sides: true,
    how: 'Kolunu başının arkasına kaldırıp dirseği bük; diğer elinle dirseği hafifçe arkaya ve aşağı it.' },
  { id: 'cat-cow', name: 'Kedi – inek', area: 'Sırt', sec: 45,
    how: 'Dört ayak pozisyonunda nefes alırken beli çukurlaştırıp yukarı bak, verirken sırtı yuvarlayıp çeneni göğse getir. Akıcı tekrar et.' },
  { id: 'child', name: 'Çocuk pozu', area: 'Sırt', sec: 45,
    how: 'Dizlerinin üstüne otur, kollarını önde uzatıp alnını yere bırak. Nefesini sırtına doğru gönder, boynu tamamen gevşet.' },
  { id: 'thread-needle', name: 'İğneye iplik geçirme', area: 'Sırt', sec: 25, sides: true,
    how: 'Dört ayakta bir kolunu diğer kolun altından geçirip omzunu ve şakağını yere bırak. Üst sırtta dönüş hissedilmeli.' },
  { id: 'hip-flexor', name: 'Kalça önü esnetme (lunge)', area: 'Kalça', sec: 30, sides: true,
    how: 'Bir dizin yerde, diğer ayak önde. Kalçanı öne it, gövde dik; arka bacağın kalça önünde gerilme hissedilmeli.' },
  { id: 'hamstring', name: 'Arka bacak esnetme', area: 'Bacak', sec: 40,
    how: 'Bacaklar önde otur, sırtını düz tutarak kalçadan öne eğil. Dizleri kilitleme, ayak bileklerine doğru uzan.' },
  { id: 'quad', name: 'Ön bacak esnetme', area: 'Bacak', sec: 25, sides: true,
    how: 'Ayakta bir ayağını kalçana doğru tut, dizler yan yana. Kalçanı hafifçe öne it. Dengen için duvara tutun.' },
  { id: 'calf', name: 'Baldır esnetme', area: 'Bacak', sec: 25, sides: true,
    how: 'Ellerini duvara daya, bir bacağını geriye uzat, topuğunu yere bastır. Ön dizini bükerek gerilmeyi artır.' },
  { id: 'neck-final', name: 'Boyun gevşetme – kapanış', area: 'Boyun', sec: 40,
    how: 'Gözlerini kapat. Başınla yavaş yarım daireler çiz (kulak – göğüs – kulak). Arkaya devirme. Derin nefes alıp ver.' }
];
