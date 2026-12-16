# Brewlytics Prototype

Prototype SaaS untuk konsep Proyek 1. Aplikasi memakai React dan Vite untuk antarmuka, serta Node.js dan Express untuk API. Aplikasi membaca data transaksi Proyek 2 dan tidak memakai data sintetis.

## Menjalankan aplikasi

Pastikan folder data/processed/proyek2 di root repo sudah berisi CSV hasil notebook Proyek 2. Buka PowerShell pada folder prototype, lalu jalankan:

    npm install
    npm run dev

Buka http://127.0.0.1:5173. Vite menyediakan antarmuka dan meneruskan permintaan API ke server lokal Express di port 4174.

Untuk membuat versi produksi, jalankan:

    npm run build
    npm start

## Data yang digunakan

API membaca file hasil olahan notebook yang sama dengan Proyek 2:

- data/processed/proyek2/transactions_clean.csv untuk tanggal, outlet, nilai transaksi, dan nomor struk.
- data/processed/proyek2/transaction_items_clean.csv untuk menu dan kategori pada setiap struk.
- data/processed/proyek2/products_clean.csv untuk katalog produk.

Filter tanggal dan outlet memperbarui ringkasan, tren, peringkat menu, dan aturan asosiasi. Nilai penjualan dihitung satu kali per struk. Tabel item tidak mempunyai nilai penjualan aktual per menu, sehingga peringkat menu menunjukkan kemunculan dalam struk, bukan omzet atau laba.

Prototype menampilkan data akademik Proyek 2. Dataset tidak menyediakan ID pelanggan yang konsisten dan tidak membuktikan bahwa promosi menyebabkan perubahan penjualan. Aturan asosiasi memakai minimal lima struk bersama dan perlu ditafsirkan bersama nilai support, confidence, serta lift.

## Paket langganan

Halaman utama menampilkan Demo / Trial seharga Rp 0, Starter seharga Rp 29 rb/bulan, dan Growth seharga Rp 89 rb/bulan. Harga Starter dan Growth adalah asumsi rancangan konsep. Prototype belum mengaktifkan pembayaran atau pengelolaan langganan.

## Atribusi dataset

Engel, M. M., Lumban Gaol, F., Kurniawan, A., & Budiharto, W. (2025). *Anonymous Transactional Dataset* (Version 1). Mendeley Data. https://doi.org/10.17632/kcgf45y24m.1. Halaman dataset mencantumkan lisensi CC BY 4.0. Pertahankan atribusi saat membagikan data atau hasil olahannya.
