"""
Import dataset hasil pelabelan (99 produk, 5.119 ulasan) ke database.

File sumber: dataset.xlsx (sheet PELABELAN) dengan kolom:
No, review_id, brand_name, product_name, rating, text,
Sensasi Produk, Harga, Reaksi Kulit, Tekstur Produk, Tampilan Akhir, Daya Proteksi

Tiap sel aspek berisi POSITIF / NEGATIF / NETRAL / TIDAK DIBAHAS.
Yang "TIDAK DIBAHAS" tidak disimpan ke tabel hasil_absa (sesuai BAB 3.3.6).

Jalankan sekali: python import_dataset.py
"""

import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "sword.db")
DATASET_PATH = os.path.join(BASE_DIR, "dataset.xlsx")

ASPECTS = ["Sensasi Produk", "Harga", "Reaksi Kulit",
           "Tekstur Produk", "Tampilan Akhir", "Daya Proteksi"]
VALID_SENTIMENTS = {"POSITIF", "NEGATIF", "NETRAL"}


def init_schema(db):
    db.executescript(
        """
        DROP TABLE IF EXISTS hasil_absa;
        DROP TABLE IF EXISTS ulasan;
        DROP TABLE IF EXISTS produk;
        DROP TABLE IF EXISTS merek;

        CREATE TABLE merek (
            id_merek INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_merek TEXT NOT NULL UNIQUE
        );
        CREATE TABLE produk (
            id_produk INTEGER PRIMARY KEY AUTOINCREMENT,
            id_merek INTEGER NOT NULL,
            nama_produk TEXT NOT NULL,
            gambar_produk TEXT,
            url_femaledaily TEXT,
            FOREIGN KEY (id_merek) REFERENCES merek(id_merek)
        );
        CREATE TABLE ulasan (
            id_ulasan INTEGER PRIMARY KEY AUTOINCREMENT,
            id_produk INTEGER NOT NULL,
            ulasan_text TEXT NOT NULL,
            rating REAL,
            FOREIGN KEY (id_produk) REFERENCES produk(id_produk)
        );
        CREATE TABLE hasil_absa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_ulasan INTEGER NOT NULL,
            nama_aspek TEXT NOT NULL,
            sentimen TEXT NOT NULL,
            FOREIGN KEY (id_ulasan) REFERENCES ulasan(id_ulasan)
        );
        CREATE INDEX idx_ulasan_produk ON ulasan(id_produk);
        CREATE INDEX idx_absa_ulasan ON hasil_absa(id_ulasan);
        """
    )


def main():
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(
            f"dataset.xlsx tidak ditemukan di {BASE_DIR}. "
            "Letakkan file hasil pelabelan (sheet PELABELAN) di folder backend dengan nama dataset.xlsx."
        )

    df = pd.read_excel(DATASET_PATH, sheet_name="PELABELAN")
    df = df.dropna(subset=["product_name", "text"]).reset_index(drop=True)

    db = sqlite3.connect(DB_PATH)
    init_schema(db)
    cur = db.cursor()

    merek_cache = {}
    produk_cache = {}

    n_ulasan = 0
    n_absa = 0

    for _, row in df.iterrows():
        brand = str(row["brand_name"]).strip()
        product = str(row["product_name"]).strip()

        # merek
        if brand not in merek_cache:
            cur.execute("INSERT OR IGNORE INTO merek (nama_merek) VALUES (?)", (brand,))
            merek_cache[brand] = cur.execute(
                "SELECT id_merek FROM merek WHERE nama_merek=?", (brand,)
            ).fetchone()[0]
        id_merek = merek_cache[brand]

        # produk (unik per kombinasi merek+nama)
        pkey = (brand, product)
        if pkey not in produk_cache:
            cur.execute(
                "INSERT INTO produk (id_merek, nama_produk, gambar_produk, url_femaledaily) VALUES (?,?,?,?)",
                (id_merek, product, "", "https://reviews.femaledaily.com/"),
            )
            produk_cache[pkey] = cur.lastrowid
        id_produk = produk_cache[pkey]

        # ulasan
        try:
            rating = float(row["rating"]) if pd.notna(row["rating"]) else None
        except (ValueError, TypeError):
            rating = None
        cur.execute(
            "INSERT INTO ulasan (id_produk, ulasan_text, rating) VALUES (?,?,?)",
            (id_produk, str(row["text"]), rating),
        )
        id_ulasan = cur.lastrowid
        n_ulasan += 1

        # hasil absa per aspek (skip TIDAK DIBAHAS / kosong)
        for aspek in ASPECTS:
            val = row.get(aspek)
            if pd.isna(val):
                continue
            sentimen = str(val).strip().upper()
            if sentimen not in VALID_SENTIMENTS:
                continue
            cur.execute(
                "INSERT INTO hasil_absa (id_ulasan, nama_aspek, sentimen) VALUES (?,?,?)",
                (id_ulasan, aspek, sentimen),
            )
            n_absa += 1

    db.commit()

    n_produk = cur.execute("SELECT COUNT(*) FROM produk").fetchone()[0]
    n_merek = cur.execute("SELECT COUNT(*) FROM merek").fetchone()[0]
    db.close()

    print("Import selesai.")
    print(f"  Merek         : {n_merek}")
    print(f"  Produk        : {n_produk}")
    print(f"  Ulasan        : {n_ulasan}")
    print(f"  Pasangan ABSA : {n_absa}")
    print(f"  Database      : {DB_PATH}")


if __name__ == "__main__":
    main()
