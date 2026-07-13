import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { addProduct } from "../services/api";
import { useAuth } from "../services/auth";

export default function Admin() {
  const { token, adminName, logout } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ nama_produk: "", nama_merek: "", url_femaledaily: "" });
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState(null); // {type, message}
  const [loading, setLoading] = useState(false);
  const fileRef = useRef();

  function update(key, val) {
    setForm((f) => ({ ...f, [key]: val }));
  }

  async function submit() {
    setStatus(null);
    if (!form.nama_produk || !form.nama_merek) {
      setStatus({ type: "error", message: "Nama produk dan merek wajib diisi." });
      return;
    }
    if (!file) {
      setStatus({ type: "error", message: "Unggah file ulasan (CSV/Excel) terlebih dahulu." });
      return;
    }

    const fd = new FormData();
    fd.append("nama_produk", form.nama_produk);
    fd.append("nama_merek", form.nama_merek);
    fd.append("url_femaledaily", form.url_femaledaily);
    fd.append("file", file);

    setLoading(true);
    try {
      const res = await addProduct(fd, token);
      setStatus({
        type: "success",
        message: `${res.message}. ${res.jumlah_ulasan} ulasan dianalisis oleh IndoBERT.`,
      });
      setForm({ nama_produk: "", nama_merek: "", url_femaledaily: "" });
      setFile(null);
      if (fileRef.current) fileRef.current.value = "";
    } catch (e) {
      setStatus({
        type: "error",
        message:
          "Gagal memproses: " + e.message +
          ". Pastikan backend berjalan dan file model IndoBERT tersedia di server.",
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container">
      <section className="hero">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16, flexWrap: "wrap" }}>
          <div>
            <h1>Tambah produk &amp; analisis ulasan</h1>
            <p>
              Unggah file ulasan, lalu sistem menjalankan model IndoBERT di server untuk
              memetakan aspek dan sentimen secara otomatis.
            </p>
          </div>
          <div style={{ textAlign: "right", flexShrink: 0 }}>
            <div style={{ fontSize: 13, color: "var(--ink-500)", marginBottom: 6 }}>
              Masuk sebagai <strong>{adminName || "admin"}</strong>
            </div>
            <button
              onClick={async () => { await logout(); navigate("/"); }}
              style={{ background: "transparent", border: "1px solid var(--sand-200)", borderRadius: 999, padding: "6px 16px", fontSize: 13, fontWeight: 600, cursor: "pointer", color: "var(--ink-700)" }}
            >
              Keluar
            </button>
          </div>
        </div>
      </section>

      <div className="admin-card">
        <div className="alert info">
          File ulasan harus memuat kolom teks bernama <strong>ulasan</strong>,
          <strong> ulasan_text</strong>, <strong>review</strong>, atau <strong>text</strong>.
          Kolom <strong>rating</strong> opsional.
        </div>

        {status && <div className={`alert ${status.type}`}>{status.message}</div>}

        <div className="field">
          <label>Nama produk</label>
          <input type="text" value={form.nama_produk}
            onChange={(e) => update("nama_produk", e.target.value)}
            placeholder="cth. Hydrasoothe Sunscreen Gel SPF45" />
        </div>

        <div className="field">
          <label>Merek</label>
          <input type="text" value={form.nama_merek}
            onChange={(e) => update("nama_merek", e.target.value)}
            placeholder="cth. Azarine" />
        </div>

        <div className="field">
          <label>URL Female Daily (opsional)</label>
          <input type="url" value={form.url_femaledaily}
            onChange={(e) => update("url_femaledaily", e.target.value)}
            placeholder="https://reviews.femaledaily.com/..." />
        </div>

        <div className="field">
          <label>File ulasan (CSV / Excel)</label>
          <div className="dropzone" onClick={() => fileRef.current?.click()}>
            {file ? (
              <strong>{file.name}</strong>
            ) : (
              <>Klik untuk memilih file <strong>.csv</strong> atau <strong>.xlsx</strong></>
            )}
          </div>
          <input ref={fileRef} type="file" accept=".csv,.xlsx,.xls" style={{ display: "none" }}
            onChange={(e) => setFile(e.target.files[0] || null)} />
        </div>

        <button className="btn-primary" onClick={submit} disabled={loading}>
          {loading ? "Menganalisis…" : "Tambah & analisis"}
        </button>
        {loading && (
          <p style={{ fontSize: 13, color: "var(--ink-500)", marginTop: 12 }}>
            Proses inferensi bisa memakan waktu tergantung jumlah ulasan dan apakah server memakai GPU.
          </p>
        )}
      </div>
    </main>
  );
}
