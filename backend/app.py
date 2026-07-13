"""
Backend Flask untuk Sistem Visualisasi ABSA Produk Tabir Surya.

Menyediakan REST API untuk:
- User: melihat daftar produk (dashboard) dan detail produk (aspek + sentimen).
- Admin: menambah produk dengan upload file CSV/Excel berisi ulasan,
  lalu menjalankan inferensi IndoBERT untuk menghasilkan label aspek-sentimen
  yang langsung tersimpan dan tervisualisasi di web.

Catatan penting:
- Model IndoBERT (file .pt hasil training, ~500MB) TIDAK bisa dijalankan di
  dalam browser. Inferensi WAJIB dilakukan di sisi server (file ini).
- Untuk menjalankan inferensi sungguhan, letakkan file model 'indobert_absa_best.pt'
  pada folder yang sama, dan pastikan dependensi pada requirements.txt terpasang.
- Jika model tidak ditemukan, endpoint analisis akan mengembালikan error yang
  jelas (bukan hasil palsu), supaya tidak ada data karangan yang masuk ke sistem.
"""

import os
import io
import sqlite3
import secrets
from functools import wraps
from flask import Flask, request, jsonify, g
from flask_cors import CORS
import pandas as pd

from model_service import AspectSentimentModel, ASPECTS

# ----------------------------------------------------------------------------
# Konfigurasi
# ----------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "sword.db")
MODEL_PATH = os.path.join(BASE_DIR, "indobert_absa_best.pt")
MODEL_NAME = "indobenchmark/indobert-base-p1"

# --- Autentikasi admin (DISEDERHANAKAN untuk keperluan skripsi) ---
# CATATAN KEAMANAN: kredensial di-hardcode dan token disimpan di memori.
# Ini BUKAN praktik keamanan produksi (password tampak di source code, token
# hilang saat server restart, tidak ada hashing/rate-limit). Disederhanakan
# secara sadar karena fokus penelitian ada pada ABSA, bukan sistem autentikasi.
# Untuk produksi: pakai database user, password ter-hash (bcrypt), dan JWT/session.
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "sunlytics2026"  # ganti sesuai kebutuhan
_active_tokens = set()  # token sesi aktif (in-memory)

app = Flask(__name__)
CORS(app)  # mengizinkan frontend (port berbeda) memanggil API ini


def require_admin(fn):
    """Dekorator: endpoint hanya bisa diakses jika membawa token admin valid."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        token = auth.replace("Bearer ", "").strip()
        if token not in _active_tokens:
            return jsonify({"error": "Tidak terautentikasi. Silakan login sebagai admin."}), 401
        return fn(*args, **kwargs)
    return wrapper

# Model dimuat sekali (lazy) saat pertama kali dibutuhkan
_model = None


def get_model():
    global _model
    if _model is None:
        _model = AspectSentimentModel(MODEL_PATH, MODEL_NAME)
    return _model


# ----------------------------------------------------------------------------
# Database (SQLite) - struktur mengikuti PDM pada BAB 3.4.3
# ----------------------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS merek (
            id_merek INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_merek TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS produk (
            id_produk INTEGER PRIMARY KEY AUTOINCREMENT,
            id_merek INTEGER NOT NULL,
            nama_produk TEXT NOT NULL,
            gambar_produk TEXT,
            url_femaledaily TEXT,
            FOREIGN KEY (id_merek) REFERENCES merek(id_merek)
        );
        CREATE TABLE IF NOT EXISTS ulasan (
            id_ulasan INTEGER PRIMARY KEY AUTOINCREMENT,
            id_produk INTEGER NOT NULL,
            ulasan_text TEXT NOT NULL,
            rating REAL,
            FOREIGN KEY (id_produk) REFERENCES produk(id_produk)
        );
        -- hasil ABSA per pasangan ulasan-aspek (hanya yang dibahas yang disimpan)
        CREATE TABLE IF NOT EXISTS hasil_absa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_ulasan INTEGER NOT NULL,
            nama_aspek TEXT NOT NULL,
            sentimen TEXT NOT NULL,  -- POSITIF / NEGATIF / NETRAL
            FOREIGN KEY (id_ulasan) REFERENCES ulasan(id_ulasan)
        );
        """
    )
    db.commit()
    db.close()


