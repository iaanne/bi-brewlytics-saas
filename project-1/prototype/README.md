# Brewlytics Prototype

Prototype Streamlit untuk menunjukkan bagaimana data kasir dapat diubah menjadi ringkasan penjualan, performa menu, pola menu yang dibeli bersama, dan rancangan evaluasi promo.

## Menjalankan prototype

Di Windows, buka PowerShell pada folder ini lalu jalankan:

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

Browser akan membuka aplikasi lokal. Pilih **Data dummy POS** untuk demo atau **Unggah CSV** untuk mencoba ekspor transaksi milik sendiri.

## Isi folder

- `../pitch-deck/Brewlytics_Pitch_Deck_v3.html`: pitch deck terbaru.
- `../docs/Brewlytics_Konsep_Startup_Dikembangkan.docx`: dokumen konsep terbaru.
- `app.py`: aplikasi prototype Streamlit.
- `data/dummy_pos_transactions.csv`: data sintetis bergaya ekspor POS.
- `generate_dummy.py`: skrip pembuat ulang data dummy.

## Struktur data dummy

CSV memakai format umum ekspor kasir: **satu baris per item dalam struk**, dengan nomor struk, waktu transaksi, outlet, kasir, SKU, nama produk, kategori, kuantitas, harga satuan, nilai kotor, diskon, penjualan bersih, pajak, total, metode pembayaran, dan label promo. Data ini seluruhnya sintetis untuk demo, bukan catatan transaksi bisnis nyata.

## Unggah CSV sendiri

Prototype mencoba mengenali beberapa nama kolom umum, misalnya `receipt_number` / `transaction_id`, `date` / `transaction_datetime`, `product_name` / `item`, `quantity` / `qty`, `net_sales` / `total_amount`, serta `outlet` / `branch`. Format yang paling disarankan adalah satu baris per item transaksi. Jangan unggah data pribadi pelanggan.

## Batas prototype

Analisis menu bersama menggunakan nomor struk sebagai keranjang transaksi. Nilai support, confidence, dan lift menggambarkan pola historis, bukan bukti sebab-akibat. Perbandingan label promo bersifat deskriptif dan tidak membuktikan promo menyebabkan perubahan. Analisis laba memerlukan data biaya produk yang belum disediakan.

## Status konsep untuk Proyek 1

Brewlytics adalah konsep hipotetis. Tim belum melakukan riset pasar, wawancara pelanggan, uji harga, atau peluncuran. Angka pelanggan, ARPU, dan ARR di deck adalah simulasi, bukan ukuran pasar, hasil penjualan, atau ramalan. Pembagian Anggota A–D adalah placeholder. Fitur kompetitor pada slide dirujuk ke halaman resmi yang ditautkan di deck.
