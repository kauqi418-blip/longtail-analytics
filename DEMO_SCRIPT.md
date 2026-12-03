# DEMO_SCRIPT — xStocks Long-Tail Desk（賽道 B）

> 3 分鐘（180 秒）示範錄影腳本。全程**繁體中文**口播，關鍵詞可夾一句英文。
> 錄影前提醒：`.env` 已填好 CoinGecko Analyst 金鑰（`x-cg-pro-api-key`），**畫面絕對不要出現金鑰**，也不要打開 `.env` 檔。瀏覽器縮放建議 100%、視窗約 1440 寬。

---

## 段落 0｜開場（0:00 – 0:15）

- **畫面**：桌面／瀏覽器首頁（尚未開站）。
- **指令**：無。
- **要講的重點**
  - 中文：「這是一個比較 Solana 代幣化股票（xStocks / Ondo）跟利基型高潛力池的儀表板：價差、深度、歷史價、加上 Phantom 錢包損益。」
  - English: "A dashboard for tokenized-stock arbitrage, depth and wallet PnL."

---

## 段落 1｜啟動本地服務（0:15 – 0:40）

- **畫面**：切到終端機。
- **指令**：
  ```
  cd C:\Users\kauqi\OneDrive\桌面\longtail-analytics
  $env:PYTHONPATH="backend"
  python -m longtail_desk.app
  ```
- **要講的重點**
  - 中文：「零建置步驟，標準庫加 requests 就跑起來，預設在 127.0.0.1:8787。這是 Live 模式，金鑰已載入。」
  - English: "No build step — stdlib + requests, live on port 8787."
- **畫面提示**：指出終端機印出的 `running at http://127.0.0.1:8787 (mode=live)`。

---

## 段落 2｜儀表板總覽（0:40 – 1:10）

- **畫面**：切到瀏覽器，輸入 `http://127.0.0.1:8787`，等表格載入（第一排 spread 出現約 10–15 秒）。
- **指令（網址）**：
  ```
  http://127.0.0.1:8787
  ```
- **要講的重點**
  - 中文：「右上角顯示 live mode・key loaded。上面四張卡是追蹤標的、池數、最大價差、利基池數。下面這張 broad 表，左邊是 CoinGecko 聚合參考價，右邊是鏈上最深池的價，差多少就是價差。」
  - English: "Live badge, summary cards, and the spread board: reference vs on-chain."
- **畫面提示**：指 `live mode · key loaded` 徽章與 `Widest spread` 卡。

---

## 段落 3｜流動性深度與利基池（1:10 – 1:40）

- **畫面**：往下捲到兩張表（Liquidity depth / Niche pool scout）。
- **指令**：無。
- **要講的重點**
  - 中文：「左邊是流動性深度：儲備、周轉率、還有用常數乘積估的『1% 價格衝擊能吃多大單』。右邊是利基池 0–100 評分，把高周轉、流動性適中、持幣分散的長尾池排前面。」
  - English: "Depth tiers inside 1% impact, and a 0–100 niche-pool screen."

---

## 段落 4｜歷史價格圖（1:40 – 2:10）

- **畫面**：回到 spread 表，點任一列右側綠色「chart」連結。
- **指令（動作）**：點 `chart`。
- **要講的重點**
  - 中文：「點 chart，直接用 CoinGecko 的池 OHLCV 畫歷史價走勢，整段都是真實 K 線資料。」
  - English: "Click chart — real CoinGecko pool OHLCV."
- **畫面提示**：等折線圖畫出來（約 2 秒）再講結論。

---

## 段落 5｜錢包持倉與 PnL（2:10 – 2:45）

- **畫面**：點右上角「Connect Phantom」。
  - 若有安裝 Phantom 擴充：授權連線，等持倉表出現。
  - 若沒有擴充：直接展示下方已載入的錢包區塊（可用示範地址 `Bors5oz5DoeDQKye7XHsnNsEBF67oTRgSStsmGpYjSxE`）。
- **指令（動作）**：`Connect Phantom`。
- **要講的重點**
  - 中文：「錢包用 Phantom 連上後，後端透過 Solana RPC 讀 SPL 餘額（含 Token-2022，xStocks 就是），再用 CoinGecko 報價，算出總價值、24 小時損益跟代幣化股票占比。」
  - English: "Phantom address → SPL balances over RPC → priced by CoinGecko → PnL."
- **畫面提示**：指 `Total value`、`Tokenized-stock value` 與持倉表的 `TSLAx / GOOGLx / MSTRx`。

---

## 段落 6｜收尾（2:45 – 3:00）

- **畫面**：停在完整儀表板。
- **指令**：無。
- **要講的重點**
  - 中文：「一句話：一頁看懂代幣化股票的價差、深度、歷史價跟自己的錢包損益。CoinGecko 加 Solana，全部真實資料。」
  - English: "One page for spreads, depth, history and your wallet — all live."
- **結尾字幕（可選）**：`xStocks Long-Tail Desk · CoinGecko × Superteam`

---

## 錄影檢查清單

- [ ] 先在背景把 `python -m longtail_desk.app` 跑起來，避免載入卡頓入鏡。
- [ ] 瀏覽器關掉其他分頁，畫面無 `.env`、無任何金鑰字串（金鑰一律只留在 `.env`）。
- [ ] 徽章需清楚顯示 `live mode · key loaded`。
- [ ] 若無 Phantom 擴充，先用示範地址把錢包區塊載好再開錄。