# ----------------------------------------------------------------------------
# Endpoint: USER - daftar produk (dashboard)
# ----------------------------------------------------------------------------
@app.get("/api/products")
def list_products():
    db = get_db()
    rows = db.execute(
        """
        SELECT p.id_produk, p.nama_produk, p.gambar_produk, p.url_femaledaily,
               m.nama_merek,
               (SELECT COUNT(*) FROM ulasan u WHERE u.id_produk = p.id_produk) AS total_ulasan
        FROM produk p JOIN merek m ON p.id_merek = m.id_merek
        ORDER BY p.id_produk DESC
        """
    ).fetchall()
    return jsonify([dict(r) for r in rows])


# ----------------------------------------------------------------------------
# Endpoint: USER - detail produk (ringkasan aspek + sentimen)
# ----------------------------------------------------------------------------
@app.get("/api/products/<int:product_id>")
def product_detail(product_id):
    db = get_db()
    prod = db.execute(
        """
        SELECT p.id_produk, p.nama_produk, p.gambar_produk, p.url_femaledaily, m.nama_merek
        FROM produk p JOIN merek m ON p.id_merek = m.id_merek
        WHERE p.id_produk = ?
        """,
        (product_id,),
    ).fetchone()
    if prod is None:
        return jsonify({"error": "Produk tidak ditemukan"}), 404

    total_ulasan = db.execute(
        "SELECT COUNT(*) AS n FROM ulasan WHERE id_produk = ?", (product_id,)
    ).fetchone()["n"]

    # ringkasan sentimen per aspek
    rows = db.execute(
        """
        SELECT h.nama_aspek, h.sentimen, COUNT(*) AS jumlah
        FROM hasil_absa h JOIN ulasan u ON h.id_ulasan = u.id_ulasan
        WHERE u.id_produk = ?
        GROUP BY h.nama_aspek, h.sentimen
        """,
        (product_id,),
    ).fetchall()

    aspek_map = {a: {"POSITIF": 0, "NEGATIF": 0, "NETRAL": 0} for a in ASPECTS}
    for r in rows:
        if r["nama_aspek"] in aspek_map:
            aspek_map[r["nama_aspek"]][r["sentimen"]] = r["jumlah"]

    aspek_list = []
    for nama, s in aspek_map.items():
        total = s["POSITIF"] + s["NEGATIF"] + s["NETRAL"]
        if total == 0:
            continue  # aspek tidak dibahas pada produk ini -> tidak ditampilkan
        aspek_list.append({
            "nama_aspek": nama,
            "positif": s["POSITIF"],
            "negatif": s["NEGATIF"],
            "netral": s["NETRAL"],
            "total": total,
        })

    return jsonify({
        "produk": dict(prod),
        "total_ulasan": total_ulasan,
        "aspek": aspek_list,
    })


# ----------------------------------------------------------------------------
# Endpoint: USER - ulasan per aspek (saat aspek diklik, muncul sentimen detail)
# ----------------------------------------------------------------------------
@app.get("/api/products/<int:product_id>/aspek/<nama_aspek>")
def aspek_reviews(product_id, nama_aspek):
    db = get_db()
    rows = db.execute(
        """
        SELECT u.id_ulasan, u.ulasan_text, u.rating, h.sentimen
        FROM hasil_absa h JOIN ulasan u ON h.id_ulasan = u.id_ulasan
        WHERE u.id_produk = ? AND h.nama_aspek = ?
        ORDER BY h.sentimen
        """,
        (product_id, nama_aspek),
    ).fetchall()
    return jsonify([dict(r) for r in rows])


