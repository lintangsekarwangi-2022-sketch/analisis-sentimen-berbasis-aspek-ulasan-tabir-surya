import { useState } from "react";
import { getAspectReviews } from "../services/api";

function pct(part, total) {
  return total === 0 ? 0 : Math.round((part / total) * 100);
}

const SENTI = [
  { key: "POSITIF", label: "Positif", cls: "pos", color: "var(--pos)" },
  { key: "NEGATIF", label: "Negatif", cls: "neg", color: "var(--neg)" },
  { key: "NETRAL", label: "Netral", cls: "net", color: "var(--net)" },
];

export default function AspectCard({ productId, aspek }) {
  const [open, setOpen] = useState(false);
  const [reviews, setReviews] = useState(null);
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState("POSITIF");

  const { nama_aspek, positif, negatif, netral, total } = aspek;
  const counts = { POSITIF: positif, NEGATIF: negatif, NETRAL: netral };

  async function toggle() {
    const next = !open;
    setOpen(next);
    if (next && reviews === null) {
      setLoading(true);
      try {
        const data = await getAspectReviews(productId, nama_aspek);
        setReviews(data);
      } catch (e) {
        setReviews([]);
      } finally {
        setLoading(false);
      }
    }
  }

  // Saring HANYA ulasan yang sentimennya sama dengan tab aktif.
  const filtered = (reviews || []).filter((r) => r.sentimen === tab);
  const activeSenti = SENTI.find((s) => s.key === tab);

  return (
    <div className={`aspect-card ${open ? "open" : ""}`} onClick={toggle}>
      <div className="aspect-title">
        <span>{nama_aspek}</span>
        <span className="aspect-total">{total} ulasan</span>
      </div>

      <div className="senti-bar">
        <div className="seg-pos" style={{ width: `${pct(positif, total)}%` }} />
        <div className="seg-neg" style={{ width: `${pct(negatif, total)}%` }} />
        <div className="seg-net" style={{ width: `${pct(netral, total)}%` }} />
      </div>
      <div className="senti-legend">
        <span><span className="dot" style={{ background: "var(--pos)" }} />Positif {pct(positif, total)}%</span>
        <span><span className="dot" style={{ background: "var(--neg)" }} />Negatif {pct(negatif, total)}%</span>
        <span><span className="dot" style={{ background: "var(--net)" }} />Netral {pct(netral, total)}%</span>
      </div>

      {open && (
        <div className="review-list" onClick={(e) => e.stopPropagation()}>
          <div className="senti-tabs">
            {SENTI.map((s) => (
              <button
                key={s.key}
                className={`senti-tab ${tab === s.key ? "active" : ""}`}
                style={tab === s.key ? { background: s.color, borderColor: s.color, color: "#fff" } : {}}
                onClick={() => setTab(s.key)}
              >
                {s.label} ({counts[s.key]})
              </button>
            ))}
          </div>

          {/* Bungkus daftar dengan key=tab agar React MELEPAS elemen lama saat
              tab berganti, bukan menggunakannya ulang. Ini mencegah teks ulasan
              dari tab sebelumnya "nyangkut" di tab baru. */}
          <div key={tab}>
            {loading && <div className="spinner" />}
            {!loading && filtered.length === 0 && (
              <div style={{ color: "var(--ink-500)", fontSize: 14, paddingTop: 6 }}>
                Tidak ada ulasan {activeSenti.label.toLowerCase()} untuk aspek ini.
              </div>
            )}
            {!loading && filtered.slice(0, 12).map((r) => (
              <div className="review-item" key={`${r.id_ulasan}-${r.sentimen}`}>
                <span className={`badge ${SENTI.find((s) => s.key === r.sentimen).cls}`}>
                  {SENTI.find((s) => s.key === r.sentimen).label}
                </span>
                <span>{r.ulasan_text}</span>
              </div>
            ))}
            {!loading && filtered.length > 12 && (
              <div style={{ fontSize: 13, color: "var(--ink-500)" }}>
                +{filtered.length - 12} ulasan lainnya
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
