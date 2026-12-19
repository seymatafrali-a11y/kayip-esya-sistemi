import os
import re
from datetime import datetime, timedelta
from flask import Flask, request, redirect, render_template_string, session
from flask_sqlalchemy import SQLAlchemy
from sorular import GUVENLIK_SORULARI

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)
DB_PATH = os.path.join(INSTANCE_DIR, "bulundu.db").replace("\\", "/")

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"
app.secret_key = os.environ.get("SECRET_KEY", "bulundu-proje-anahtari")
db = SQLAlchemy(app)

KATEGORI_EMOJI = {
    "Elektronik": "💻",
    "Cüzdan / Kimlik": "👛",
    "Anahtar": "🔑",
    "Kitap / Defter": "📚",
    "Giyim": "🧥",
    "Diğer": "📦",
}
KATEGORI_PUAN = {
    "Elektronik": 120,
    "Cüzdan / Kimlik": 80,
    "Anahtar": 60,
    "Kitap / Defter": 40,
    "Giyim": 30,
    "Diğer": 20,
}
# Hikâyelerde gösterilen kategori fotoğrafları (static/kategoriler klasöründe)
KATEGORI_FOTO = {
    "Elektronik": "elektronik.jpg",
    "Cüzdan / Kimlik": "cuzdan.jpg",
    "Anahtar": "anahtar.jpg",
    "Kitap / Defter": "kitap.jpg",
    "Giyim": "giyim.jpg",
    "Diğer": "diger.jpg",
}
# Radar üzerindeki yerlerin konumu (soldan %, yukarıdan %)
YERLER = {
    "Kütüphane": (35, 25),
    "Yemekhane": (68, 30),
    "Öğrenci Kafe": (50, 60),
    "Derslik / Amfi": (22, 55),
    "Yurt": (78, 62),
    "Diğer": (50, 12),
}


