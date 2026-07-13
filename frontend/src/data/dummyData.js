// Data dummy untuk mode demo frontend (tanpa backend).
// Angka-angka di sini hanya ilustrasi UI, BUKAN hasil analisis nyata.

const ASPECTS = ["Sensasi Produk", "Harga", "Reaksi Kulit", "Tekstur Produk", "Tampilan Akhir", "Daya Proteksi"];

export const DUMMY_PRODUCTS = [
  { id_produk: 1, nama_produk: "Hydrasoothe Sunscreen Gel SPF45", nama_merek: "Azarine", total_ulasan: 184, gambar_produk: "" },
  { id_produk: 2, nama_produk: "UV Mild Milk SPF25", nama_merek: "Skin Aqua", total_ulasan: 142, gambar_produk: "" },
  { id_produk: 3, nama_produk: "UV Shield Essential Sunscreen Gel SPF35", nama_merek: "Wardah", total_ulasan: 167, gambar_produk: "" },
  { id_produk: 4, nama_produk: "Sun Battle SPF45 PA+++", nama_merek: "Emina", total_ulasan: 98, gambar_produk: "" },
  { id_produk: 5, nama_produk: "UV Aqua Rich Watery Essence SPF50", nama_merek: "Biore", total_ulasan: 203, gambar_produk: "" },
  { id_produk: 6, nama_produk: "Holyshield Sunscreen Comfort Corrector SPF50", nama_merek: "Somethinc", total_ulasan: 156, gambar_produk: "" },
];

function seededRand(seed) {
  let x = Math.sin(seed) * 10000;
  return x - Math.floor(x);
}

export function dummyDetail(id) {
  const prod = DUMMY_PRODUCTS.find((p) => p.id_produk === Number(id)) || DUMMY_PRODUCTS[0];
  const aspek = ASPECTS.map((nama, i) => {
    const base = Math.floor(seededRand(id * 10 + i) * 120) + 20;
    const pos = Math.floor(base * (0.45 + seededRand(id + i) * 0.3));
    const neg = Math.floor(base * (0.2 + seededRand(id * 2 + i) * 0.25));
    const net = Math.max(0, base - pos - neg);
    return { nama_aspek: nama, positif: pos, negatif: neg, netral: net, total: pos + neg + net };
  });
  return { produk: prod, total_ulasan: prod.total_ulasan, aspek };
}

const SAMPLE = {
  POSITIF: [
    "Teksturnya ringan dan cepat meresap, nyaman dipakai harian",
    "Suka banget sama produk ini, ga bikin kulit kering",
    "Worth it banget buat harganya, bakal repurchase",
  ],
  NEGATIF: [
    "Bikin breakout di area pipi setelah seminggu pakai",
    "Whitecast-nya kerasa banget dan susah hilang",
    "Di kulit berminyak malah makin berminyak",
  ],
  NETRAL: [
    "Biasa aja sih, ga ada yang istimewa tapi ga jelek juga",
    "Standar untuk sunscreen di range harga ini",
  ],
};

export function dummyAspectReviews(productId, aspek) {
  const d = dummyDetail(productId).aspek.find((a) => a.nama_aspek === aspek);
  if (!d) return [];
  const out = [];
  ["POSITIF", "NEGATIF", "NETRAL"].forEach((s) => {
    const n = Math.min(d[s.toLowerCase()], 4);
    for (let i = 0; i < n; i++) {
      out.push({
        ulasan_text: SAMPLE[s][i % SAMPLE[s].length],
        rating: s === "POSITIF" ? 5 : s === "NEGATIF" ? 2 : 3,
        sentimen: s,
      });
    }
  });
  return out;
}
