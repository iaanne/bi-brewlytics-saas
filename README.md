# Brewlytics — Smart Coffee Shop Analytics

SaaS analitik untuk UMKM F&B (kopi) di Surabaya. Proyek 1 (SaaS) + Proyek 2 (Dashboard MBA) — Business Intelligence, Semester 5.

## Struktur

- `backend/` — FastAPI + SQLAlchemy + Apriori (mlxtend)
- `frontend/` — Next.js 14 + Tailwind + Recharts

## Menjalankan

Backend:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API: http://localhost:8000 (docs: /docs)

Frontend:
```bash
cd frontend
npm install
npm run dev
```
App: http://localhost:3000

## Flow
1. Upload CSV transaksi (kolom: transaction_id, date, product; opsional outlet, qty, price)
2. Dashboard: KPI, tren penjualan, top produk, revenue per outlet
3. Analytics: association rules (Apriori) + RFM proxy
4. Recommendations: promo, placement, insight per outlet

## Data Pipeline

Modul `backend/app/services/pipeline.py` menjalankan 4 tahap dan mengembalikan laporan per tahap:

| Tahap | Yang dilakukan |
|---|---|
| Ingest | Baca CSV, hitung baris & kolom |
| Validasi | Cek kolom wajib, tambah kolom opsional default, parse tanggal |
| Cleaning | Buang tanggal invalid, drop duplikat (satu produk per transaksi), normalisasi teks, paksa tipe numerik |
| Transform | Hitung `revenue = qty * price`, tetapkan tipe final |

Setiap upload menyimpan hasil ke tabel `pipeline_runs` (riwayat: `GET /api/upload/runs`). Upload bersifat idempoten per user: data lama diganti data baru.

## Auth

- Register/login lewat JWT (`POST /api/auth/register`, `POST /api/auth/login`).
- Semua endpoint data (upload, dashboard, analytics, recommendations) butuh header `Authorization: Bearer <token>`.
- Halaman dashboard/analytics/recommendations/upload otomatis mengarah ke `/login` kalau belum ada sesi.

## Dataset

Berkas Mendeley asli (53.820 transaksi / 96 produk / 3 outlet) tidak ada di repo. Skrip `backend/scripts/generate_dataset.py` membuat dataset **sintetis** dengan bentuk sama untuk uji pipeline dan model, plus sedikit data kotor (duplikat, tanggal salah, harga negatif).

```bash
cd backend
python -m scripts.generate_dataset      # tulis data/transactions.csv
python -m scripts.load_dataset          # jalankan pipeline + isi DB
```

`load_dataset` membuat user demo: `demo@brewlytics.id`. Atur password melalui variabel lingkungan `DEMO_PASSWORD` sebelum menjalankan skrip. Ganti berkas CSV Mendeley di `backend/data/transactions.csv` lalu jalankan ulang `load_dataset` untuk memakai data asli.

## Docker

```bash
docker compose up --build
```

- Backend: http://localhost:8000
- Frontend: http://localhost:3000
- DB SQLite tersimpan di volume `backend-instance`.

## Tim
- Jimly, Elias: Data & ML + Dashboard
- Nad: Dashboard + Frontend/UI
- Ian: Backend + Frontend