class Esya(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tur = db.Column(db.String(20))
    ad = db.Column(db.String(100))
    kategori = db.Column(db.String(50))
    yer = db.Column(db.String(100))
    aciklama = db.Column(db.Text)
    gizli_soru = db.Column(db.String(200))
    gizli_cevap = db.Column(db.String(200))
    teslim_noktasi = db.Column(db.String(100))
    iletisim_turu = db.Column(db.String(20))
    iletisim = db.Column(db.String(200))
    zaman = db.Column(db.DateTime, default=datetime.now)


def sayfa(dosya, **veri):
    with open(os.path.join(BASE_DIR, dosya), encoding="utf-8") as f:
        return render_template_string(f.read(), **veri)


TURKCE_DONUSUM = str.maketrans("çğıöşü", "cgiosu")
DOLGU_KELIMELER = {"bir", "ve", "ile", "de", "da"}


def temizle(metin):
    metin = (metin or "").strip()
    metin = metin.replace("İ", "i").replace("I", "i").lower().replace("ı", "i")
    metin = metin.translate(TURKCE_DONUSUM)
    return " ".join(metin.split())


def kelimeler(metin):
    return re.findall(r"[a-z0-9]+", temizle(metin))


def cevap_dogru_mu(beklenen, verilen):
    beklenen_liste = kelimeler(beklenen)
    verilen_kume = set(kelimeler(verilen))

    anlamli = [k for k in beklenen_liste if k not in DOLGU_KELIMELER]
    aranan = anlamli if anlamli else beklenen_liste

    return bool(aranan) and bool(verilen_kume) and all(k in verilen_kume for k in aranan)


@app.route("/")
def ana_sayfa():
    # 1) En son 6 kayıp ilanı (hikâyeler)
    kayiplar = Esya.query.filter_by(tur="kaybettim").order_by(Esya.id.desc()).limit(6).all()
    acil = []
    for e in kayiplar:
        acil.append({
            "id": e.id,
            "ad": e.ad,
            "kategori": e.kategori,
            "yer": e.yer,
            "aciklama": e.aciklama or "",
            "zaman": e.zaman.strftime("%d.%m %H:%M"),
            "emoji": KATEGORI_EMOJI.get(e.kategori, "📦"),
            "puan": KATEGORI_PUAN.get(e.kategori, 20),
            "foto": KATEGORI_FOTO.get(e.kategori, "diger.jpg"),
        })

    # 2) Son 24 saatte bulunan eşya sayısı
    bir_gun_once = datetime.now() - timedelta(hours=24)
    son_24 = Esya.query.filter(Esya.tur == "buldum", Esya.zaman >= bir_gun_once).count()

    # 3) Radar: hangi yerde kaç kayıp / bulunan eşya var
    radar = []
    for yer, (x, y) in YERLER.items():
        kayip = Esya.query.filter_by(tur="kaybettim", yer=yer).count()
        bulunan = Esya.query.filter_by(tur="buldum", yer=yer).count()
        if kayip + bulunan > 0:
            radar.append({"yer": yer, "x": x, "y": y, "kayip": kayip, "bulunan": bulunan})

    # 4) Bulunan eşya sayısı
    bulunan_sayisi = Esya.query.filter_by(tur="buldum").count()

    # 5) Toplam karma puanı: bulunan eşyaların kategori puanlarının toplamı
    buldum_listesi = Esya.query.filter_by(tur="buldum").all()
    toplam_karma = sum(KATEGORI_PUAN.get(e.kategori, 20) for e in buldum_listesi)

    return sayfa("index.html", acil=acil, son_24=son_24, radar=radar,
                 bulunan_sayisi=bulunan_sayisi, toplam_karma=toplam_karma)


@app.route("/ekle", methods=["GET", "POST"])
def ekle():
    if request.method == "POST":
        tur = request.form.get("tur")
        bende = tur == "buldum" and request.form.get("teslim_noktasi") == "Bende"
        yeni = Esya(
            tur=tur,
            ad=request.form.get("ad"),
            kategori=request.form.get("kategori"),
            yer=request.form.get("yer"),
            aciklama=request.form.get("aciklama"),
            gizli_soru=request.form.get("gizli_soru"),
            gizli_cevap=request.form.get("gizli_cevap"),
            teslim_noktasi=request.form.get("teslim_noktasi"),
            iletisim_turu=request.form.get("iletisim_turu") if bende else None,
            iletisim=request.form.get("iletisim", "").strip() if bende else None,
        )
        db.session.add(yeni)
        db.session.commit()
        return redirect("/liste")
    tur = request.args.get("tur", "kaybettim")
    return sayfa("ekle.html", tur=tur, sorular=GUVENLIK_SORULARI)


@app.route("/dogrula/<int:esya_id>", methods=["GET", "POST"])
def dogrula(esya_id):
    esya = Esya.query.get_or_404(esya_id)
    if esya.tur != "buldum" or not esya.gizli_soru:
        return redirect("/liste")

    denemeler = session.get("denemeler", {})
    harcanan = denemeler.get(str(esya.id), 0)
    durum = None

    if esya.id in session.get("dogrulanan", []):
        durum = "dogru"
    elif request.method == "POST" and harcanan < 3:
        if cevap_dogru_mu(esya.gizli_cevap, request.form.get("cevap")):
            dogrulananlar = session.get("dogrulanan", [])
            dogrulananlar.append(esya.id)
            session["dogrulanan"] = dogrulananlar
            durum = "dogru"
        else:
            harcanan += 1
            denemeler[str(esya.id)] = harcanan
            session["denemeler"] = denemeler
            durum = "yanlis"

    return sayfa("dogrula.html", esya=esya, durum=durum, kalan=3 - harcanan)


@app.route("/liste")
def liste():
    esyalar = Esya.query.order_by(Esya.id.desc()).all()
    return sayfa("liste.html", esyalar=esyalar)


with app.app_context():
    db.create_all()

    with db.engine.begin() as conn:
        kolonlar = {
            satir[1]
            for satir in conn.exec_driver_sql("PRAGMA table_info(esya)")
        }

        if "iletisim_turu" not in kolonlar:
            conn.exec_driver_sql(
                "ALTER TABLE esya ADD COLUMN iletisim_turu VARCHAR(20)"
            )

        if "iletisim" not in kolonlar:
            conn.exec_driver_sql(
                "ALTER TABLE esya ADD COLUMN iletisim VARCHAR(200)"
            )

if __name__ == "__main__":
    app.run(debug=True)