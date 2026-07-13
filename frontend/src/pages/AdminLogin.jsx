import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../services/auth";

export default function AdminLogin() {
  const { login, isAuthed } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const from = location.state?.from || "/admin/produk";

  if (isAuthed) {
    navigate(from, { replace: true });
    return null;
  }

  async function submit(e) {
    e?.preventDefault();
    setError("");
    setLoading(true);
    const res = await login(username, password);
    setLoading(false);
    if (res.ok) {
      navigate(from, { replace: true });
    } else {
      setError(res.message);
    }
  }

  return (
    <main className="container">
      <div className="login-wrap">
        <div className="login-aside">
          <div className="login-aside-inner">
            <div className="login-mark">☀</div>
            <h2>Panel Administrator</h2>
            <p>Kelola data produk tabir surya dan jalankan analisis sentimen IndoBERT atas ulasan yang diunggah.</p>
            <ul className="login-feats">
              <li>Kelola data produk sunscreen</li>
              <li>Unggah ulasan &amp; analisis otomatis</li>
              <li>Pantau hasil sentimen per aspek</li>
            </ul>
          </div>
        </div>

        <form className="login-form" onSubmit={submit}>
          <h1>Masuk</h1>
          <p className="login-sub">Akses khusus administrator SWORD.</p>

          {error && <div className="alert error">{error}</div>}

          <div className="field">
            <label>Username administrator</label>
            <input type="text" value={username} autoComplete="username"
              onChange={(e) => setUsername(e.target.value)} placeholder="admin" />
          </div>

          <div className="field">
            <label>Kata sandi</label>
            <input type="password" value={password} autoComplete="current-password"
              onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" />
          </div>

          <button className="btn-primary" style={{ width: "100%" }} type="submit" disabled={loading}>
            {loading ? "Memeriksa…" : "Masuk ke panel"}
          </button>

          <div className="alert info" style={{ marginTop: 18, marginBottom: 0 }}>
            <strong>Kredensial demo:</strong> admin / sunlytics2026.
            Diverifikasi oleh server — ini gerbang prototipe, bukan autentikasi produksi.
          </div>
        </form>
      </div>
    </main>
  );
}
