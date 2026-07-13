import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { getProductDetail } from "../services/api";
import AspectCard from "../components/AspectCard";

export default function ProductDetail() {
  const { id } = useParams();
  const [data, setData] = useState(null);

  useEffect(() => {
    setData(null);
    getProductDetail(id).then(setData);
  }, [id]);

  if (!data) {
    return (
      <main className="container">
        <div className="spinner" />
      </main>
    );
  }

  if (data.error) {
    return (
      <main className="container">
        <div className="empty">{data.error}</div>
        <Link to="/" className="back-link">← Kembali ke dashboard</Link>
      </main>
    );
  }

  const { produk, total_ulasan, aspek } = data;
  const initial = (produk.nama_merek || "?").charAt(0).toUpperCase();

  // hitung agregat keseluruhan
  const agg = aspek.reduce(
    (acc, a) => {
      acc.pos += a.positif; acc.neg += a.negatif; acc.net += a.netral;
      return acc;
    },
    { pos: 0, neg: 0, net: 0 }
  );
  const totalLabel = agg.pos + agg.neg + agg.net;

  return (
    <main className="container">
      <div className="detail-head">
        <div className="detail-thumb">{initial}</div>
        <div>
          <div className="detail-brand">{produk.nama_merek}</div>
          <h1 className="detail-name">{produk.nama_produk}</h1>
          {produk.url_femaledaily && (
            <a href={produk.url_femaledaily} target="_blank" rel="noreferrer"
               style={{ fontSize: 14, color: "var(--indigo-600)", fontWeight: 500 }}>
              Lihat produk di Female Daily ↗
            </a>
          )}
          <div>
            <span className="stat-pill">{total_ulasan} ulasan dianalisis</span>
            {totalLabel > 0 && (
              <span className="stat-pill" style={{ marginLeft: 8 }}>
                {Math.round((agg.pos / totalLabel) * 100)}% sentimen positif
              </span>
            )}
          </div>
        </div>
      </div>

      <div className="section-label">Analisis Sentimen Berbasis Aspek</div>
      <p style={{ color: "var(--ink-500)", fontSize: 14, marginBottom: 16 }}>
        Klik salah satu aspek untuk melihat ulasan yang membahasnya.
      </p>

      {aspek.length === 0 ? (
        <div className="empty">Belum ada hasil analisis aspek untuk produk ini.</div>
      ) : (
        <div className="aspect-grid">
          {aspek.map((a) => (
            <AspectCard key={a.nama_aspek} productId={produk.id_produk} aspek={a} />
          ))}
        </div>
      )}

      <Link to="/" className="back-link">← Kembali ke dashboard</Link>
    </main>
  );
}
