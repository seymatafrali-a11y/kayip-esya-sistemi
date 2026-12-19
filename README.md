<div align="center">

# Bulundu

**Kampüs Kayıp ve Buluntu Eşya Sistemi**

Üniversite kampüsü içinde kaybolan ve bulunan eşyaların hızlı, düzenli ve güvenli bir şekilde sahiplerine ulaştırılması için geliştirilmiş web uygulaması.

![Python](https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web_App-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Veritabanı-003B57?style=flat-square&logo=sqlite&logoColor=white)

**[Canlı Demo: kampustebulundu.pythonanywhere.com](https://kampustebulundu.pythonanywhere.com)**

</div>

---

## Özellikler

- **Acil Kayıp Hikâyeleri & Ana Sayfa (`/`):** En son eklenen kayıp ilanlarını hikâye görünümünde gösterir. Kategoriye göre özel renk, çizim ve görsellerle (Elektronik, Cüzdan / Kimlik, Anahtar, Kitap / Defter, Giyim, Diğer) desteklenir.
- **Campus Radar & Karma Sistemi (`/`):** Kütüphane, Yemekhane, Öğrenci Kafe, Derslik / Amfi, Yurt ve Diğer noktalarındaki kayıp/buluntu yoğunluğunu canlı radar görünümünde, son 24 saatte bulunan eşya sayısı ve toplam karma puanıyla birlikte sunar.
- **Kayıp ve Buluntu İlanı Ekleme (`/ekle`):** Kullanıcılar kaybettikleri veya buldukları eşyaları kategori, konum, teslim noktası ve açıklama bilgileriyle hızlıca sisteme kaydedebilir.
- **Güvenlik Sorusu ile Sahiplik Doğrulama (`/dogrula/<id>`):** Bulunan eşyalar için kategoriye özel güvenlik soruları ([`sorular.py`](sorular.py)) belirlenir. Eşyanın sahibi olduğunu iddia eden kişi en fazla **3 deneme hakkıyla** doğrulama yapar.
- **Doğrudan İletişim:** Doğrulama başarılı olduğunda eşyanın teslim noktası gösterilir. Eşya bulan kişideyse (`Bende`) seçilen kanal üzerinden (**WhatsApp**, **Instagram** veya **E-posta**) doğrudan iletişim bağlantısı açılır.
- **Tüm İlanlar (`/liste`):** Kaydedilen tüm kayıp ve buluntu ilanlarının toplu olarak görüntülendiği liste ekranı.
- **Otomatik SQLite Veritabanı:** Eşya kayıtları `Flask-SQLAlchemy` üzerinden otomatik oluşturulan `instance/bulundu.db` dosyasında saklanır.

---

## Nasıl Çalışır?

| Akış | Adımlar |
| --- | --- |
| **🔍 Eşya Kaybettim** | Ana sayfadan **Kaybettim** seçilir → Eşya bilgileri ve konum girilir → İlan **Acil Kayıp İlanları** ve **Campus Radar** üzerinde görünür. |
| **🤲 Eşya Buldum** | Ana sayfadan **Buldum** seçilir → Teslim noktası (`Bende`, `Güvenlik`, `Kütüphane danışma`, `Öğrenci işleri`) belirlenir → Kategoriye uygun gizli soru ve cevap (eşya `Bende` ise iletişim bilgisiyle birlikte) kaydedilir. |
| **🙋 Bu Benim** | Sahip, **Tüm eşyalar** listesinden ilgili buluntu eşyayı seçer → Gizli soruyu doğru yanıtlar (en fazla 3 hak) → Teslim noktası veya iletişim bağlantısına ulaşır. |

---

## Kullanılan Teknolojiler

- **Backend:** Python 3, Flask, Flask-SQLAlchemy
- **Veritabanı:** SQLite
- **Arayüz:** HTML, CSS, JavaScript (Jinja2 şablonları)

---

## Proje Yapısı

```text
kayip-esya-sistemi/
├── app.py                     # Flask uygulaması, route'lar ve veritabanı modeli
├── sorular.py                 # Kategoriye özel güvenlik soruları
├── index.html                 # Ana sayfa (hikâyeler, karma, Campus Radar)
├── ekle.html                  # Kayıp / buluntu ilan ekleme formu
├── dogrula.html               # Güvenlik sorusu doğrulama ve iletişim ekranı
├── liste.html                 # Tüm kayıp ve buluntu ilanları
├── requirements.txt           # Gerekli Python paketleri
├── static/
│   └── kategoriler/           # Hikâyelerde kullanılan kategori görselleri
│       ├── anahtar.jpg
│       ├── cuzdan.jpg
│       ├── elektronik.jpg
│       ├── giyim.jpg
│       └── kitap.jpg
└── README.md
```

> **Not:** `instance/bulundu.db` veritabanı dosyası uygulama ilk çalıştırıldığında otomatik olarak oluşturulur ve `.gitignore` ile sürüm kontrolü dışında tutulur.

---

## Kurulum ve Çalıştırma

1. Depoyu bilgisayarınıza indirin ve proje klasörüne girin:
   ```bash
   git clone https://github.com/seymatafrali-a11y/kayip-esya-sistemi.git
   cd kayip-esya-sistemi
   ```

2. Gerekli Python paketlerini yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

3. Uygulamayı proje kök klasörünün içindeyken çalıştırın:
   ```bash
   python app.py
   ```

4. Tarayıcınızdan şu adrese gidin:
   ```text
   http://127.0.0.1:5000
   ```

---

## Geliştirme Sürecinde Yapay Zeka Kullanımı

Bu projenin geliştirme ve teslim sürecinde yapay zeka araçlarından (**Claude**, **ChatGPT** ve **Antigravity**) yararlanılmıştır:

- **Claude & ChatGPT:** Uygulama fikrinin şekillendirilmesi, Flask backend mantığının (`app.py`, `sorular.py`) ve HTML/CSS arayüzlerinin geliştirilmesi ile hata ayıklama süreçleri,
- **Antigravity:** Proje yapısının kontrolü, gereksiz dosyaların/kodların temizlenmesi, dokümantasyonun hazırlanması (`README.md`, `requirements.txt`) ve Git/GitHub sürüm kontrolü kurulumu.
