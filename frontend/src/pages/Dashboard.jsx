import { useEffect, useState, useMemo } from "react";
import { getProducts } from "../services/api";
import ProductCard from "../components/ProductCard";

const PER_PAGE = 12;

export default function Dashboard() {
  const [products, setProducts] = useState(null);
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);

  useEffect(() => {
    getProducts().then(setProducts);
  }, []);

  const filtered = useMemo(() => {
    const q = query.toLowerCase();
    return (products || []).filter(
      (p) =>
        p.nama_produk.toLowerCase().includes(q) ||
        p.nama_merek.toLowerCase().includes(q)
    );
  }, [products, query]);

  // reset ke halaman 1 setiap kali pencarian berubah
  useEffect(() => setPage(1), [query]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PER_PAGE));
  const start = (page - 1) * PER_PAGE;
  const pageItems = filtered.slice(start, start + PER_PAGE);

  return (
    <main className="container">
      <section className="hero">
        <h1>Apa yang sebenarnya dikatakan pengguna tentang tabir surya?</h1>
        <p>
          Telusuri ulasan produk tabir surya yang telah dianalisis per aspek —
          dari reaksi kulit sampai daya proteksi — bukan sekadar bintang rata-rata.
        </p>
        <div className="search-bar">
          <input
            type="text"
            placeholder="Cari nama produk atau merek…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
      </section>

      <div className="section-label">
        Daftar Produk{products ? ` (${filtered.length})` : ""}
      </div>

      {!products && <div className="spinner" />}
      {products && filtered.length === 0 && (
        <div className="empty">Tidak ada produk yang cocok dengan pencarianmu.</div>
      )}
      {products && filtered.length > 0 && (
        <>
          <div className="grid">
            {pageItems.map((p) => (
              <ProductCard key={p.id_produk} product={p} />
            ))}
          </div>

          {totalPages > 1 && (
            <div className="pagination">
              <button
                className="page-btn"
                disabled={page === 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                ‹ Sebelumnya
              </button>
              <span className="page-info">
                Halaman {page} dari {totalPages}
              </span>
              <button
                className="page-btn"
                disabled={page === totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              >
                Berikutnya ›
              </button>
            </div>
          )}
        </>
      )}
    </main>
  );
}
