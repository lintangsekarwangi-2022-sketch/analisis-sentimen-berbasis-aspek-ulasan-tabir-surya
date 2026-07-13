"""
Layanan inferensi model IndoBERT untuk ABSA multi-aspek.

Arsitektur model HARUS identik dengan skrip training (train_indobert_absa_v2.py):
satu encoder IndoBERT bersama + 6 head klasifikasi (1 per aspek, 3 kelas).

Keputusan ambang "dibahas / tidak dibahas":
Pada training (Cara B), label TIDAK_DIBAHAS dikeluarkan, sehingga tiap head hanya
mengeluarkan distribusi 3 kelas (POSITIF/NEGATIF/NETRAL) dan SELALU memprediksi
salah satu dari ketiganya. Model ini tidak punya kelas "tidak dibahas".

Konsekuensinya, untuk data BARU (ulasan yang diunggah admin), model akan tetap
memberi label sentimen pada SEMUA aspek, termasuk aspek yang sebenarnya tidak
disinggung ulasan tersebut. Ini keterbatasan nyata dari pendekatan Cara B yang
harus disadari: penentuan "apakah aspek dibahas" tidak dipelajari model.

Sebagai penanganan praktis, kelas ini menyediakan ambang keyakinan (confidence
threshold). Jika probabilitas tertinggi sebuah head < threshold, pasangan
ulasan-aspek dianggap "tidak cukup yakin / kemungkinan tidak dibahas" dan
dikembalikan sebagai None (tidak disimpan). Ini HEURISTIK, bukan klasifikasi
aspek yang dilatih khusus, dan sebaiknya dijelaskan apa adanya di laporan jika
fitur upload-analisis dipakai sebagai bagian dari sistem.
"""

import os

ASPECTS = [
    "Sensasi Produk", "Harga", "Reaksi Kulit",
    "Tekstur Produk", "Tampilan Akhir", "Daya Proteksi",
]
ID2LABEL = {0: "POSITIF", 1: "NEGATIF", 2: "NETRAL"}
NUM_CLASSES = 3
MAX_LEN = 128
CONFIDENCE_THRESHOLD = 0.5  # di bawah ini -> dianggap tidak dibahas (heuristik)


def _build_model_class():
    """Definisikan kelas model hanya saat torch tersedia (impor ditunda)."""
    import torch.nn as nn
    from transformers import AutoModel

    class MultiAspectIndoBERT(nn.Module):
        def __init__(self, model_name, num_aspects, num_classes, dropout=0.2):
            super().__init__()
            self.encoder = AutoModel.from_pretrained(model_name)
            hidden = self.encoder.config.hidden_size
            self.dropout = nn.Dropout(dropout)
            self.heads = nn.ModuleList(
                [nn.Linear(hidden, num_classes) for _ in range(num_aspects)]
            )

        def forward(self, input_ids, attention_mask, token_type_ids=None):
            out = self.encoder(
                input_ids=input_ids,
                attention_mask=attention_mask,
                token_type_ids=token_type_ids,
            )
            pooled = self.dropout(out.last_hidden_state[:, 0, :])
            return [head(pooled) for head in self.heads]

    return MultiAspectIndoBERT


class AspectSentimentModel:
    def __init__(self, model_path, model_name):
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"File model '{os.path.basename(model_path)}' tidak ditemukan di server. "
                "Letakkan file hasil training (indobert_absa_best.pt) di folder backend "
                "agar fitur analisis dapat berjalan. Sistem tidak menghasilkan label palsu "
                "ketika model tidak tersedia."
            )
        import torch
        from transformers import AutoTokenizer
        self._torch = torch
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        ModelClass = _build_model_class()
        self.model = ModelClass(model_name, len(ASPECTS), NUM_CLASSES)
        state = torch.load(model_path, map_location=self.device)
        self.model.load_state_dict(state)
        self.model.to(self.device)
        self.model.eval()

    def predict_batch(self, texts, batch_size=16):
        torch = self._torch
        import torch.nn.functional as F
        results = []
        with torch.no_grad():
            for start in range(0, len(texts), batch_size):
                batch_texts = [str(t) for t in texts[start:start + batch_size]]
                enc = self.tokenizer(
                    batch_texts, truncation=True, padding="max_length",
                    max_length=MAX_LEN, return_tensors="pt",
                )
                enc = {k: v.to(self.device) for k, v in enc.items()}
                logits_list = self.model(
                    enc["input_ids"], enc["attention_mask"], enc.get("token_type_ids")
                )
                probs_list = [F.softmax(l, dim=1) for l in logits_list]
                n = len(batch_texts)
                for i in range(n):
                    row = {}
                    for a_idx, aspek in enumerate(ASPECTS):
                        p = probs_list[a_idx][i]
                        conf, cls = torch.max(p, dim=0)
                        if conf.item() < CONFIDENCE_THRESHOLD:
                            row[aspek] = None
                        else:
                            row[aspek] = ID2LABEL[int(cls.item())]
                    results.append(row)
        return results
