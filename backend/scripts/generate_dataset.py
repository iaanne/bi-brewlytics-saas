"""Generator dataset Brewlytics (sintetis).

Dataset asli kelompok dirujuk dari Mendeley (53.820 transaksi / 96 produk / 3 outlet).
Berkas Mendeley tidak tersedia lokal, jadi skrip ini membuat dataset sintetis dengan
bentuk yang sama supaya pipeline dan model bisa diuji. Skema kolom identik dengan
yang diharapkan pipeline, jadi CSV Mendeley asli bisa langsung menggantikan berkas ini.

Output: data/transactions.csv
"""
import random
from datetime import datetime, timedelta

random.seed(42)

OUTLETS = ["Outlet A - Darmo", "Outlet B - Gubeng", "Outlet C - Rungkut"]

# 96 produk: kategori, harga dasar, berat popularitas
CATEGORIES = {
    "Kopi Susu": (22000, 12),
    "Americano": (20000, 9),
    "Latte": (28000, 8),
    "Cappuccino": (28000, 7),
    "Espresso": (22000, 5),
    "Mocha": (32000, 6),
    "Kopi Hitam": (18000, 5),
    "Matcha Latte": (30000, 6),
    "Chocolate": (28000, 6),
    "Tea": (20000, 4),
    "Croissant": (18000, 9),
    "Donat": (12000, 7),
    "Roti Bakar": (15000, 5),
    "Brownies": (20000, 4),
    "Cheesecake": (30000, 4),
    "Pisang Goreng": (15000, 4),
    "French Fries": (20000, 5),
    "Risoles": (10000, 3),
    "Air Mineral": (8000, 6),
    "Es Teh": (12000, 7),
}
VARIANTS = ["Original", "Gula Aren", "Vanilla", "Caramel", "Hazelnut", "Cokelat",
            "Reguler", "Large", "Less Sugar", "Extra Shot"]

products = []
for base, (price, weight) in CATEGORIES.items():
    products.append((base, price, weight))
# tambah varian sampai 96 produk
i = 0
while len(products) < 96:
    base, (price, weight) = list(CATEGORIES.items())[i % len(CATEGORIES)]
    variant = VARIANTS[i // len(CATEGORIES)]
    products.append((f"{base} {variant}", int(price * random.uniform(1.0, 1.3)), max(1, weight - 6)))
    i += 1
products = products[:96]

# afinitas pasangan produk -> memunculkan association rules yang jelas
PAIR_AFFINITY = [("Kopi Susu", "Croissant"), ("Latte", "Donat"),
                 ("Americano", "Roti Bakar"), ("Kopi Susu", "Pisang Goreng"),
                 ("Cappuccino", "Brownies"), ("Matcha Latte", "Cheesecake")]

NAMES = [p[0] for p in products]
WEIGHTS = [p[2] for p in products]
PRICE = {p[0]: p[1] for p in products}


def pick_product():
    return random.choices(NAMES, weights=WEIGHTS, k=1)[0]


def affinity_of(name):
    for a, b in PAIR_AFFINITY:
        if name == a:
            return b
        if name == b:
            return a
    return None


def generate(n_rows: int = 53820, dirty: bool = True):
    start = datetime(2025, 1, 1, 7, 0, 0)
    rows = []
    tid = 0
    while len(rows) < n_rows:
        tid += 1
        outlet = random.choice(OUTLETS)
        day = start + timedelta(days=random.randint(0, 364))
        hour = random.choices([8, 9, 10, 12, 13, 15, 16, 19, 20], k=1)[0]
        base = day.replace(hour=hour, minute=random.randint(0, 59), second=random.randint(0, 59))
        basket_size = random.choices([1, 2, 3, 4], weights=[45, 30, 18, 7], k=1)[0]
        chosen = []
        first = pick_product()
        chosen.append(first)
        partner = affinity_of(first)
        if partner and basket_size > 1:
            chosen.append(partner)
        while len(chosen) < basket_size:
            chosen.append(pick_product())
        # unik per transaksi, qty per produk
        for prod in dict.fromkeys(chosen):
            qty = random.choices([1, 2, 3], weights=[80, 15, 5], k=1)[0]
            rows.append({
                "transaction_id": f"TRX{tid:07d}",
                "date": base.strftime("%Y-%m-%d %H:%M:%S"),
                "product": prod,
                "outlet": outlet,
                "qty": qty,
                "price": PRICE[prod],
            })
    rows = rows[:n_rows]

    if dirty:
        # duplikat baris, sedikit tanggal invalid, dan harga negatif (untuk uji cleaning)
        for _ in range(200):
            rows.append(dict(random.choice(rows)))
        for _ in range(30):
            bad = dict(random.choice(rows))
            bad["date"] = "not-a-date"
            rows.append(bad)
        for _ in range(20):
            bad = dict(random.choice(rows))
            bad["price"] = -5000
            rows.append(bad)
    return rows


if __name__ == "__main__":
    import csv
    import os

    out = os.path.join(os.path.dirname(__file__), "..", "data", "transactions.csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    rows = generate()
    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["transaction_id", "date", "product", "outlet", "qty", "price"])
        writer.writeheader()
        writer.writerows(rows)
    n_tx = len(set(r["transaction_id"] for r in rows))
    print(f"Ditulis {len(rows)} baris ({n_tx} transaksi unik, {len(set(r['product'] for r in rows))} produk) ke {out}")
