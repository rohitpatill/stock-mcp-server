# Stock Analyzer MCP Server

A sophisticated stock analysis tool for Indian equities (NSE) that identifies momentum trading opportunities using technical analysis.

## What It Does

Fetches OHLC data from Yahoo Finance and analyzes for:
- **Intraday trades** (minutes to hours using hourly/5m/15m candles)
- **Swing trades** (2-4 days using daily candles)

## Why It's Built This Way

The server uses **intelligent rate limiting** to avoid API blocks:
- Dynamic User-Agent rotation (looks like real browsers)
- Random request delays (0.5-1.5s between calls)
- Local 24-hour caching (index constituents rarely change)
- Exponential backoff retry logic (handles 429/500 errors gracefully)
- Parallel fetching with throttling (respects API limits)

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Intraday Analysis (scalp/quick trades)

```python
from stock_mcp_server import get_stocks_data, analyze_intraday_stocks

# Fetch Bank sector - 5 minute candles, today's data
csv = get_stocks_data(nifty_index="bank", interval="5m", days_back=1)

# Analyze for 30-min trades
results = analyze_intraday_stocks(csv_path=csv, interval="5m", target_horizon="30min")
print(results)
```

**Output:** Top 5 bullish & bearish stocks with momentum scores (0-100)

### 2. Swing Analysis (2-4 day holds)

```python
# Fetch Nifty IT - 2 weeks of hourly data
csv = get_stocks_data(nifty_index="it", interval="1h", days_back=14)

# Analyze swing patterns
results = analyze_swing_stocks(csv_path=csv)
print(results)
```

**Output:** Top 5 swing trade candidates with composite scores

## Available Indices

**Broad:** 50, 100, 200, 500, next50, midcap50  
**Sectors:** bank, it, pharma, auto, fmcg, metal, realty, energy, infra, psubank, privatebank, healthcare, oilgas, media, consumerdurables, fin

## Tools Overview

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `get_stocks_data()` | Fetch OHLCV | index, interval, days | CSV file path |
| `analyze_intraday_stocks()` | Quick momentum | csv_path, interval, horizon | Top 5 Bull/Bear picks |
| `analyze_swing_stocks()` | Swing patterns | csv_path | Top 5 swing trades |

## Running the Server

```bash
python stock_mcp_server.py
```

Starts MCP server on stdio transport. Connect via Claude or any MCP-compatible client.

## Testing

```bash
python tests/test_get_stocks_data.py
python tests/test_get_top_10_momentum.py
```

## Important Notes

- ✅ Rate limiting is **automatic** (built-in delays)
- ✅ Caching is **transparent** (24-hour TTL for index constituents)
- ✅ Error handling is **graceful** (returns partial data if some stocks fail)
- ⚠️ Yahoo Finance limits apply (1m=7 days max, 1h=730 days max)
- ⚠️ Run during market hours for real-time accuracy

## Technical Details

See [ARCHITECTURE.md](ARCHITECTURE.md) for data flow and scoring logic.

## License

MIT
