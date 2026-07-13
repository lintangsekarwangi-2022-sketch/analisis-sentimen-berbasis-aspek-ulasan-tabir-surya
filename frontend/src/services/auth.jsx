// Konteks autentikasi admin (level prototipe untuk skripsi).
//
// PENTING: validasi kredensial dilakukan di BACKEND (endpoint /api/admin/login),
// bukan di browser. Backend mengembalikan token sesi yang dipakai untuk
// mengakses endpoint admin (mis. tambah produk). Ini lebih benar daripada
// mencocokkan password di sisi klien.
//
// Penyederhanaan yang disadari: kredensial di backend masih hardcoded dan token
// disimpan di memori (hilang saat refresh / server restart). Cukup untuk
// kebutuhan skripsi; untuk produksi gunakan database user + password ter-hash.

import { createContext, useContext, useState } from "react";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(null);
  const [adminName, setAdminName] = useState("");

  async function login(username, password) {
    try {
      const res = await fetch("/api/admin/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      const data = await res.json();
      if (!res.ok) {
        return { ok: false, message: data.error || "Gagal masuk." };
      }
      setToken(data.token);
      setAdminName(data.username);
      return { ok: true };
    } catch (e) {
      return {
        ok: false,
        message:
          "Tidak dapat menghubungi server. Pastikan backend berjalan di port 5000.",
      };
    }
  }

  async function logout() {
    if (token) {
      try {
        await fetch("/api/admin/logout", {
          method: "POST",
          headers: { Authorization: `Bearer ${token}` },
        });
      } catch (e) {
        /* abaikan */
      }
    }
    setToken(null);
    setAdminName("");
  }

  return (
    <AuthContext.Provider
      value={{ token, adminName, isAuthed: !!token, login, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth harus dipakai di dalam AuthProvider");
  return ctx;
}
