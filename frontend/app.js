/* xStocks Long-Tail Desk — frontend logic (no build step). */
"use strict";

let chart = null;

const $ = (sel) => document.querySelector(sel);

async function api(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${path} -> ${res.status}`);
  return res.json();
}

function fmtUsd(v, digits = 2) {
  if (v === null || v === undefined || isNaN(v)) return "n/a";
  if (Math.abs(v) >= 1e6) return `$${(v / 1e6).toFixed(2)}M`;
  if (Math.abs(v) >= 1e3) return `$${(v / 1e3).toFixed(1)}K`;
  if (Math.abs(v) < 1) return `$${Number(v).toPrecision(4)}`;
  return `$${Number(v).toLocaleString(undefined, { maximumFractionDigits: digits })}`;
}

function fmtPct(v) {
  if (v === null || v === undefined || isNaN(v)) return "-";
  return `${v >= 0 ? "+" : ""}${Number(v).toFixed(2)}%`;
}

function pill(v, label) {
  const cls = v > 0.05 ? "up" : v < -0.05 ? "down" : "flat";
  return `<span class="pill ${cls}">${label ?? fmtPct(v)}</span>`;
}

function makeCard(k, v) {
  return `<div class="card"><div class="k">${k}</div><div class="v">${v}</div></div>`;
}

async function loadHealth() {
  try {
    const h = await api("/api/health");
    const badge = $("#modeBadge");
    badge.textContent = `${h.mode} mode${h.has_key ? " · key loaded" : " · no key"}`;
    badge.className = `badge ${h.mode === "live" ? "live" : "mock"}`;
  } catch (e) {
    $("#modeBadge").textContent = "offline";
  }
}

async function loadPanels() {
  const [spreads, liquidity, niche] = await Promise.all([
    api("/api/spreads"), api("/api/liquidity"), api("/api/niche"),
  ]);

  $("#summaryCards").innerHTML = [
    makeCard("Assets tracked", spreads.spreads.length),
    makeCard("Pools", liquidity.pools.length),
    makeCard("Widest spread", fmtPct(spreads.spreads[0]?.spread_pct ?? 0)),
    makeCard("Niche pools", niche.pools.length),
  ].join("");

  const spreadBody = $("#spreadTable tbody");
  spreadBody.innerHTML = spreads.spreads.map((r) => `
    <tr>
      <td>${r.symbol}</td>
      <td>${r.issuer}</td>
      <td>${fmtUsd(r.reference_price_usd)}</td>
      <td>${fmtUsd(r.onchain_price_usd)}</td>
      <td>${pill(r.spread_pct)}</td>
      <td>${r.arb_label}</td>
      <td>${fmtUsd(r.depth?.slip_1_usd)}</td>
      <td><span class="rowlink" data-pool="${r.best_pool || ""}" data-symbol="${r.symbol}">chart</span></td>
    </tr>`).join("");
  spreadBody.querySelectorAll(".rowlink").forEach((el) =>
    el.addEventListener("click", () => loadOhlcv(el.dataset.pool, el.dataset.symbol)));

  $("#liquidityTable tbody").innerHTML = liquidity.pools.map((r) => `
    <tr>
      <td>${r.symbol}</td><td>${r.dex}</td>
      <td>${fmtUsd(r.reserve_usd)}</td>
      <td>${(r.turnover ?? 0).toFixed(2)}x</td>
      <td>${fmtUsd(r.depth?.slip_1_usd)}</td>
    </tr>`).join("");

  $("#nicheTable tbody").innerHTML = niche.pools.map((r) => `
    <tr>
      <td>${r.symbol}</td><td>${r.dex}</td>
      <td>${fmtUsd(r.reserve_usd)}</td>
      <td>${(r.turnover ?? 0).toFixed(2)}x</td>
      <td>${r.niche_score}</td>
    </tr>`).join("");
}

async function loadOhlcv(pool, symbol) {
  if (!pool) return;
  $("#chartLabel").textContent = `${symbol} · ${pool.slice(0, 8)}…`;
  const data = await api(`/api/ohlcv?pool=${encodeURIComponent(pool)}&limit=60`);
  const labels = data.candles.map((c) => c.t);
  const series = data.candles.map((c) => c.c);
  const ctx = $("#chart").getContext("2d");
  if (chart) chart.destroy();
  chart = new Chart(ctx, {
    type: "line",
    data: { labels, datasets: [{ label: `${symbol} price`, data: series, borderColor: "#6ee7b7", tension: 0.25, pointRadius: 0 }] },
    options: {
      responsive: true,
      plugins: { legend: { labels: { color: "#e8ecf3" } } },
      scales: {
        x: { ticks: { color: "#8a93a6", maxTicksLimit: 8 }, grid: { color: "#232a3a" } },
        y: { ticks: { color: "#8a93a6" }, grid: { color: "#232a3a" } },
      },
    },
  });
}

async function loadPortfolio(wallet) {
  $("#walletLabel").textContent = wallet;
  const data = await api(`/api/portfolio?wallet=${encodeURIComponent(wallet)}`);
  const s = data.summary;
  $("#pnlCards").innerHTML = [
    makeCard("Total value", fmtUsd(s.total_value_usd)),
    makeCard("PnL (24h)", fmtUsd(s.pnl_24h_usd)),
    makeCard("PnL %", fmtPct(s.pnl_24h_pct)),
    makeCard("Tokenized-stock value", fmtUsd(s.tokenized_stock_value_usd)),
  ].join("");
  $("#holdingsTable tbody").innerHTML = data.holdings.map((h) => `
    <tr>
      <td>${h.symbol}</td>
      <td>${h.amount}</td>
      <td>${fmtUsd(h.price_usd)}</td>
      <td>${fmtUsd(h.value_usd)}</td>
      <td>${pill(h.change_24h ?? 0)}</td>
      <td>${fmtUsd(h.pnl_24h_usd)}</td>
    </tr>`).join("");
}

async function connectPhantom() {
  const provider = window.solana || window.phantom?.solana;
  if (!provider) {
    alert("Phantom not found. Install the Phantom wallet extension, or use demo mode with any address.");
    return;
  }
  try {
    const resp = await provider.connect();
    const wallet = resp.publicKey.toString();
    await loadPortfolio(wallet);
  } catch (e) {
    console.error(e);
    alert("Connection rejected. You can still paste an address to explore a portfolio.");
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  $("#connectBtn").addEventListener("click", connectPhantom);
  await loadHealth();
  try {
    await loadPanels();
  } catch (e) {
    console.error(e);
  }
});
