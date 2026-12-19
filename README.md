# Bulundu — Kampüs Kayıp ve Buluntu Eşya Sistemi

**Bulundu**, üniversite kampüsü içinde kaybolan ve bulunan eşyaların hızlı, düzenli ve güvenli bir şekilde sahiplerine ulaştırılması amacıyla Python (Flask) ile geliştirilmiş bir web uygulamasıdır.

## Özellikler

- **Kayıp ve Buluntu İlanı Ekleme (`/ekle`):** Kullanıcılar kaybettikleri veya buldukları eşyaları kategori, kampüs konumu (Kütüphane, Yemekhane, Öğrenci Kafe, Derslik / Amfi, Yurt, Diğer) ve açıklama bilgileriyle sisteme kaydedebilir.
- **Güvenlik Sorusu ile Sahiplik Doğrulama (`/dogrula/<id>`):** Bulunan eşyalar için kategoriye özel güvenlik soruları ([`sorular.py`](sorular.py)) belirlenir. Eşyanın sahibi olduğunu iddia eden kişi en fazla 3 deneme hakkıyla bu soruyu yanıtlar; doğru cevapta eşyanın teslim noktası, eşya bulan kişideyse (`Bende`) seçilen iletişim bilgisi (WhatsApp, Instagram veya e-posta) gösterilir.
- **Kampüs Radarı ve Ana Sayfa (`/`):** Son eklenen acil kayıp ilanlarını hikâye görünümünde, toplam karma puanını, kampüs noktalarına göre kayıp/buluntu yoğunluğunu gösteren radarı ve son 24 saatte bulunan eşya sayısını gösterir.
- **İlan Listesi (`/liste`):** Tüm kayıp ve buluntu ilanlarının toplu olarak görüntülenmesini sağlar.
- **SQLite Veritabanı:** Eşya kayıtları `Flask-SQLAlchemy` üzerinden otomatik oluşturulan SQLite veritabanında (`instance/bulundu.db`) saklanır.

## Kullanılan Teknolojiler

- **Python 3**
- **Flask** & **Flask-SQLAlchemy**
- **SQLite**
- **HTML / CSS**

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

## Geliştirme Sürecinde Yapay Zeka Kullanımı

Bu projenin geliştirme ve teslim sürecinde yapay zeka araçlarından (**Claude**, **ChatGPT** ve **Antigravity**) yararlanılmıştır:
- **Claude & ChatGPT:** Uygulama fikrinin şekillendirilmesi, Flask backend mantığının (`app.py`, `sorular.py`) ve HTML/CSS arayüzlerinin geliştirilmesi ile hata ayıklama süreçleri,
- **Antigravity:** Proje yapısının kontrolü, dokümantasyonun hazırlanması (`README.md`, `requirements.txt`) ve Git/GitHub sürüm kontrolü kurulumu.
