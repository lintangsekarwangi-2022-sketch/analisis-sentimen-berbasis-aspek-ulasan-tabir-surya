# SWORD — Sistem Visualisasi ABSA Produk Tabir Surya

Aplikasi web full-stack untuk memvisualisasikan hasil Aspect-Based Sentiment
Analysis (ABSA) ulasan produk tabir surya, dengan dua peran:

- **User**: melihat dashboard 99 produk, membuka detail produk, dan menelusuri
  sentimen per aspek beserta contoh ulasannya.
- **Admin**: login lebih dulu, lalu menambah produk baru dengan mengunggah file
  ulasan (CSV/Excel) yang dianalisis IndoBERT di server.

## Struktur

```
sword-web/
├── backend/                    # API Flask + inferensi IndoBERT
│   ├── app.py                  # endpoint REST + auth admin + database SQLite
│   ├── model_service.py        # loader & inferensi model IndoBERT (lazy import torch)
│   ├── import_dataset.py       # impor 99 produk hasil pelabelan ke database  <-- JALANKAN INI
│   ├── seed_data.py            # (opsional) data dummy bila tak punya dataset
│   ├── dataset.xlsx            # hasil pelabelan (sheet PELABELAN) — sumber data produk
│   ├── requirements.txt
│   └── indobert_absa_best.pt   # (LETAKKAN SENDIRI — hanya perlu utk fitur tambah produk)
└── frontend/                   # React (Vite) multi-file
    ├── src/
    │   ├── pages/              # Dashboard, ProductDetail, AdminLogin, Admin
    │   ├── components/         # Topbar, ProductCard, AspectCard, RequireAuth
    │   ├── services/          # api.js (akses API), auth.jsx (sesi admin)
    │   └── data/dummyData.js  # fallback bila backend mati
    └── package.json
```

## Penting

1. **IndoBERT jalan di server, bukan browser.** Model PyTorch (~500 MB) butuh
   Python untuk inferensi. Browser tidak bisa menjalankannya. Karena itu fitur
   "admin unggah CSV → analisis" WAJIB lewat backend Flask.

2. **Data 99 produk sudah dihitung sebelumnya.** Web hanya MENAMPILKAN hasil
   pelabelan yang ada di `dataset.xlsx`. IndoBERT hanya dijalankan ulang saat
   admin menambah produk BARU. Jadi untuk menjalankan dashboard, kamu TIDAK
   perlu file model — cukup `import_dataset.py`.

3. **Login admin disederhanakan** (username/password hardcoded di `app.py`:
   `admin` / `sunlytics2026`). Ini bukan keamanan produksi, dan sudah diberi
   komentar jelas di kode. Cukup untuk skripsi yang fokusnya pada ABSA.

## Cara menjalankan

### 1. Backend

```bash
cd backend
pip install -r requirements.txt

# Muat 99 produk dari dataset.xlsx ke database (jalankan sekali):
python import_dataset.py

# Jalankan server:
python app.py            # http://localhost:5000
```

Untuk fitur tambah produk (analisis IndoBERT), letakkan `indobert_absa_best.pt`
di folder backend sebelum menjalankan. Tanpa model, dashboard & detail tetap
berfungsi; hanya fitur tambah-produk yang mengembalikan error jelas (bukan label palsu).

### 2. Frontend

```bash
cd frontend
npm install
npm run dev              # http://localhost:5173
```

Frontend mem-proxy `/api` ke backend. Bila backend mati, frontend jatuh ke data
dummy agar UI tetap bisa ditelusuri (kecuali fitur admin yang butuh server).

## Alur pemakaian

- Buka `http://localhost:5173` → dashboard menampilkan 99 produk (12 per halaman).
- Klik produk → halaman detail menampilkan kartu per aspek dengan bar sentimen.
- Klik salah satu aspek → muncul daftar ulasan yang membahas aspek itu, diberi
  badge Positif/Negatif/Netral.
- Klik **Admin** di navigasi → halaman login. Masuk dengan `admin` / `sunlytics2026`.
- Setelah login → halaman tambah produk: isi nama produk & merek, unggah file
  ulasan (kolom teks bernama `ulasan`/`ulasan_text`/`review`/`text`), klik
  "Tambah & analisis". Server menjalankan IndoBERT dan menyimpan hasilnya.

## Catatan untuk laporan skripsi

- Struktur database (merek, produk, ulasan, hasil_absa) mengikuti PDM BAB 3.4.3.
- Total pasangan ABSA hasil impor = 13.786, konsisten dengan Tabel 4.9 di naskah.
- Heuristik "aspek dibahas / tidak" pada analisis data BARU memakai ambang
  keyakinan (lihat `model_service.py`). Ini keterbatasan pendekatan Cara B
  (model tak dilatih khusus mendeteksi keberadaan aspek) dan sebaiknya
  dijelaskan apa adanya bila fitur upload dipakai.
