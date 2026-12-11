from datetime import datetime, timedelta
import secrets
from flask import Flask, request, redirect, render_template_string, session
from flask_sqlalchemy import SQLAlchemy
from sorular import GUVENLIK_SORULARI

app = Flask("bulundu")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///bulundu.db"
app.secret_key = "bulundu-proje-anahtari"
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
    chat_token = db.Column(db.String(64), unique=True)
    zaman = db.Column(db.DateTime, default=datetime.now)


class Mesaj(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    esya_id = db.Column(db.Integer, db.ForeignKey("esya.id"))
    gonderen = db.Column(db.String(20))
    metin = db.Column(db.Text)
    zaman = db.Column(db.DateTime, default=datetime.now)


def sayfa(dosya, **veri):
    with open(dosya, encoding="utf-8") as f:
        return render_template_string(f.read(), **veri)


def temizle(metin):
    metin = (metin or "").strip()
    metin = metin.replace("İ", "i").replace("I", "i").lower().replace("ı", "i")
    return " ".join(metin.split())


@app.route("/")
def ana_sayfa():
    # 1) En son 6 kayıp ilanı
    kayiplar = Esya.query.filter_by(tur="kaybettim").order_by(Esya.id.desc()).limit(6).all()
    acil = []
    for e in kayiplar:
        acil.append({
            "id": e.id,
            "ad": e.ad,
            "emoji": KATEGORI_EMOJI.get(e.kategori, "📦"),
            "puan": KATEGORI_PUAN.get(e.kategori, 20),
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

    return sayfa("index.html", acil=acil, son_24=son_24, radar=radar)


@app.route("/ekle", methods=["GET", "POST"])
def ekle():
    if request.method == "POST":
        yeni = Esya(
            tur=request.form.get("tur"),
            ad=request.form.get("ad"),
            kategori=request.form.get("kategori"),
            yer=request.form.get("yer"),
            aciklama=request.form.get("aciklama"),
            gizli_soru=request.form.get("gizli_soru"),
            gizli_cevap=request.form.get("gizli_cevap"),
            teslim_noktasi=request.form.get("teslim_noktasi"),
            iletisim_turu=(
    request.form.get("iletisim_turu")
    if request.form.get("tur") == "buldum"
    and request.form.get("teslim_noktasi") == "Bende"
    else None
),
iletisim=(
    request.form.get("iletisim", "").strip()
    if request.form.get("tur") == "buldum"
    and request.form.get("teslim_noktasi") == "Bende"
    else None
),
            chat_token=secrets.token_urlsafe(16),
        )
        db.session.add(yeni)
        db.session.commit()
        return redirect("/liste")
    tur = request.args.get("tur", "kaybettim")
    return sayfa("ekle.html", tur=tur, sorular=GUVENLIK_SORULARI)


@app.route("/kaydedildi/<token>")
def kaydedildi(token):
    esya = Esya.query.filter_by(chat_token=token).first_or_404()
    link = request.host_url + "sohbet/" + token
    return sayfa("kaydedildi.html", esya=esya, link=link)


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
        verilen = temizle(request.form.get("cevap"))
        kabul = [temizle(k) for k in (esya.gizli_cevap or "").split(",")]
        kabul = [k for k in kabul if len(k) >= 2]
        if len(verilen) >= 3 and any(k in verilen or verilen in k for k in kabul):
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


def sohbet_goster(esya, rol):
    if request.method == "POST":
        metin = (request.form.get("metin") or "").strip()
        if metin:
            db.session.add(Mesaj(esya_id=esya.id, gonderen=rol, metin=metin[:500]))
            db.session.commit()
        return redirect(request.path)
    mesajlar = Mesaj.query.filter_by(esya_id=esya.id).order_by(Mesaj.id).all()
    return sayfa("sohbet.html", esya=esya, rol=rol, mesajlar=mesajlar)


@app.route("/sohbet/<token>", methods=["GET", "POST"])
def sohbet_bulan(token):
    esya = Esya.query.filter_by(chat_token=token).first_or_404()
    return sohbet_goster(esya, "bulan")


@app.route("/sohbet-sahibi/<int:esya_id>", methods=["GET", "POST"])
def sohbet_sahibi(esya_id):
    esya = Esya.query.get_or_404(esya_id)
    if esya.id not in session.get("dogrulanan", []):
        return redirect("/dogrula/" + str(esya_id))
    return sohbet_goster(esya, "sahibi")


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

app.run(debug=True)