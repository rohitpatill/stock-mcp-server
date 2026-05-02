# Architecture & Design

## Data Flow

```
┌─────────────────────────────────┐
│  Step 1: get_stocks_data()      │
│  Fetch OHLCV from Yahoo Finance │
└────────────────┬────────────────┘
                 │ CSV with candles
                 │
        ┌────────┴────────┐
        │                 │
   ┌────▼──────────┐  ┌───▼──────────┐
   │ Intraday Path │  │  Swing Path   │
   │  (minutes→hrs)│  │ (days trend)  │
   └────┬──────────┘  └───┬──────────┘
        │                 │
   ┌────▼──────────┐  ┌───▼──────────┐
   │ analyze_      │  │ analyze_     │
   │ intraday_     │  │ swing_       │
   │ stocks()      │  │ stocks()     │
   └────┬──────────┘  └───┬──────────┘
        │                 │
        └─────────┬───────┘
                  │
         ┌────────▼────────┐
         │ Scored & Ranked │
         │ Top 5 Picks     │
         └─────────────────┘
```

## How Rate Limiting Works

The server handles Yahoo Finance API limits **without explicit waits**:

### Problem Solved
- Yahoo Finance blocks rapid requests (429 Too Many Requests)
- NSE blocks bot-like scrapers
- Solution: **Traffic distribution strategy**

### Solution Architecture

1. **Dynamic User-Agent Rotation**
   ```python
   # Rotates between:
   Windows Chrome, Mac Chrome, Linux Firefox, Mac Safari
   ```
   Why? → Looks like real users, not bots

2. **Per-Request Random Delay**
   ```python
   time.sleep(random.uniform(0.5, 1.5))  # Before each fetch
   ```
   Why? → Unpredictable timing defeats bot detection

3. **Batch Throttling**
   ```python
   if i % 5 == 0:
       time.sleep(1)  # Pause every 5 stocks
   ```
   Why? → Caps request rate to ~5 per second

4. **Local Caching (24-hour TTL)**
   ```python
   # Cache file checks before NSE request
   if cache_age < 86400:
       return cached_list
   ```
   Why? → Index constituents (Nifty 50, Bank, etc) rarely change daily

5. **Retry with Exponential Backoff**
   ```python
   Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
   ```
   Why? → Temporary failures resolve automatically

6. **Parallel Fetching with ThreadPoolExecutor**
   ```python
   # Concurrent fetches, but with rate limits respected per-thread
   max_workers = dynamic (scaled by stock count)
   ```
   Why? → Fast but not too fast (avoids burst)

## Tool Details

### `get_stocks_data(nifty_index, interval, days_back)`

**What it does:**
1. Fetch index constituents from NSE (or use cache)
2. Parallel fetch OHLCV for each stock
3. Combine into single CSV

**Key Logic:**
- Validates interval limits (1m=7d max, 1h=730d max)
- Uses ThreadPoolExecutor for parallel fetching
- Rate limiting happens **inside** the fetch loop
- Returns CSV path or error message

**Rate Limiting Inside:**
- Sleep 0.5-1.5s before each stock fetch
- Sleep 1s every 5 stocks (batch throttle)
- Retry failed requests with backoff

### `analyze_intraday_stocks(csv_path, interval, target_horizon)`

**Scoring Strategy:**
- RSI momentum (higher = stronger)
- VWAP position (price above/below trend)
- Volume spike (vs average)
- HH/HL pattern (higher highs = bullish)
- Momentum (recent candles driving price)

**Weighted:** Each indicator 15-30% of final score
**Output:** Bullish & bearish tops 5, scores 0-100

**Why These Indicators?**
- RSI captures overbought/oversold
- Volume confirms moves
- VWAP shows smart money positioning
- Patterns show trend strength
- Momentum weights recent action (relevant for intraday)

### `analyze_swing_stocks(csv_path)`

**Scoring Strategy:**
- HH/HL pattern (30%) - sustained uptrend
- RSI-14 (15%) - momentum
- MACD (15%) - convergence/divergence
- Volume trend (15%) - confirms moves
- Momentum (15%) - recent strength
- MA position (10%) - trend alignment

**Filtering:**
- Minimum 20 daily candles
- Minimum 2% total gain over period

**Why Daily Swing?**
- HH/HL shows multi-day trend strength
- RSI-14 is standard for daily
- MACD works better on daily timeframe
- Volume trends matter more on longer term
- MA position shows if stock is in uptrend

## Why This Design?

### Robustness
- Never hammers APIs
- Handles transient errors
- Caches expensive ops
- Distributes load over time

### Speed
- Parallel fetching where safe
- Smart caching reduces latency
- Configurable worker threads

### Accuracy
- Real-world rate limits respected
- Doesn't trigger bot detection
- Returns partial data (doesn't fail if 1 stock fails)
- Technical indicators proven in trading

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Fetch 50 stocks (1h data, 30d) | 2-3 min | Parallel + rate limit |
| Fetch 200 stocks (1h data, 30d) | 8-10 min | Linear growth |
| Analyze intraday | <5 sec | CPU-bound, single-thread |
| Analyze swing | <5 sec | CPU-bound, single-thread |

## Error Handling

If a stock fails to fetch:
- Logged as warning
- Skipped, analysis continues
- Returns partial results (e.g., 48 of 50 stocks)

If index constituent fetch fails:
- Tries NSE fetch 3 times with backoff
- Falls back to cache if available
- Errors if no cache + no network
