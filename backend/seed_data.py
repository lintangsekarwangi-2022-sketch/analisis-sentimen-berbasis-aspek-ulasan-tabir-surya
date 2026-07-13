"""
Seed data dummy untuk demo frontend tanpa perlu menjalankan model.

Mengisi beberapa produk tabir surya beserta hasil ABSA contoh, sehingga halaman
dashboard dan detail produk bisa diuji walau file model belum tersedia.

Jalankan: python seed_data.py
"""

import os
import sqlite3
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "sword.db")

ASPECTS = ["Sensasi Produk", "Harga", "Reaksi Kulit",
           "Tekstur Produk", "Tampilan Akhir", "Daya Proteksi"]
SENTIMENTS = ["POSITIF", "NEGATIF", "NETRAL"]

PRODUCTS = [
    ("Azarine", "Hydrasoothe Sunscreen Gel SPF45", "https://reviews.femaledaily.com/"),
    ("Skin Aqua", "UV Mild Milk SPF25", "https://reviews.femaledaily.com/"),
    ("Wardah", "UV Shield Essential Sunscreen Gel SPF35", "https://reviews.femaledaily.com/"),
    ("Emina", "Sun Battle SPF45 PA+++", "https://reviews.femaledaily.com/"),
    ("Biore", "UV Aqua Rich Watery Essence SPF50", "https://reviews.femaledaily.com/"),
    ("Somethinc", "Holyshield Sunscreen Comfort Corrector SPF50", "https://reviews.femaledaily.com/"),
]

SAMPLE_REVIEWS = [
    "Teksturnya ringan banget dan cepat meresap, ga lengket sama sekali",
    "Bikin breakout di pipi, padahal kulit aku ga sensitif biasanya",
    "Whitecast lumayan kerasa pas awal pakai tapi hilang setelah beberapa menit",
    "Harganya terjangkau buat kualitas sebagus ini, pasti repurchase",
    "Di kulit berminyak jadi makin berminyak, kurang cocok",
    "Finish-nya matte dan bikin wajah keliatan lebih cerah",
    "Proteksinya bagus, dipakai outdoor seharian ga gosong",
    "Baunya agak menyengat alkohol, kurang nyaman dipakai",
]


def seed():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    db = sqlite3.connect(DB_PATH)
    db.executescript(
        """
        CREATE TABLE merek (id_merek INTEGER PRIMARY KEY AUTOINCREMENT, nama_merek TEXT NOT NULL UNIQUE);
        CREATE TABLE produk (id_produk INTEGER PRIMARY KEY AUTOINCREMENT, id_merek INTEGER, nama_produk TEXT,
            gambar_produk TEXT, url_femaledaily TEXT, FOREIGN KEY (id_merek) REFERENCES merek(id_merek));
        CREATE TABLE ulasan (id_ulasan INTEGER PRIMARY KEY AUTOINCREMENT, id_produk INTEGER, ulasan_text TEXT,
            rating REAL, FOREIGN KEY (id_produk) REFERENCES produk(id_produk));
        CREATE TABLE hasil_absa (id INTEGER PRIMARY KEY AUTOINCREMENT, id_ulasan INTEGER, nama_aspek TEXT,
            sentimen TEXT, FOREIGN KEY (id_ulasan) REFERENCES ulasan(id_ulasan));
        """
    )
    cur = db.cursor()
    random.seed(42)

    for merek, produk, url in PRODUCTS:
        cur.execute("INSERT OR IGNORE INTO merek (nama_merek) VALUES (?)", (merek,))
        id_merek = cur.execute("SELECT id_merek FROM merek WHERE nama_merek=?", (merek,)).fetchone()[0]
        cur.execute(
            "INSERT INTO produk (id_merek, nama_produk, gambar_produk, url_femaledaily) VALUES (?,?,?,?)",
            (id_merek, produk, "", url),
        )
        id_produk = cur.lastrowid

        n_ulasan = random.randint(80, 200)
        for _ in range(n_ulasan):
            text = random.choice(SAMPLE_REVIEWS)
            rating = random.randint(1, 5)
            cur.execute(
                "INSERT INTO ulasan (id_produk, ulasan_text, rating) VALUES (?,?,?)",
                (id_produk, text, rating),
            )
            id_ulasan = cur.lastrowid
            # tiap ulasan membahas 2-4 aspek acak
            for aspek in random.sample(ASPECTS, random.randint(2, 4)):
                # distribusi sentimen condong positif (mirip data asli)
                sentimen = random.choices(SENTIMENTS, weights=[60, 35, 5])[0]
                cur.execute(
                    "INSERT INTO hasil_absa (id_ulasan, nama_aspek, sentimen) VALUES (?,?,?)",
                    (id_ulasan, aspek, sentimen),
                )

    db.commit()
    db.close()
    print(f"Seed selesai. Database dibuat di {DB_PATH}")


if __name__ == "__main__":
    seed()
