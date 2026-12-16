import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import express from "express";

const here = path.dirname(fileURLToPath(import.meta.url));
const app = express();
const port = Number(process.env.PORT || 4174);

// Reproducible sample data for the Proyek 1 product demo. This is intentionally
// independent from the real transaction data analyzed in Proyek 2.
const menu = [
  { name: "Kopi Susu Gula Aren", category: "Kopi", price: 28000, weight: 28 },
  { name: "Americano", category: "Kopi", price: 22000, weight: 17 },
  { name: "Cafe Latte", category: "Kopi", price: 27000, weight: 16 },
  { name: "Cappuccino", category: "Kopi", price: 27000, weight: 13 },
  { name: "Matcha Latte", category: "Non-kopi", price: 29000, weight: 11 },
  { name: "Cokelat", category: "Non-kopi", price: 26000, weight: 8 },
  { name: "Croissant", category: "Snack", price: 21000, weight: 7 },
  { name: "Roti Bakar", category: "Snack", price: 19000, weight: 6 },
  { name: "Donat Cokelat", category: "Snack", price: 14000, weight: 5 },
  { name: "Air Mineral", category: "Tambahan", price: 8000, weight: 3 },
];
const outlets = ["Kedai Senja - Pusat", "Kedai Senja - Utara", "Kedai Senja - Timur"];
const companions = {
  "Kopi Susu Gula Aren": [["Roti Bakar", 5], ["Donat Cokelat", 3], ["Croissant", 2]],
  Americano: [["Croissant", 6], ["Roti Bakar", 2]],
  "Cafe Latte": [["Croissant", 5], ["Donat Cokelat", 2]],
  Cappuccino: [["Croissant", 4], ["Roti Bakar", 2]],
  "Matcha Latte": [["Donat Cokelat", 4], ["Croissant", 2]],
  Cokelat: [["Roti Bakar", 4], ["Donat Cokelat", 2]],
  Croissant: [["Americano", 5], ["Cafe Latte", 4]],
  "Roti Bakar": [["Kopi Susu Gula Aren", 5], ["Cokelat", 2]],
  "Donat Cokelat": [["Kopi Susu Gula Aren", 4], ["Matcha Latte", 2]],
  "Air Mineral": [["Kopi Susu Gula Aren", 4], ["Americano", 2]],
};

let randomState = 20261216;
function random() {
  randomState = (1664525 * randomState + 1013904223) % 4294967296;
  return randomState / 4294967296;
}

function weightedChoice(options) {
  const totalWeight = options.reduce((sum, option) => sum + option.weight, 0);
  let cursor = random() * totalWeight;
  for (const option of options) {
    cursor -= option.weight;
    if (cursor < 0) return option;
  }
  return options[options.length - 1];
}

function createDemoData() {
  const transactions = [];
  const itemRows = [];
  const paymentMethods = ["QRIS", "Kartu", "Tunai"];
  const hourChoices = [
    { hour: 8, weight: 3 }, { hour: 9, weight: 5 }, { hour: 10, weight: 7 },
    { hour: 11, weight: 8 }, { hour: 12, weight: 10 }, { hour: 13, weight: 9 },
    { hour: 14, weight: 7 }, { hour: 15, weight: 6 }, { hour: 16, weight: 8 },
    { hour: 17, weight: 9 }, { hour: 18, weight: 8 }, { hour: 19, weight: 5 },
  ];
  let receiptNumber = 1;

  // Six months x three outlets x 30 receipts gives the interface a useful,
  // stable sample while keeping every displayed figure clearly synthetic.
  for (let month = 0; month < 6; month += 1) {
    for (const outlet of outlets) {
      for (let receiptIndex = 0; receiptIndex < 30; receiptIndex += 1) {
        const day = 1 + Math.floor(random() * 28);
        const date = `2026-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
        const hour = weightedChoice(hourChoices).hour;
        const minute = String(Math.floor(random() * 60)).padStart(2, "0");
        const primary = weightedChoice(menu);
        const basket = [primary];
        const companionOptions = (companions[primary.name] || []).map(([name, weight]) => ({
          name,
          weight,
          product: menu.find((item) => item.name === name),
        }));

        if (random() < 0.4 && companionOptions.length) {
          basket.push(weightedChoice(companionOptions).product);
        }
        if (random() < 0.07) {
          const extra = menu.find((item) => item.category === "Tambahan");
          if (extra && !basket.includes(extra)) basket.push(extra);
        }

        const receipt = `DEMO-${String(receiptNumber).padStart(5, "0")}`;
        const totalAmount = basket.reduce((sum, item) => sum + item.price, 0);
        transactions.push({
          receipt,
          date,
          time: `${String(hour).padStart(2, "0")}:${minute}`,
          hour,
          outlet,
          netSales: Math.round(totalAmount / 1.11),
          totalAmount,
          totalItem: basket.length,
          paymentMethod: paymentMethods[Math.floor(random() * paymentMethods.length)],
        });
        for (const item of basket) {
          itemRows.push({ receipt, outlet, date, label: item.name, category: item.category });
        }
        receiptNumber += 1;
      }
    }
  }

  return { transactions, itemRows, products: menu };
}

const { transactions, itemRows, products } = createDemoData();
const minDate = transactions.reduce((min, row) => (row.date < min ? row.date : min), transactions[0]?.date || "");
const maxDate = transactions.reduce((max, row) => (row.date > max ? row.date : max), transactions[0]?.date || "");
const allOutlets = [...new Set(transactions.map((row) => row.outlet))].sort();
const itemsByReceipt = new Map();

for (const item of itemRows) {
  if (!itemsByReceipt.has(item.receipt)) itemsByReceipt.set(item.receipt, []);
  itemsByReceipt.get(item.receipt).push(item);
}

function outletLabel(value) {
  return value;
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
      source: "Data sintetis untuk demo konsep Proyek 1",
      isSynthetic: true,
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
    note: "Seluruh angka dan pola dalam prototype ini adalah data sintetis untuk demonstrasi fitur. Data ini bukan catatan bisnis nyata dan bukan hasil analisis Proyek 2.",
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
  console.log("Memuat " + transactions.length.toLocaleString("id-ID") + " struk simulasi dan " + itemRows.length.toLocaleString("id-ID") + " item demo untuk Proyek 1.");
});
