// Lapisan akses API. Memanggil backend Flask (/api/*).
// Jika backend tidak tersedia (mis. saat demo frontend saja), otomatis
// memakai data dummy lokal supaya UI tetap bisa ditelusuri.

import { DUMMY_PRODUCTS, dummyDetail, dummyAspectReviews } from "../data/dummyData";

const USE_BACKEND_FIRST = true;

async function tryFetch(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `HTTP ${res.status}`);
  }
  return res.json();
}

export async function getProducts() {
  if (USE_BACKEND_FIRST) {
    try {
      return await tryFetch("/api/products");
    } catch (e) {
      console.warn("Backend tidak tersedia, memakai data dummy:", e.message);
    }
  }
  return DUMMY_PRODUCTS;
}

export async function getProductDetail(id) {
  if (USE_BACKEND_FIRST) {
    try {
      return await tryFetch(`/api/products/${id}`);
    } catch (e) {
      console.warn("Backend tidak tersedia, memakai data dummy:", e.message);
    }
  }
  return dummyDetail(id);
}

export async function getAspectReviews(productId, aspek) {
  if (USE_BACKEND_FIRST) {
    try {
      return await tryFetch(
        `/api/products/${productId}/aspek/${encodeURIComponent(aspek)}`
      );
    } catch (e) {
      console.warn("Backend tidak tersedia, memakai data dummy:", e.message);
    }
  }
  return dummyAspectReviews(productId, aspek);
}

export async function addProduct(formData, token) {
  // Ini WAJIB memanggil backend sungguhan — tidak ada fallback dummy,
  // karena analisis IndoBERT hanya bisa dijalankan di server.
  // Token admin dikirim di header Authorization.
  return tryFetch("/api/admin/products", {
    method: "POST",
    body: formData,
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
}
