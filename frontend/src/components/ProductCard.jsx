import { useNavigate } from "react-router-dom";

export default function ProductCard({ product }) {
  const navigate = useNavigate();
  const initial = (product.nama_merek || "?").charAt(0).toUpperCase();

  return (
    <article className="card">
      <div className="card-thumb">{initial}</div>
      <div className="card-brand">{product.nama_merek}</div>
      <h3 className="card-name">{product.nama_produk}</h3>
      <div className="card-meta">{product.total_ulasan} ulasan dianalisis</div>
      <div className="card-cta" onClick={() => navigate(`/produk/${product.id_produk}`)}>
        Lihat detail
      </div>
    </article>
  );
}
