import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./services/auth";
import Topbar from "./components/Topbar";
import RequireAuth from "./components/RequireAuth";
import Dashboard from "./pages/Dashboard";
import ProductDetail from "./pages/ProductDetail";
import AdminLogin from "./pages/AdminLogin";
import Admin from "./pages/Admin";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Topbar />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/produk/:id" element={<ProductDetail />} />
          <Route path="/admin/login" element={<AdminLogin />} />
          <Route
            path="/admin/produk"
            element={
              <RequireAuth>
                <Admin />
              </RequireAuth>
            }
          />
          {/* /admin lama diarahkan ke login agar tidak langsung ke tambah produk */}
          <Route path="/admin" element={<AdminLogin />} />
        </Routes>
        <footer className="container" style={{ padding: "48px 24px", color: "var(--ink-500)", fontSize: 13 }}>
          SWORD — Sistem Visualisasi ABSA Produk Tabir Surya · Female Daily
        </footer>
      </BrowserRouter>
    </AuthProvider>
  );
}
