import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../services/auth";

export default function Topbar() {
  const { isAuthed, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/");
  }

  return (
    <header className="topbar">
      <div className="container topbar-inner">
        <NavLink to="/" className="brand">
          SW<span>O</span>RD
        </NavLink>
        <nav className="nav-links">
          <NavLink to="/" end>Dashboard</NavLink>
          {isAuthed ? (
            <>
              <NavLink to="/admin/produk">Tambah Produk</NavLink>
              <a onClick={handleLogout} style={{ cursor: "pointer" }}>Keluar</a>
            </>
          ) : (
            <NavLink to="/admin/login">Admin</NavLink>
          )}
        </nav>
      </div>
    </header>
  );
}
