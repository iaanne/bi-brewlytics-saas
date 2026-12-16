import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import express from "express";
import { parse } from "csv-parse/sync";

const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "..", "..", "..");
const dataRoot = path.join(repoRoot, "data", "processed", "proyek2");
const app = express();
const port = Number(process.env.PORT || 4174);

function readCsv(filename) {
  const file = path.join(dataRoot, filename);
  if (!fs.existsSync(file)) {
    throw new Error("File data tidak ditemukan: " + path.relative(repoRoot, file));
  }
  return parse(fs.readFileSync(file, "utf8"), {
    bom: true,
    columns: true,
    skip_empty_lines: true,
    trim: true,
  });
}

function numeric(value) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : 0;
}

const transactions = readCsv("transactions_clean.csv").map((row) => ({
  receipt: row.ReceiptNumber,
  date: row.Date,
  time: row.Time,
  hour: numeric(row.Hour),
  outlet: row.Outlet,
  netSales: numeric(row.NetSales),
  totalAmount: numeric(row.TotalAmount),
  totalItem: numeric(row.TotalItem),
  paymentMethod: row.PaymentMethod || "Tidak diketahui",
}));

const itemRows = readCsv("transaction_items_clean.csv").map((row) => ({
  receipt: row.ReceiptNumber,
  outlet: row.Outlet,
  date: row.Date,
  label: row.ProductLabel,
  category: row.Category || "Lainnya",
}));

const products = readCsv("products_clean.csv");
const minDate = transactions.reduce((min, row) => (row.date < min ? row.date : min), transactions[0]?.date || "");
const maxDate = transactions.reduce((max, row) => (row.date > max ? row.date : max), transactions[0]?.date || "");
const allOutlets = [...new Set(transactions.map((row) => row.outlet))].sort();
const itemsByReceipt = new Map();

for (const item of itemRows) {
  if (!itemsByReceipt.has(item.receipt)) itemsByReceipt.set(item.receipt, []);
  itemsByReceipt.get(item.receipt).push(item);
}

function outletLabel(value) {
  const match = /^SHOP(\d+)$/i.exec(value || "");
  return match ? "Outlet " + match[1] : value;
}

function add(map, key, amount) {
  const current = map.get(key) || 0;
  map.set(key, current + amount);
}