# ----------------------------------------------------------------------------
# Endpoint: ADMIN - tambah produk + upload ulasan (CSV/Excel) + analisis IndoBERT
# ----------------------------------------------------------------------------
@app.post("/api/admin/products")
@require_admin
def add_product():
    nama_produk = request.form.get("nama_produk", "").strip()
    nama_merek = request.form.get("nama_merek", "").strip()
    url_fd = request.form.get("url_femaledaily", "").strip()
    gambar = request.form.get("gambar_produk", "").strip()
    file = request.files.get("file")

    if not nama_produk or not nama_merek:
        return jsonify({"error": "Nama produk dan merek wajib diisi"}), 400
    if file is None:
        return jsonify({"error": "File ulasan (CSV/Excel) wajib diunggah"}), 400

    # baca file ulasan
    try:
        content = file.read()
        if file.filename.lower().endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        else:
            df = pd.read_excel(io.BytesIO(content))
    except Exception as e:
        return jsonify({"error": f"Gagal membaca file: {e}"}), 400

    # tentukan kolom teks ulasan
    text_col = None
    for cand in ["ulasan", "ulasan_text", "review", "text", "teks"]:
        if cand in [c.lower() for c in df.columns]:
            text_col = [c for c in df.columns if c.lower() == cand][0]
            break
    if text_col is None:
        return jsonify({
            "error": "Kolom teks ulasan tidak ditemukan. "
                     "Gunakan nama kolom: ulasan / ulasan_text / review / text."
        }), 400

    rating_col = None
    for cand in ["rating", "score", "bintang"]:
        if cand in [c.lower() for c in df.columns]:
            rating_col = [c for c in df.columns if c.lower() == cand][0]
            break

    texts = df[text_col].astype(str).tolist()
    ratings = df[rating_col].tolist() if rating_col else [None] * len(texts)

    # jalankan inferensi IndoBERT (di server)
    try:
        model = get_model()
        predictions = model.predict_batch(texts)  # list[dict aspek->sentimen|None]
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 503
    except Exception as e:
        return jsonify({"error": f"Gagal menjalankan model: {e}"}), 500

    # simpan ke DB
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT OR IGNORE INTO merek (nama_merek) VALUES (?)", (nama_merek,))
    id_merek = cur.execute(
        "SELECT id_merek FROM merek WHERE nama_merek = ?", (nama_merek,)
    ).fetchone()["id_merek"]

    cur.execute(
        "INSERT INTO produk (id_merek, nama_produk, gambar_produk, url_femaledaily) VALUES (?,?,?,?)",
        (id_merek, nama_produk, gambar, url_fd),
    )
    id_produk = cur.lastrowid

    for text, rating, pred in zip(texts, ratings, predictions):
        try:
            rating_val = float(rating) if rating is not None and str(rating) != "nan" else None
        except (ValueError, TypeError):
            rating_val = None
        cur.execute(
            "INSERT INTO ulasan (id_produk, ulasan_text, rating) VALUES (?,?,?)",
            (id_produk, text, rating_val),
        )
        id_ulasan = cur.lastrowid
        for aspek, sentimen in pred.items():
            if sentimen is None:  # aspek tidak dibahas -> tidak disimpan
                continue
            cur.execute(
                "INSERT INTO hasil_absa (id_ulasan, nama_aspek, sentimen) VALUES (?,?,?)",
                (id_ulasan, aspek, sentimen),
            )

    db.commit()
    return jsonify({
        "message": "Produk berhasil ditambahkan dan dianalisis",
        "id_produk": id_produk,
        "jumlah_ulasan": len(texts),
    }), 201


@app.post("/api/admin/login")
def admin_login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        token = secrets.token_urlsafe(24)
        _active_tokens.add(token)
        return jsonify({"token": token, "username": username})
    return jsonify({"error": "Username atau kata sandi salah"}), 401


@app.post("/api/admin/logout")
def admin_logout():
    auth = request.headers.get("Authorization", "")
    token = auth.replace("Bearer ", "").strip()
    _active_tokens.discard(token)
    return jsonify({"message": "Berhasil keluar"})


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "model_loaded": _model is not None})


if __name__ == "__main__":
    # Pastikan database sudah diisi: jalankan `python import_dataset.py` lebih dulu
    # untuk memuat 99 produk hasil pelabelan. init_db hanya membuat tabel kosong
    # bila belum ada (mis. saat pertama kali dijalankan tanpa import).
    if not os.path.exists(DB_PATH):
        init_db()
        print("Database kosong dibuat. Jalankan `python import_dataset.py` untuk memuat data produk.")
    app.run(host="0.0.0.0", port=5004, debug=True)
