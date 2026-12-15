# Brewlytics: Proyek BI dan konsep SaaS

Repo ini menyatukan bahan Proyek 1 dan Proyek 2: konsep Brewlytics, prototype Streamlit, dataset transaksi, notebook pengolahan data, hasil olahan, dan dashboard Power BI.

## Struktur

- `project-1/docs/`: dokumen konsep startup.
- `project-1/pitch-deck/`: pitch deck HTML versi terbaru.
- `project-1/prototype/`: aplikasi Streamlit dan data dummy sintetis.
- `data/raw/anonymous_transactional_dataset/`: dataset transaksi dan katalog produk asli yang diberikan untuk Proyek 2.
- `data/processed/proyek2/`: CSV bersih, laporan kualitas, dan aturan asosiasi untuk Power BI.
- `project-2/notebooks/`: notebook pembersihan dan Market Basket Analysis.
- `project-2/dashboard/`: file dashboard Power BI dua halaman.

## Proyek 1: menjalankan prototype

Di PowerShell, dari root repo:

```powershell
cd .\project-1\prototype
python -m pip install -r requirements.txt
streamlit run app.py
```

Pilih data dummy POS untuk demonstrasi atau unggah CSV sendiri. Data dummy adalah data sintetis, bukan transaksi bisnis nyata. Dokumen konsep dan pitch deck ada di folder `project-1`.

## Proyek 2: notebook dan dashboard

1. Buka `project-2/notebooks/Proses_Pembersihan_Market_Basket_Fixed.ipynb` di Jupyter atau Google Colab dengan repo tersedia di lingkungan kerja.
2. Notebook mencari CSV sumber di `data/raw/anonymous_transactional_dataset/` dan menulis hasil ke `data/processed/proyek2/`.
3. Buka `project-2/dashboard/Proyek 2_BI.pbix` menggunakan Power BI Desktop. Jika perlu memperbarui data, pilih kembali CSV dari `data/processed/proyek2/` pada pengaturan sumber data.

Topik analisis adalah Market Basket Analysis. Support, confidence, dan lift menjelaskan keterkaitan historis; hasilnya adalah kandidat untuk diuji, bukan bukti bahwa bundling menyebabkan penjualan meningkat. Dataset anonim yang disediakan tidak memuat ID pelanggan atau biaya produk yang memadai untuk analisis pelanggan maupun laba.

## Catatan data

File sumber disalin apa adanya ke `data/raw/`. Nama file keluaran yang ada dipertahankan agar sesuai dengan notebook dan model Power BI. Sumber publik atau tautan asal dataset tidak tercantum dalam folder sumber lokal; tambahkan sitasi asli jika tersedia sebelum pengumpulan.
