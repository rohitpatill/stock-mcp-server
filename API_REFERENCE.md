# API Reference

## Tool 1: `get_stocks_data()`

**Purpose:** Fetch OHLCV data for any Nifty index or sector

### Parameters

| Param | Type | Default | Required | Options |
|-------|------|---------|----------|---------|
| `nifty_index` | str | "200" | Yes | See [Indices](#indices) below |
| `interval` | str | "1h" | Yes | "1m", "5m", "15m", "30m", "1h", "1d" |
| `days_back` | int | 30 | Yes | 1-730 (depends on interval) |

### Returns

**On Success:** Path to CSV file
```
/tmp/nifty_data/NIFTY200_1H_20240502_143022.csv
```

**CSV Structure:**
```
DateTime,Symbol,Interval,Open,High,Low,Close,Volume
2024-05-02 10:00:00,RELIANCE.NS,1H,2450.25,2465.50,2448.00,2460.75,125000
2024-05-02 11:00:00,RELIANCE.NS,1H,2460.75,2475.00,2458.50,2468.50,98000
```

**On Error:** Error message string
```
ERROR: Invalid interval '2h'. Valid intervals: 1m, 5m, 15m, 30m, 1h, 1d
ERROR: Interval '1m' supports maximum 7 days. You requested 30 days.
```

### Interval Limits (Yahoo Finance)

| Interval | Max Days | Use Case |
|----------|----------|----------|
| 1m | 7 | Scalping, seconds timing |
| 5m | 60 | 30min-1hr trades |
| 15m | 60 | 1-4hr trades |
| 30m | 60 | 2-6hr trades |
| 1h | 730 | Swing prep, 1-5 day |
| 1d | 36500 | Long-term swing |

### Example: Intraday Setup

```python
# Get last day's 5-min candles for Bank stocks
csv = get_stocks_data(
    nifty_index="bank",
    interval="5m",
    days_back=1
)
# Returns: /tmp/nifty_data/NIFTYbank_5M_20240502_143022.csv
```

### Example: Swing Setup

```python
# Get 2 weeks of hourly data for IT sector
csv = get_stocks_data(
    nifty_index="it",
    interval="1h",
    days_back=14
)
# Returns: /tmp/nifty_data/NIFTYit_1H_20240502_143022.csv
```

---

## Tool 2: `analyze_intraday_stocks()`

**Purpose:** Score stocks for intraday momentum (minutes to few hours)

### Parameters

| Param | Type | Default | Required | Options |
|-------|------|---------|----------|---------|
| `csv_path` | str | - | **Yes** | Path from `get_stocks_data()` |
| `interval` | str | - | **Yes** | "1m", "5m", "15m", "30m", "1h" |
| `target_horizon` | str | - | **Yes** | "10min", "30min", "1hr", "2hr" |

### Returns

Formatted text with bullish & bearish tops 5, example:

```
═══════════════════════════════════════════════════════════════
BULLISH MOMENTUM STOCKS
═══════════════════════════════════════════════════════════════

#1 HDFCBANK
--------
  Composite Score: 87.5/100
  Current Price: Rs.1643.50
  1-Hour Change: +1.25%
  Candles Analyzed: 48
  Indicators:
    - RSI (7):        78.0 (30%)
    - Volume Spike:   85.0 (25%)
    - VWAP Position:  92.0 (20%)
    - HH/HL Pattern:  88.0 (15%)
    - Momentum:       80.0 (10%)

#2 ICICIBANK
...
```

### Scoring Breakdown (Intraday)

| Indicator | Weight | Range | What It Means |
|-----------|--------|-------|---------------|
| RSI (7-period) | 30% | 0-100 | Overbought (>70) = momentum, Oversold (<30) = reversal |
| Volume Spike | 25% | 0-100 | >1.5x avg = strong conviction |
| VWAP Position | 20% | 0-100 | Above VWAP = buyers in control |
| HH/HL Pattern | 15% | 0-100 | Higher highs = sustained uptrend |
| Momentum | 10% | 0-100 | Recent candles driving price up |

**Final Score:** Weighted average, 0-100

### Example: 30-Minute Trades

```python
csv = get_stocks_data(nifty_index="bank", interval="5m", days_back=1)

results = analyze_intraday_stocks(
    csv_path=csv,
    interval="5m",
    target_horizon="30min"
)

print(results)
# Shows top 5 bullish & bearish Bank stocks for next 30min moves
```

### Example: 1-Hour Scalps

```python
csv = get_stocks_data(nifty_index="50", interval="15m", days_back=1)

results = analyze_intraday_stocks(
    csv_path=csv,
    interval="15m",
    target_horizon="1hr"
)

print(results)
# Shows top 5 Nifty 50 stocks for 1-hour momentum
```

---

## Tool 3: `analyze_swing_stocks()`

**Purpose:** Score stocks for multi-day swing trades (2-4 days)

### Parameters

| Param | Type | Default | Required |
|-------|------|---------|----------|
| `csv_path` | str | - | **Yes** |

### Returns

Formatted text with top 5 swing candidates, example:

```
═══════════════════════════════════════════════════════════════
SWING TRADING OPPORTUNITIES (Top 5)
═══════════════════════════════════════════════════════════════

#1 TCS.NS
--------
  Composite Score: 78.5/100
  Current Price: Rs.3850.00
  2-Week Gain: +5.85%
  Candles Analyzed: 42
  Indicators:
    - HH/HL Pattern:  82.0 (30%)
    - RSI (14):       65.0 (15%)
    - MACD:           75.0 (15%)
    - Volume Trend:   70.0 (15%)
    - Momentum:       72.0 (15%)
    - MA Position:    68.0 (10%)

#2 WIPRO.NS
...

Qualified stocks: 45 | Skipped: 5 (low data), 2 (gain <2%)
```

### Scoring Breakdown (Swing)

| Indicator | Weight | What It Means |
|-----------|--------|---------------|
| HH/HL Pattern | 30% | Sustained multi-day uptrend |
| RSI (14) | 15% | Daily momentum strength |
| MACD | 15% | Convergence = trend start, divergence = reversal |
| Volume Trend | 15% | Multi-day volume increasing = conviction |
| Momentum | 15% | Last 5 days driving price |
| MA Position | 10% | Above MA = uptrend intact |

**Final Score:** Weighted average, 0-100

### Filters Applied

- ✅ Minimum 20 daily candles (requires ~4 weeks data)
- ✅ Minimum 2% total gain over period (filters choppy stocks)
- ✅ Sorted by composite score (highest first)

### Example: Weekly Swing Scan

```python
# Fetch 2 weeks of daily data for Nifty 200
csv = get_stocks_data(
    nifty_index="200",
    interval="1d",
    days_back=14
)

results = analyze_swing_stocks(csv_path=csv)

print(results)
# Shows top 5 stocks with 2-4 day swing potential
```

### Example: Sector Swing Scan

```python
# Pharma sector swing opportunities
csv = get_stocks_data(
    nifty_index="pharma",
    interval="1d",
    days_back=14
)

results = analyze_swing_stocks(csv_path=csv)
```

---

## Indices Reference

### Broad Indices

| Index | Param | Stocks |
|-------|-------|--------|
| Nifty 50 | "50" | 50 large-cap |
| Nifty 100 | "100" | 100 large-cap |
| Nifty 200 | "200" | 200 large-cap |
| Nifty 500 | "500" | 500 mid-cap |
| Nifty Next 50 | "next50" | 50 mid-cap |
| Nifty Midcap 50 | "midcap50" | 50 mid-cap |

### Sector Indices

| Sector | Param |
|--------|-------|
| Banking | "bank" |
| IT | "it" |
| Pharma | "pharma" |
| Auto | "auto" |
| FMCG | "fmcg" |
| Metal | "metal" |
| Realty | "realty" |
| Energy | "energy" |
| Infrastructure | "infra" |
| PSU Bank | "psubank" |
| Private Bank | "privatebank" |
| Healthcare | "healthcare" |
| Oil & Gas | "oilgas" |
| Media | "media" |
| Consumer Durables | "consumerdurables" |
| Finance | "fin" |

---

## Common Workflows

### Workflow 1: Morning 30-min Scalp

```python
# 1. Fetch today's 5-min candles (Nifty 50)
csv = get_stocks_data(nifty_index="50", interval="5m", days_back=1)

# 2. Analyze for 30-min trades
results = analyze_intraday_stocks(csv, interval="5m", target_horizon="30min")

# 3. Act on top picks (next 30 min)
print(results)
```

### Workflow 2: Evening 2-4 Day Setup

```python
# 1. Fetch 2 weeks hourly data (Bank sector)
csv = get_stocks_data(nifty_index="bank", interval="1h", days_back=14)

# 2. Analyze swing setups
results = analyze_swing_stocks(csv)

# 3. Plan positions for next few days
print(results)
```

### Workflow 3: Sector Momentum Scan

```python
# Find hot sectors for intraday
for sector in ["bank", "it", "pharma", "auto"]:
    csv = get_stocks_data(nifty_index=sector, interval="15m", days_back=1)
    results = analyze_intraday_stocks(csv, interval="15m", target_horizon="1hr")
    print(f"\n{sector.upper()}:\n{results}")
```

---

## Error Messages & Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `Invalid interval '2h'` | Bad interval param | Use: 1m, 5m, 15m, 30m, 1h, 1d |
| `Interval '1m' supports maximum 7 days` | days_back too high | Reduce days_back or use larger interval |
| `CSV file not found` | Wrong csv_path | Check path, run get_stocks_data first |
| `No data could be fetched` | Network issue | Check internet, try again in few min |