function analytics(query) {
  const from = typeof query.from === "string" && query.from ? query.from : minDate;
  const to = typeof query.to === "string" && query.to ? query.to : maxDate;
  const outlet = typeof query.outlet === "string" ? query.outlet : "all";

  if (from > to) {
    throw new Error("Tanggal awal harus sebelum tanggal akhir.");
  }

  const selectedTransactions = transactions.filter((row) => {
    return row.date >= from && row.date <= to && (outlet === "all" || row.outlet === outlet);
  });
  const selectedReceipts = new Set(selectedTransactions.map((row) => row.receipt));
  const selectedItems = itemRows.filter((row) => selectedReceipts.has(row.receipt));
  const transactionCount = selectedTransactions.length;
  const totalSales = selectedTransactions.reduce((sum, row) => sum + row.totalAmount, 0);
  const netSales = selectedTransactions.reduce((sum, row) => sum + row.netSales, 0);
  const itemCount = selectedTransactions.reduce((sum, row) => sum + row.totalItem, 0);
  const multiItemTransactions = selectedTransactions.filter((row) => row.totalItem > 1).length;

  const monthMap = new Map();
  const hourMap = new Map();
  const outletMap = new Map();
  const paymentMap = new Map();
  for (const transaction of selectedTransactions) {
    const month = transaction.date.slice(0, 7);
    if (!monthMap.has(month)) monthMap.set(month, { month, totalSales: 0, transactions: 0 });
    const monthly = monthMap.get(month);
    monthly.totalSales += transaction.totalAmount;
    monthly.transactions += 1;
    add(hourMap, transaction.hour, 1);

    const outletRow = outletMap.get(transaction.outlet) || {
      outlet: outletLabel(transaction.outlet),
      totalSales: 0,
      transactions: 0,
    };
    outletRow.totalSales += transaction.totalAmount;
    outletRow.transactions += 1;
    outletMap.set(transaction.outlet, outletRow);

    const paymentRow = paymentMap.get(transaction.paymentMethod) || { name: transaction.paymentMethod, transactions: 0 };
    paymentRow.transactions += 1;
    paymentMap.set(transaction.paymentMethod, paymentRow);
  }

  const productMap = new Map();
  const categoryMap = new Map();
  const basketMap = new Map();
  for (const item of selectedItems) {
    const product = productMap.get(item.label) || {
      name: item.label,
      category: item.category,
      receipts: new Set(),
    };
    product.receipts.add(item.receipt);
    productMap.set(item.label, product);

    const category = categoryMap.get(item.category) || { name: item.category, appearances: 0 };
    category.appearances += 1;
    categoryMap.set(item.category, category);

    if (!basketMap.has(item.receipt)) basketMap.set(item.receipt, new Set());
    basketMap.get(item.receipt).add(item.label);
  }

  const topProducts = [...productMap.values()]
    .map((product) => ({
      name: product.name,
      category: product.category,
      receipts: product.receipts.size,
    }))
    .sort((a, b) => b.receipts - a.receipts || a.name.localeCompare(b.name, "id"))
    .slice(0, 12);

  const itemReceiptCounts = new Map();
  const pairCounts = new Map();
  for (const basket of basketMap.values()) {
    const labels = [...basket].sort((a, b) => a.localeCompare(b, "id"));
    for (const label of labels) add(itemReceiptCounts, label, 1);
    for (let left = 0; left < labels.length; left += 1) {
      for (let right = left + 1; right < labels.length; right += 1) {
        add(pairCounts, labels[left] + "\u0000" + labels[right], 1);
      }
    }
  }

  const associationRules = [];
  const basketCount = transactionCount || 1;
  for (const [pairKey, pairReceipts] of pairCounts) {
    if (pairReceipts < 5) continue;
    const [left, right] = pairKey.split("\u0000");
    const leftCount = itemReceiptCounts.get(left) || 0;
    const rightCount = itemReceiptCounts.get(right) || 0;
    const support = pairReceipts / basketCount;
    const lift = support / ((leftCount / basketCount) * (rightCount / basketCount));
    associationRules.push({
      antecedent: left,
      consequent: right,
      pairReceipts,
      support,
      confidence: pairReceipts / (leftCount || 1),
      lift,
    });
    associationRules.push({
      antecedent: right,
      consequent: left,
      pairReceipts,
      support,
      confidence: pairReceipts / (rightCount || 1),
      lift,
    });
  }
  associationRules.sort((a, b) => b.lift - a.lift || b.pairReceipts - a.pairReceipts);

  return {
    meta: {
      source: "Dataset transaksi POS Proyek 2",
      attribution: "Engel et al. (2025), Mendeley Data, DOI 10.17632/kcgf45y24m.1, CC BY 4.0",
      attributionUrl: "https://doi.org/10.17632/kcgf45y24m.1",
      dateStart: minDate,
      dateEnd: maxDate,
      outlets: allOutlets.map((value) => ({ value, label: outletLabel(value) })),
      transactionRows: transactions.length,
      productRows: products.length,
      itemRows: itemRows.length,
    },
    filters: { from, to, outlet },
    summary: {
      transactionCount,
      totalSales,
      netSales,
      averageReceipt: transactionCount ? totalSales / transactionCount : 0,
      itemCount,
      uniqueMenus: productMap.size,
      multiItemTransactions,
    },
    trend: [...monthMap.values()].sort((a, b) => a.month.localeCompare(b.month)),
    hourly: [...hourMap.entries()]
      .map(([hour, count]) => ({ hour: Number(hour), transactions: count }))
      .sort((a, b) => a.hour - b.hour),
    outlets: [...outletMap.values()].sort((a, b) => b.totalSales - a.totalSales),
    categories: [...categoryMap.values()].sort((a, b) => b.appearances - a.appearances),
    topProducts,
    associationRules: associationRules.slice(0, 20),
    paymentMix: [...paymentMap.values()].sort((a, b) => b.transactions - a.transactions),
    note: "Penjualan dihitung satu kali per struk. Data produk per baris tidak memiliki nilai penjualan aktual per menu; jumlah menu menunjukkan kemunculan dalam struk, bukan unit terjual atau laba.",
  };
}

app.get("/api/health", (_request, response) => {
  response.json({ status: "ok", transactions: transactions.length, items: itemRows.length });
});

app.get("/api/analytics", (request, response) => {
  try {
    response.json(analytics(request.query));
  } catch (error) {
    response.status(400).json({ error: error.message || "Data belum dapat dianalisis." });
  }
});

const distPath = path.join(here, "dist");
if (fs.existsSync(distPath)) {
  app.use(express.static(distPath));
  app.use((request, response, next) => {
    if (request.method === "GET" && request.accepts("html")) {
      return response.sendFile(path.join(distPath, "index.html"));
    }
    next();
  });
}

app.listen(port, "127.0.0.1", () => {
  console.log("Brewlytics API berjalan di http://127.0.0.1:" + port);
  console.log("Memuat " + transactions.length.toLocaleString("id-ID") + " struk dan " + itemRows.length.toLocaleString("id-ID") + " baris item dari data Proyek 2.");
});
