# 🎓 Quiz Platformu

Modern, şık ve kullanımı kolay çoklu ders quiz platformu.

![Quiz Platformu](https://img.shields.io/badge/Platform-Quiz-6366f1?style=for-the-badge)
![Vite](https://img.shields.io/badge/Vite-5.x-646CFF?style=for-the-badge&logo=vite)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

## 🌐 Demo

**[quiz-platform-frombyemrah-multiplat.vercel.app](https://quiz-platform-frombyemrah-multiplat.vercel.app)**

---

## ✨ Özellikler

- 📚 **Çoklu Ders Desteği** - Farklı dersler ekleyebilme
- 🎲 **Karışık Quiz Modu** - Tüm ünitelerden rastgele sorular
- 🎧 **Medya Desteği** - Ses ve video dosyaları
- 🧩 **Yerel içerik oluşturucu** - Geliştirme ortamında JSON dosyaları indirir
- 📱 **Responsive Tasarım** - Mobil uyumlu
- 🌙 **Dark Theme** - Göz yormayan modern tasarım

---

## 🚀 Kurulum

```bash
# Repoyu klonla
git clone https://github.com/basogluemrah/Quiz_Platform_Frombyemrah_Multiplatform.git

# Klasöre gir
cd Quiz_Platform_Frombyemrah_Multiplatform

# Bağımlılıkları yükle
npm install

# Geliştirme sunucusunu başlat
npm run dev
```

Site `http://localhost:3000` adresinde açılacak.

---

## 📁 Proje Yapısı

```
├── index.html          # Ana sayfa
├── admin.html          # Admin paneli
├── src/
│   ├── main.js         # Quiz mantığı
│   ├── admin.js        # Admin panel mantığı
│   ├── style.css       # Stiller
│   ├── admin.css       # Admin stiller
│   └── data/
│       ├── courses.json
│       └── isg/        # İSG dersi
│           ├── units.json
│           ├── audio.json
│           └── unit1-11.json
└── public/
    └── audio/          # Medya dosyaları
```

---

## 🧩 Yerel içerik oluşturucu

`npm run dev` çalışırken `/admin.html` adresinden açılır. Formlar JSON indirir;
sunucuda veri değiştirme yetkisi vermez. Bu sayfa güvenlik sınırı olmadığı için
üretim paketine dahil edilmez.

Yerel araçtan:
- Yeni ders oluşturma
- Ünite ekleme
- Soru ekleme
- Medya yönetimi

## 📚 Yeni vize dersleri

- **ibo yapay zeka:** Kullanıcının `Yapay_Zeka_Uygulamari.ipynb` defterindeki 13 bölümün kısa özeti ve 52 özgün test sorusu.
- **insan kaynakları vize:** `insankaynaklariyonetimi_compress.pdf` dosyasının PDF sayfa 1–73 aralığı; ilk iki ünitenin sonundaki soruların 20 özgün uyarlaması ve üçüncü ünitenin kapsanan kısmına yönelik 10 özgün soru. Üçüncü ünitenin sonu 73. sayfadan sonradır.
- **insan kaynakları 1. dönem final:** Aynı PDF'in s. 1–211 aralığı (ünite 1–9). Kitabın 90 ünite sonu sorusu (soru cümleleri yeniden yazılmış, cevaplar kitabın anahtarından) ve ayrı bölümde bu site için yazılmış 50 ekstra soru (ünite 1–8). Üretmek için `python scripts/generate_hr_units.py`; sorular `scripts/hr_unit_questions.py` içindedir.
- **mesut hoca nlp dersi vize:** 0–4 için 81 test sorusu (7 çoklu cevap grubu dahil), 6 klasik soru ve kısa cevapları, 5 sunum özeti ve bölüm içinde dinlenebilir 5 Türkçe NotebookLM sesli özeti. Kaynak: [NLP_2026](https://github.com/mesutpolatgil/NLP_2026).
- **mesut hocanın nlp 1. dönem final:** `NLP_2026-soru-havuzu.pdf` dosyasındaki 20 sorunun tamamı (ünite 3–12, ünite başına 2 soru): 9 test ve 11 açık uçlu. Her soruda açıklamalı cevap ve "neden zor" notu var; açık uçlu sorularda uzun cevap ve altında bu site için yazılmış kısa cevap gösterilir, puanı öğrenci kendisi verir. Üretmek için `python scripts/generate_nlp_final.py`.
- **ramazan ve melih mantık devreleri:** `Mantik_Devreleri_1_Calisma_Sorulari_Orta.pdf` dosyasındaki 100 sorunun tamamı, 10 konu. 35 sorunun şekli `src/images/mantik/` altındadır. Sorular ve cevap anahtarı kaynaktandır; açıklamalar bu site için yazılmıştır. Düzenlemek için `src/data/mantik_devreleri/` JSON dosyaları kullanılır.

Kaynak notebook ve PDF GitHub deposuna eklenmez. İçeriği yeniden üretmek için
`python scripts/generate_vize_courses.py`, veri şemasını doğrulamak için
`python scripts/validate_vize_courses.py` çalıştırılır.

---

## 📝 Yeni Ders Ekleme

1. Admin panele git
2. "Dersler" sekmesini seç
3. Formu doldur
4. JSON dosyalarını indir
5. `src/data/` klasörüne koy

---

## 🛠️ Teknolojiler

- **Vite** - Hızlı geliştirme ortamı
- **Vanilla JS** - Framework bağımsız
- **CSS3** - Modern stiller, animasyonlar
- **Vercel** - Hosting

---

## 👤 Geliştirici

**Emrah Başoğlu**

---

## 📄 Lisans

MIT License

## Bağlantı ve ilerleme

Ders verileri uygulamayla birlikte paketlenir; ders değiştirirken ek veri isteği yapılmaz.
Quiz ilerlemesi aynı sekmede yenilemeden sonra devam eder. Tarayıcı depolamayı
engellese bile site açılır. Üretimdeki servis çalışanı ilk başarılı yüklemeden sonra
uygulama ve ders metinlerini çevrimdışı açmayı sağlar. Sesler ilk dinlemede ağ gerektirir.
Dış Google Fonts isteği kaldırılmıştır; sistem yazı tipi yedeği kullanılır.

NLP içeriğini yeniden üretmek: `python scripts/generate_vize_courses.py`.
Doğrulamak: `python scripts/validate_vize_courses.py` ve `npm run build`. Test akışı için `npm run preview` açıkken `QUIZ_TEST_URL=http://localhost:4173 node scripts/verify-quiz-flow.cjs` (Playwright gerekir).
Sesler NotebookLM'de Türkçe Özet biçiminde üretilmiş, MP3/64 kbps olarak sıkıştırılmıştır.
Anlatımlar yaklaşık iki dakikadır; metinler kaynaklardan derlenen çalışma özetleridir,
sesin birebir transkripti değildir. Tam PDF/slaytlar uygulamaya eklenmez.
