# Brewlytics: Proyek BI dan konsep SaaS

Repo ini menyatukan konsep Brewlytics, prototype SaaS Proyek 1, dataset transaksi, notebook pengolahan data, hasil olahan, dan dashboard Power BI Proyek 2.

## Struktur

- project-1/docs: dokumen konsep startup.
- project-1/pitch-deck: pitch deck HTML versi terbaru.
- project-1/prototype: antarmuka React/Vite dan API Node.js/Express.
- data/raw/anonymous_transactional_dataset: dataset transaksi dan katalog produk sumber.
- data/processed/proyek2: CSV bersih, laporan kualitas, dan aturan asosiasi.
- project-2/notebooks: notebook pembersihan dan Market Basket Analysis.
- project-2/dashboard: dashboard Power BI dua halaman.

## Proyek 1: menjalankan prototype

Di PowerShell, buka folder project-1/prototype, lalu jalankan:

    npm install
    npm run dev

Buka http://127.0.0.1:5173. Antarmuka React/Vite berjalan di port 5173. API Express berjalan di port 4174 dan membaca data olahan Proyek 2. Prototype tidak menggunakan data dummy.

Untuk versi produksi, jalankan npm run build lalu npm start dari folder prototype.

Prototype membaca transactions_clean.csv, transaction_items_clean.csv, dan products_clean.csv di data/processed/proyek2. Jika CSV hasil olahan belum ada, jalankan notebook Proyek 2 terlebih dahulu.

## Proyek 2: notebook dan dashboard

1. Buka notebook Proses_Pembersihan_Market_Basket_Fixed.ipynb dalam project-2/notebooks di Jupyter atau Google Colab.
2. Notebook membaca data sumber dari data/raw/anonymous_transactional_dataset dan menyimpan hasilnya di data/processed/proyek2.
3. Buka Proyek 2_BI.pbix di project-2/dashboard menggunakan Power BI Desktop. Jika perlu memperbarui data, pilih kembali CSV dari data/processed/proyek2 pada pengaturan sumber data.

Topik analisis adalah Market Basket Analysis. Support, confidence, dan lift menjelaskan keterkaitan historis; hasilnya adalah kandidat untuk diuji, bukan bukti bahwa bundling menyebabkan penjualan meningkat. Dataset tidak menyediakan ID pelanggan yang konsisten atau nilai penjualan aktual tiap menu.

## Catatan data dan atribusi

File sumber disalin apa adanya ke data/raw/. Hasil olahan mengikuti struktur yang digunakan notebook dan model Power BI. Sumber dataset: Engel, M. M., Lumban Gaol, F., Kurniawan, A., & Budiharto, W. (2025). *Anonymous Transactional Dataset* (Version 1). Mendeley Data. https://doi.org/10.17632/kcgf45y24m.1. Dataset mencakup transaksi POS UMKM makanan dan minuman di Indonesia untuk Januari-September 2025. Halaman dataset mencantumkan lisensi CC BY 4.0. Pertahankan atribusi saat membagikan data atau hasil olahannya.
