# Brewlytics Prototype

Prototype SaaS untuk konsep Proyek 1. Antarmuka memakai React dan Vite, sedangkan API lokal memakai Node.js dan Express.

## Menjalankan aplikasi

Buka PowerShell di folder ini, lalu jalankan:

    npm install
    npm run dev

Buka http://127.0.0.1:5173. Vite menyediakan antarmuka dan meneruskan permintaan API ke Express di port 4174.

Untuk membuat versi produksi, jalankan `npm run build`, lalu `npm start`.

## Data demo

API membuat 540 transaksi sintetis untuk enam bulan dan tiga outlet contoh. Generator menggunakan seed tetap sehingga angka demo tetap sama setiap kali aplikasi dimulai. Data tersebut tidak membaca dataset atau CSV hasil olahan Proyek 2.

Seluruh angka penjualan, menu, outlet, tren, serta aturan asosiasi hanya menggambarkan cara kerja fitur Brewlytics. Angka itu bukan catatan kedai nyata dan bukan temuan penelitian. Dataset, notebook, serta dashboard analisis data sumber tetap menjadi keluaran Proyek 2.

## Paket langganan

Halaman utama menampilkan Demo / Trial Rp 0, Starter Rp 29 rb/bulan, dan Growth Rp 89 rb/bulan sebagai rancangan harga. Paket berbayar masih berupa konsep; prototype belum memproses pembayaran atau langganan aktif.
