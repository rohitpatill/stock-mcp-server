from mcp.server.fastmcp import FastMCP
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import pytz
import time
import os
import requests
import csv as csv_module
import io
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
import tempfile
import numpy as np
import random
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('D:/Study/TestPI/stock_mcp_server.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

mcp = FastMCP("Stock Analysis Server")

# # ============================================================
# # DYNAMIC USER-AGENT GENERATOR
# # ============================================================

# def generate_dynamic_user_agent():
#     """
#     Generates realistic User-Agent strings to avoid detection as bot.
#     Rotates between Windows Chrome, Mac Chrome, Linux Firefox, Mac Safari.
#     """
#     groups = ['windows_chrome', 'mac_chrome', 'linux_firefox', 'mac_safari']
#     selected_group = random.choice(groups)
    
#     chrome_major = random.randint(120, 132)
#     chrome_build = random.randint(6000, 6999)
#     chrome_patch = random.randint(10, 200)
#     ff_major = random.randint(115, 125)
#     safari_version = f"{random.randint(14, 17)}.{random.randint(0, 2)}"
    
#     if selected_group == 'windows_chrome':
#         return f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_major}.0.{chrome_build}.{chrome_patch} Safari/537.36"
#     elif selected_group == 'mac_chrome':
#         return f"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_major}.0.{chrome_build}.{chrome_patch} Safari/537.36"
#     elif selected_group == 'linux_firefox':
#         return f"Mozilla/5.0 (X11; Linux x86_64; rv:{ff_major}.0) Gecko/20100101 Firefox/{ff_major}.0"
#     else:  # mac_safari
#         return f"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{safari_version} Safari/605.1.15"

# def get_retry_session(retries=3, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504)):
#     """
#     Creates a requests Session with automatic retry logic for transient failures.
#     Handles rate limiting (429), server errors (500-504) gracefully.
#     """
#     session = requests.Session()
#     retry = Retry(
#         total=retries,
#         read=retries,
#         connect=retries,
#         backoff_factor=backoff_factor,
#         status_forcelist=status_forcelist,
#     )
#     adapter = HTTPAdapter(max_retries=retry)
#     session.mount('http://', adapter)
#     session.mount('https://', adapter)
#     return session

# # ============================================================
# # DYNAMIC NIFTY INDEX FETCHER (WITH CACHING & ROBUST RETRY)
# # ============================================================

# def get_nifty_tickers(index_input):
#     """
#     Fetches stock symbols for Nifty indices (Broad & Sectoral) from NSE with caching.
    
#     Supports:
#     - Broad indices: 50, 100, 200, 500, next50, midcap50
#     - Sectoral indices: bank, auto, it, pharma, fin, fmcg, media, metal, psu, 
#                        privatebank, realty, healthcare, consumerdurables, oilgas, infra, energy
    
#     Features:
#     - Dynamic User-Agent rotation (avoids bot detection)
#     - Automatic retry on NSE failures (handles rate limits gracefully)
#     - Local caching (24-hour TTL) to minimize NSE requests
#     - Returns symbols in Yahoo Finance format (Symbol.NS)
#     """
    
#     key = str(index_input).lower().strip()
    
#     url_map = {
#         # Broad Indices
#         "50": "https://niftyindices.com/IndexConstituent/ind_nifty50list.csv",
#         "100": "https://niftyindices.com/IndexConstituent/ind_nifty100list.csv",
#         "200": "https://niftyindices.com/IndexConstituent/ind_nifty200list.csv",
#         "500": "https://niftyindices.com/IndexConstituent/ind_nifty500list.csv",
#         "next50": "https://niftyindices.com/IndexConstituent/ind_niftynext50list.csv",
#         "midcap50": "https://niftyindices.com/IndexConstituent/ind_niftymidcap50list.csv",
        
#         # Sectoral Indices
#         "bank": "https://niftyindices.com/IndexConstituent/ind_niftybanklist.csv",
#         "auto": "https://niftyindices.com/IndexConstituent/ind_niftyautolist.csv",
#         "fin": "https://niftyindices.com/IndexConstituent/ind_niftyfinancelist.csv",
#         "fmcg": "https://niftyindices.com/IndexConstituent/ind_niftyfmcglist.csv",
#         "it": "https://niftyindices.com/IndexConstituent/ind_niftyitlist.csv",
#         "media": "https://niftyindices.com/IndexConstituent/ind_niftymedialist.csv",
#         "metal": "https://niftyindices.com/IndexConstituent/ind_niftymetallist.csv",
#         "pharma": "https://niftyindices.com/IndexConstituent/ind_niftypharmalist.csv",
#         "psu": "https://niftyindices.com/IndexConstituent/ind_niftypsubanklist.csv",
#         "psubank": "https://niftyindices.com/IndexConstituent/ind_niftypsubanklist.csv",
#         "privatebank": "https://niftyindices.com/IndexConstituent/ind_niftypvtbanklist.csv",
#         "realty": "https://niftyindices.com/IndexConstituent/ind_niftyrealtylist.csv",
#         "healthcare": "https://niftyindices.com/IndexConstituent/ind_niftyhealthcarelist.csv",
#         "consumerdurables": "https://niftyindices.com/IndexConstituent/ind_niftyconsumerdurableslist.csv",
#         "oilgas": "https://niftyindices.com/IndexConstituent/ind_niftyoilgaslist.csv",
#         "infra": "https://niftyindices.com/IndexConstituent/ind_niftyinfralist.csv",
#         "energy": "https://niftyindices.com/IndexConstituent/ind_niftyenergylist.csv",
#     }
    
#     if key not in url_map:
#         valid_options = ", ".join(sorted(url_map.keys()))
#         raise ValueError(f"Invalid index '{index_input}'. Valid options: {valid_options}")
    
#     # Check local cache (24-hour TTL)
#     cache_dir = 'nifty_cache'
#     cache_file = os.path.join(cache_dir, f"nifty_{key}.csv")
    
#     if os.path.exists(cache_file):
#         file_age = time.time() - os.path.getmtime(cache_file)
#         if file_age < 86400:  # 24 hours in seconds
#             logger.info(f"Using cached Nifty {key} tickers (age: {file_age/3600:.1f}h)")
#             with open(cache_file, 'r') as f:
#                 return f.read().strip().split(',')
    
#     url = url_map[key]
#     dynamic_ua = generate_dynamic_user_agent()
    
#     headers = {
#         "User-Agent": dynamic_ua,
#         "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
#         "Accept-Language": "en-US,en;q=0.5",
#         "Referer": "https://www.google.com/"
#     }
    
#     try:
#         logger.info(f"Fetching Nifty {key} constituents from NSE (with retries)...")
#         session = get_retry_session(retries=3, backoff_factor=1)
#         response = session.get(url, headers=headers, timeout=(10, 30))
#         response.raise_for_status()
        
#         csv_file = io.StringIO(response.text)
#         reader = csv_module.DictReader(csv_file)
        
#         tickers = []
#         for row in reader:
#             symbol = row.get('Symbol', '').strip()
#             if symbol:
#                 tickers.append(f"{symbol}.NS")
        
#         # Cache the result
#         os.makedirs(cache_dir, exist_ok=True)
#         with open(cache_file, 'w') as f:
#             f.write(','.join(tickers))
        
#         logger.info(f"Successfully fetched {len(tickers)} stocks for Nifty {key}")
#         return tickers
    
#     except requests.exceptions.RequestException as e:
#         logger.error(f"Network error fetching Nifty {key}: {e}")
#         raise
#     except Exception as e:
#         logger.error(f"Error parsing Nifty {key} data: {e}")
#         raise
# # ============================================================
# # TOOL 1: GET STOCKS DATA
# # ============================================================

# def fetch_stock_data(ticker, start_date, end_date, interval):
#     """Fetch OHLC data for a single stock with specified interval"""
    
#     # Rate limiting: sleep BEFORE making request (inside thread to prevent burst)
#     time.sleep(random.uniform(0.5, 1.5))
    
#     try:
#         stock = yf.Ticker(ticker)
#         df = stock.history(start=start_date, end=end_date, interval=interval)
        
#         # Validate data: check both empty AND valid date index
#         if df.empty or not isinstance(df.index, (pd.DatetimeIndex, pd.RangeIndex)):
#             logger.warning(f"No valid trading data for {ticker}")
#             return None
        
#         df['Interval'] = interval.upper()
#         df = df.reset_index()
        
#         # Handle column name difference: daily intervals use 'Date', others use 'Datetime'
#         if 'Date' in df.columns:
#             date_col = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']].copy()
#             date_col.columns = ['DateTime', 'Open', 'High', 'Low', 'Close', 'Volume']
#             date_col['DateTime'] = pd.to_datetime(date_col['DateTime']).dt.strftime('%Y-%m-%d')
#             date_col['Symbol'] = ticker
#             date_col['Interval'] = interval.upper()
#             df = date_col
#         else:
#             datetime_col = df[['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume']].copy()
#             datetime_col.columns = ['DateTime', 'Open', 'High', 'Low', 'Close', 'Volume']
#             datetime_col['DateTime'] = pd.to_datetime(datetime_col['DateTime']).dt.strftime('%Y-%m-%d %H:%M:%S')
#             datetime_col['Symbol'] = ticker
#             datetime_col['Interval'] = interval.upper()
#             df = datetime_col
        
#         df['Open'] = df['Open'].round(2)
#         df['High'] = df['High'].round(2)
#         df['Low'] = df['Low'].round(2)
#         df['Close'] = df['Close'].round(2)
#         df['Volume'] = df['Volume'].astype('int64')
        
#         df = df[['DateTime', 'Symbol', 'Interval', 'Open', 'High', 'Low', 'Close', 'Volume']]
        
#         logger.info(f"Fetched {len(df)} records for {ticker} ({interval})")
#         return df
    
#     except Exception as e:
#         logger.error(f"Error fetching {ticker}: {str(e)}")
#         return None

# def fetch_all_stocks_data(stocks, days_back, interval, max_workers=5):
#     """Fetch OHLC data for all stocks with specified interval"""
    
#     ist = pytz.timezone('Asia/Kolkata')
#     end_date = (datetime.now(ist) + timedelta(days=1)).date()
#     start_date = end_date - timedelta(days=days_back)
    
#     logger.info(f"Fetching {len(stocks)} stocks ({interval}) from {start_date} to {end_date}")
#     logger.info(f"Using {max_workers} parallel workers\n")
    
#     all_dfs = []
#     failed_stocks = []
    
#     with ThreadPoolExecutor(max_workers=max_workers) as executor:
#         future_to_ticker = {
#             executor.submit(fetch_stock_data, ticker, start_date, end_date, interval): ticker
#             for ticker in stocks
#         }
        
#         for i, future in enumerate(as_completed(future_to_ticker), 1):
#             ticker = future_to_ticker[future]
#             try:
#                 df = future.result()
#                 if df is not None:
#                     all_dfs.append(df)
#             except Exception as e:
#                 logger.error(f"Exception for {ticker}: {str(e)}")
#                 failed_stocks.append(ticker)
            
#             if i % 5 == 0:
#                 time.sleep(1)
    
#     if all_dfs:
#         combined_df = pd.concat(all_dfs, ignore_index=True)
        
#         logger.info(f"\n{'='*60}")
#         logger.info(f"SUMMARY:")
#         logger.info(f"{'='*60}")
#         logger.info(f"Total records collected: {len(combined_df)}")
#         logger.info(f"Unique stocks: {combined_df['Symbol'].nunique()}")
#         logger.info(f"Stocks with data: {len(all_dfs)}")
#         logger.info(f"Failed stocks: {len(failed_stocks)}")
        
#         if failed_stocks:
#             logger.warning(f"Failed stocks: {', '.join(failed_stocks)}")
        
#         logger.info(f"Date range: {combined_df['DateTime'].min()} to {combined_df['DateTime'].max()}")
#         logger.info(f"{'='*60}\n")
        
#         return combined_df
#     else:
#         logger.error("No data could be fetched for any stock")
#         return None

# @mcp.tool()
# def get_stocks_data(nifty_index: str = "200", interval: str = "1h", days_back: int = 30) -> str:
#     """
#     Fetch stock data for any Nifty index (broad or sectoral) and save as CSV.
    
#     INPUTS:
#     -------
#     nifty_index (required): Which index to fetch stocks from
#         • Broad Indices: "50", "100", "200", "500", "next50", "midcap50"
#         • Sectoral Indices: "bank", "auto", "it", "pharma", "fin", "fmcg", "media", 
#                            "metal", "psu", "privatebank", "realty", "healthcare", 
#                            "consumerdurables", "oilgas", "infra", "energy"
#         • Default: "200"
#         • Example: nifty_index="bank" fetches all bank sector stocks
    
#     interval (required): Data time interval
#         • Options: "1m", "5m", "15m", "30m", "1h", "1d"
#         • Default: "1h" (hourly)
#         • Yahoo Finance Data Limits:
#             - 1m: Max 7 days
#             - 5m, 15m, 30m: Max 60 days
#             - 1h: Max 730 days (2 years)
#             - 1d: Unlimited
#         • Example: interval="1d" for daily data
    
#     days_back (required): How many days of historical data to fetch
#         • Range: 1 to 730 (depends on interval)
#         • Default: 30 days
#         • Must respect interval limits (see above)
#         • Example: days_back=90 fetches 90 days of data
    
#     OUTPUT:
#     -------
#     CSV file with structure:
#     • Location: nifty_data/NIFTY{index}_{interval}_{timestamp}.csv
#     • Columns: DateTime, Symbol, Interval, Open, High, Low, Close, Volume
#     • DateTime format:
#         - Daily: YYYY-MM-DD
#         - Intraday: YYYY-MM-DD HH:MM:SS
#     • One row per stock per timeframe
#     • Returns: Path to saved CSV file on success, error message on failure
    
#     EXAMPLES:
#     --------
#     • Get hourly data for all Bank stocks (last 30 days):
#       nifty_index="bank", interval="1h", days_back=30
#       → CSV with all bank sector stocks, hourly OHLCV
    
#     • Get daily data for Nifty IT (last 365 days):
#       nifty_index="it", interval="1d", days_back=365
#       → CSV with all IT stocks, daily OHLCV for 1 year
    
#     • Get 5-minute data for Nifty 50 (last 30 days):
#       nifty_index="50", interval="5m", days_back=30
#       → CSV with 50 liquid stocks, 5-minute candles
    
#     FEATURES:
#     ---------
#     • Dynamic NSE fetching: Gets latest index constituents (no hardcoding)
#     • Caching: Reuses index lists from last 24 hours (reduces NSE hits)
#     • Robust retry logic: Auto-retries on NSE/Yahoo Finance failures
#     • Rate limiting: Built-in delays to respect API limits
#     • Error handling: Skips failed stocks, returns partial results
#     • Detailed logging: All actions logged to stock_mcp_server.log
    
#     IMPORTANT NOTES:
#     ----------------
#     • Index constituents only change quarterly - uses 24h cache to avoid repeated NSE requests
#     • Yahoo Finance has rate limits - built-in random delays (0.5-1.5s) between requests
#     • Some stocks may fail to fetch - tool continues and returns available data
#     • Requires internet connection (fetches from NSE & Yahoo Finance)
#     """
    
#     # Validation mapping for intervals
#     interval_limits = {
#         "1m": 7,
#         "5m": 60,
#         "15m": 60,
#         "30m": 60,
#         "1h": 730,
#         "1d": 36500
#     }
    
#     # Validate and normalize interval
#     interval_lower = interval.lower()
#     if interval_lower not in interval_limits:
#         return f"ERROR: Invalid interval '{interval}'. Valid intervals: 1m, 5m, 15m, 30m, 1h, 1d"
    
#     # Validate days_back against interval limit
#     max_days = interval_limits[interval_lower]
#     if days_back > max_days:
#         return f"ERROR: Interval '{interval}' supports maximum {max_days} days. You requested {days_back} days."
    
#     try:
#         # Fetch dynamic stock list from NSE (with caching & retry)
#         stocks = get_nifty_tickers(nifty_index)
#         logger.info(f"Starting data collection for Nifty {nifty_index} | Interval: {interval} | Days: {days_back}")
        
#         # Fetch data with specified interval (with rate limiting)
#         combined_df = fetch_all_stocks_data(stocks, days_back=days_back, interval=interval_lower, max_workers=5)
        
#         if combined_df is None:
#             return f"ERROR: Could not fetch any stock data for Nifty {nifty_index}"
        
#         # Create output directory and save CSV
#         output_dir = 'nifty_data'
#         os.makedirs(output_dir, exist_ok=True)
        
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         csv_filename = os.path.join(output_dir, f"NIFTY{nifty_index}_{interval.upper()}_{timestamp}.csv")
#         combined_df.to_csv(csv_filename, index=False)
        
#         logger.info(f"Data saved to: {csv_filename}")
#         #for checking complete path of file in system 
#         # full_path = os.path.abspath(csv_filename)
#         # logger.info(f"Data saved to: {full_path}")
#         return csv_filename
    
#     except ValueError as e:
#         return f"ERROR: {str(e)}"
#     except Exception as e:
#         logger.error(f"Unexpected error: {str(e)}")
#         return f"ERROR: {str(e)}"




#updated code for getting first 1000 stocks aso 
# ============================================================
# DYNAMIC USER-AGENT GENERATOR
# ============================================================

def generate_dynamic_user_agent():
    """
    Generates realistic User-Agent strings to avoid detection as bot.
    Rotates between Windows Chrome, Mac Chrome, Linux Firefox, Mac Safari.
    """
    groups = ['windows_chrome', 'mac_chrome', 'linux_firefox', 'mac_safari']
    selected_group = random.choice(groups)
    
    chrome_major = random.randint(120, 132)
    chrome_build = random.randint(6000, 6999)
    chrome_patch = random.randint(10, 200)
    ff_major = random.randint(115, 125)
    safari_version = f"{random.randint(14, 17)}.{random.randint(0, 2)}"
    
    if selected_group == 'windows_chrome':
        return f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_major}.0.{chrome_build}.{chrome_patch} Safari/537.36"
    elif selected_group == 'mac_chrome':
        return f"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_major}.0.{chrome_build}.{chrome_patch} Safari/537.36"
    elif selected_group == 'linux_firefox':
        return f"Mozilla/5.0 (X11; Linux x86_64; rv:{ff_major}.0) Gecko/20100101 Firefox/{ff_major}.0"
    else:  # mac_safari
        return f"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{safari_version} Safari/605.1.15"

def get_retry_session(retries=3, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504)):
    """
    Creates a requests Session with automatic retry logic for transient failures.
    Handles rate limiting (429), server errors (500-504) gracefully.
    """
    session = requests.Session()
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session

# ============================================================
# LOGIC: TOP 1000 CALCULATOR (BHAVCOPY)
# ============================================================

def get_top_1000_nse_stocks():
    """
    Fetches the latest 'Bhavcopy' (Daily Market Report) from NSE,
    filters for Equity, sorts by Turnover, and returns the Top 1000 symbols.
    """
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.now(ist)
    
    # Logic: If time is before 7:30 PM (19:30), data for "Today" is likely not ready.
    # So we fetch Yesterday.
    if now.hour < 19 or (now.hour == 19 and now.minute < 30):
        target_date = now - timedelta(days=1)
    else:
        target_date = now

    # Backtrack to find a valid trading day (skip Sat/Sun)
    # 5 = Saturday, 6 = Sunday
    while target_date.weekday() >= 5:
        target_date -= timedelta(days=1)

    # Attempt to fetch date (Retry logic in case of holidays)
    # We try the calculated date, then previous day, then previous day (max 3 attempts)
    for _ in range(3):
        date_str = target_date.strftime("%d%m%Y")
        url = f"https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_{date_str}.csv"
        
        logger.info(f"Attempting to fetch Top 1000 list from: {url}")
        
        dynamic_ua = generate_dynamic_user_agent()
        headers = {
            "User-Agent": dynamic_ua,
            "Accept": "text/html,application/xhtml+xml,application/csv;q=0.9,*/*;q=0.8",
            "Referer": "https://www.nseindia.com/"
        }

        try:
            session = get_retry_session(retries=2, backoff_factor=1)
            response = session.get(url, headers=headers, timeout=20)
            
            if response.status_code == 404:
                # Likely a holiday, go back one more day
                logger.warning(f"Bhavcopy not found for {date_str} (Holiday?). Trying previous day.")
                target_date -= timedelta(days=1)
                while target_date.weekday() >= 5: # Skip weekend again if we land on one
                    target_date -= timedelta(days=1)
                continue
                
            response.raise_for_status()

            # Parse CSV
            csv_file = io.StringIO(response.text)
            reader = csv_module.DictReader(csv_file)
            
            # Filter and Sort
            # We need: Symbol, Series='EQ', Turnover
            all_stocks = []
            
            for row in reader:
                # Strip spaces from keys and values just in case
                row = {k.strip(): v.strip() for k, v in row.items()}
                
                if row.get('SERIES') == 'EQ':
                    try:
                        # Handle potential empty strings or formatting
                        turnover = float(row.get('TURNOVER_LACS', 0))
                        symbol = row.get('SYMBOL')
                        if symbol:
                            all_stocks.append({'symbol': symbol, 'turnover': turnover})
                    except ValueError:
                        continue

            # Sort by Turnover Descending (High Liquidity first)
            all_stocks.sort(key=lambda x: x['turnover'], reverse=True)
            
            # Take Top 1000
            top_1000 = [f"{s['symbol']}.NS" for s in all_stocks[:1000]]
            
            logger.info(f"Successfully generated Top 1000 list from {date_str} data.")
            return top_1000

        except Exception as e:
            logger.error(f"Failed to fetch Bhavcopy for {date_str}: {e}")
            # Try previous day
            target_date -= timedelta(days=1)
            continue
            
    raise RuntimeError("Could not fetch Nifty 1000 list after checking last 3 days.")


# ============================================================
# DYNAMIC NIFTY INDEX FETCHER (WITH CACHING & ROBUST RETRY)
# ============================================================

def get_nifty_tickers(index_input):
    """
    Fetches stock symbols for Nifty indices (Broad & Sectoral) from NSE with caching.
    """
    
    key = str(index_input).lower().strip()
    
    # --- HANDLING FOR TOP 1000 (BHAVCOPY LOGIC) ---
    if key == "1000":
        # We check cache first for 1000 list too
        cache_dir = os.path.join(tempfile.gettempdir(), 'nifty_cache')  # NEW
        os.makedirs(cache_dir, exist_ok=True)
        cache_file = os.path.join(cache_dir, f"nifty_1000.csv")
        
        if os.path.exists(cache_file):
            file_age = time.time() - os.path.getmtime(cache_file)
            # Use 12 hour cache for this one since it changes daily
            if file_age < 43200: 
                logger.info(f"Using cached Nifty 1000 list (age: {file_age/3600:.1f}h)")
                with open(cache_file, 'r') as f:
                    return f.read().strip().split(',')

        # If not cached, fetch it
        tickers = get_top_1000_nse_stocks()
        
        # Cache it
        
        cache_dir = os.path.join(tempfile.gettempdir(), 'nifty_cache')
        os.makedirs(cache_dir, exist_ok=True)
        with open(cache_file, 'w') as f:
            f.write(','.join(tickers))
        return tickers

    # --- STANDARD INDEX LOGIC ---
    url_map = {
        # Broad Indices
        "50": "https://niftyindices.com/IndexConstituent/ind_nifty50list.csv",
        "100": "https://niftyindices.com/IndexConstituent/ind_nifty100list.csv",
        "200": "https://niftyindices.com/IndexConstituent/ind_nifty200list.csv",
        "500": "https://niftyindices.com/IndexConstituent/ind_nifty500list.csv",
        "next50": "https://niftyindices.com/IndexConstituent/ind_niftynext50list.csv",
        "midcap50": "https://niftyindices.com/IndexConstituent/ind_niftymidcap50list.csv",
        
        # Sectoral Indices
        "bank": "https://niftyindices.com/IndexConstituent/ind_niftybanklist.csv",
        "auto": "https://niftyindices.com/IndexConstituent/ind_niftyautolist.csv",
        "fin": "https://niftyindices.com/IndexConstituent/ind_niftyfinancelist.csv",
        "fmcg": "https://niftyindices.com/IndexConstituent/ind_niftyfmcglist.csv",
        "it": "https://niftyindices.com/IndexConstituent/ind_niftyitlist.csv",
        "media": "https://niftyindices.com/IndexConstituent/ind_niftymedialist.csv",
        "metal": "https://niftyindices.com/IndexConstituent/ind_niftymetallist.csv",
        "pharma": "https://niftyindices.com/IndexConstituent/ind_niftypharmalist.csv",
        "psu": "https://niftyindices.com/IndexConstituent/ind_niftypsubanklist.csv",
        "psubank": "https://niftyindices.com/IndexConstituent/ind_niftypsubanklist.csv",
        "privatebank": "https://niftyindices.com/IndexConstituent/ind_niftypvtbanklist.csv",
        "realty": "https://niftyindices.com/IndexConstituent/ind_niftyrealtylist.csv",
        "healthcare": "https://niftyindices.com/IndexConstituent/ind_niftyhealthcarelist.csv",
        "consumerdurables": "https://niftyindices.com/IndexConstituent/ind_niftyconsumerdurableslist.csv",
        "oilgas": "https://niftyindices.com/IndexConstituent/ind_niftyoilgaslist.csv",
        "infra": "https://niftyindices.com/IndexConstituent/ind_niftyinfralist.csv",
        "energy": "https://niftyindices.com/IndexConstituent/ind_niftyenergylist.csv",
    }
    
    if key not in url_map:
        valid_options = ", ".join(sorted(url_map.keys())) + ", 1000"
        raise ValueError(f"Invalid index '{index_input}'. Valid options: {valid_options}")
    
    # Check local cache (24-hour TTL)
    cache_dir = os.path.join(tempfile.gettempdir(), 'nifty_cache')  # NEW
    os.makedirs(cache_dir, exist_ok=True)
    cache_file = os.path.join(cache_dir, f"nifty_{key}.csv")
    
    if os.path.exists(cache_file):
        file_age = time.time() - os.path.getmtime(cache_file)
        if file_age < 86400:  # 24 hours in seconds
            logger.info(f"Using cached Nifty {key} tickers (age: {file_age/3600:.1f}h)")
            with open(cache_file, 'r') as f:
                return f.read().strip().split(',')
    
    url = url_map[key]
    dynamic_ua = generate_dynamic_user_agent()
    
    headers = {
        "User-Agent": dynamic_ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Referer": "https://www.google.com/"
    }
    
    try:
        logger.info(f"Fetching Nifty {key} constituents from NSE (with retries)...")
        session = get_retry_session(retries=3, backoff_factor=1)
        response = session.get(url, headers=headers, timeout=(10, 30))
        response.raise_for_status()
        
        csv_file = io.StringIO(response.text)
        reader = csv_module.DictReader(csv_file)
        
        tickers = []
        for row in reader:
            symbol = row.get('Symbol', '').strip()
            if symbol:
                tickers.append(f"{symbol}.NS")
        
        # Cache the result
        os.makedirs(cache_dir, exist_ok=True)
        with open(cache_file, 'w') as f:
            f.write(','.join(tickers))
        
        logger.info(f"Successfully fetched {len(tickers)} stocks for Nifty {key}")
        return tickers
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error fetching Nifty {key}: {e}")
        raise
    except Exception as e:
        logger.error(f"Error parsing Nifty {key} data: {e}")
        raise

# ============================================================
# TOOL 1: GET STOCKS DATA (WITH DYNAMIC WORKERS)
# ============================================================

def fetch_stock_data(ticker, start_date, end_date, interval):
    """Fetch OHLC data for a single stock with specified interval"""
    
    # Rate limiting: sleep BEFORE making request (inside thread to prevent burst)
    time.sleep(random.uniform(0.5, 1.5))
    
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(start=start_date, end=end_date, interval=interval)
        
        # Validate data: check both empty AND valid date index
        if df.empty or not isinstance(df.index, (pd.DatetimeIndex, pd.RangeIndex)):
            logger.warning(f"No valid trading data for {ticker}")
            return None
        
        df['Interval'] = interval.upper()
        df = df.reset_index()
        
        # Handle column name difference: daily intervals use 'Date', others use 'Datetime'
        if 'Date' in df.columns:
            date_col = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']].copy()
            date_col.columns = ['DateTime', 'Open', 'High', 'Low', 'Close', 'Volume']
            date_col['DateTime'] = pd.to_datetime(date_col['DateTime']).dt.strftime('%Y-%m-%d')
            date_col['Symbol'] = ticker
            date_col['Interval'] = interval.upper()
            df = date_col
        else:
            datetime_col = df[['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume']].copy()
            datetime_col.columns = ['DateTime', 'Open', 'High', 'Low', 'Close', 'Volume']
            datetime_col['DateTime'] = pd.to_datetime(datetime_col['DateTime']).dt.strftime('%Y-%m-%d %H:%M:%S')
            datetime_col['Symbol'] = ticker
            datetime_col['Interval'] = interval.upper()
            df = datetime_col
        
        df['Open'] = df['Open'].round(2)
        df['High'] = df['High'].round(2)
        df['Low'] = df['Low'].round(2)
        df['Close'] = df['Close'].round(2)
        df['Volume'] = df['Volume'].astype('int64')
        
        df = df[['DateTime', 'Symbol', 'Interval', 'Open', 'High', 'Low', 'Close', 'Volume']]
        
        logger.info(f"Fetched {len(df)} records for {ticker} ({interval})")
        return df
    
    except Exception as e:
        logger.error(f"Error fetching {ticker}: {str(e)}")
        return None

def fetch_all_stocks_data(stocks, days_back, interval, max_workers=None):
    """
    Fetch OHLC data for all stocks with specified interval.
    Uses DYNAMIC WORKER ALLOCATION based on list size.
    """
    
    # --- DYNAMIC WORKER ALLOCATION LOGIC ---
    n_stocks = len(stocks)
    if max_workers is None:
        if n_stocks > 500:
            max_workers = 20  # Fast for 1000/500 stocks
        elif n_stocks > 200:
            max_workers = 10  # Balanced for 200 stocks
        else:
            max_workers = 5   # Safe for Sectors / Nifty 50
    # ----------------------------------------
    
    ist = pytz.timezone('Asia/Kolkata')
    end_date = (datetime.now(ist) + timedelta(days=1)).date()
    start_date = end_date - timedelta(days=days_back)
    
    logger.info(f"Fetching {len(stocks)} stocks ({interval}) from {start_date} to {end_date}")
    logger.info(f"Using {max_workers} parallel workers based on list size\n")
    
    all_dfs = []
    failed_stocks = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_ticker = {
            executor.submit(fetch_stock_data, ticker, start_date, end_date, interval): ticker
            for ticker in stocks
        }
        
        for i, future in enumerate(as_completed(future_to_ticker), 1):
            ticker = future_to_ticker[future]
            try:
                df = future.result()
                if df is not None:
                    all_dfs.append(df)
            except Exception as e:
                logger.error(f"Exception for {ticker}: {str(e)}")
                failed_stocks.append(ticker)
            
            # Reduce logging noise: only log wait every few requests
            if i % 5 == 0:
                time.sleep(0.1) 
    
    if all_dfs:
        combined_df = pd.concat(all_dfs, ignore_index=True)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"SUMMARY:")
        logger.info(f"{'='*60}")
        logger.info(f"Total records collected: {len(combined_df)}")
        logger.info(f"Unique stocks: {combined_df['Symbol'].nunique()}")
        logger.info(f"Stocks with data: {len(all_dfs)}")
        logger.info(f"Failed stocks: {len(failed_stocks)}")
        
        if failed_stocks:
            logger.warning(f"Failed stocks: {', '.join(failed_stocks)}")
        
        logger.info(f"Date range: {combined_df['DateTime'].min()} to {combined_df['DateTime'].max()}")
        logger.info(f"{'='*60}\n")
        
        return combined_df
    else:
        logger.error("No data could be fetched for any stock")
        return None

@mcp.tool()
def get_stocks_data(nifty_index: str = "200", interval: str = "1h", days_back: int = 30) -> str:
    """
    Fetch stock data for any Nifty index (broad or sectoral) or Top 1000 NSE stocks.
    
    INPUTS:
    -------
    nifty_index (required): Which index to fetch stocks from
        • "1000" : Fetches Top 1000 stocks by liquidity (Turnover) from NSE
        • Broad Indices: "50", "100", "200", "500", "next50", "midcap50"
        • Sectoral: "bank", "auto", "it", "pharma", "fin", "fmcg", "media", "metal", "psu", "infra", etc.
    
    interval (required): Data time interval
        • Options: "1m", "5m", "15m", "30m", "1h", "1d"
    
    days_back (required): How many days of historical data to fetch
        • Default: 30 days
        • Must respect Yahoo Finance limits (1m=7d, 1h=730d)
    
    OUTPUT:
    -------
    CSV file with columns: DateTime, Symbol, Interval, Open, High, Low, Close, Volume
    """
    
    # Validation mapping for intervals
    interval_limits = {
        "1m": 7,
        "5m": 60,
        "15m": 60,
        "30m": 60,
        "1h": 730,
        "1d": 36500
    }
    
    # Validate and normalize interval
    interval_lower = interval.lower()
    if interval_lower not in interval_limits:
        return f"ERROR: Invalid interval '{interval}'. Valid intervals: 1m, 5m, 15m, 30m, 1h, 1d"
    
    # Validate days_back against interval limit
    max_days = interval_limits[interval_lower]
    if days_back > max_days:
        return f"ERROR: Interval '{interval}' supports maximum {max_days} days. You requested {days_back} days."
    
    try:
        # Fetch dynamic stock list from NSE (with caching & retry)
        # Supports "1000" now!
        stocks = get_nifty_tickers(nifty_index)
        logger.info(f"Starting data collection for {nifty_index} ({len(stocks)} stocks) | Interval: {interval}")
        
        # Fetch data with specified interval (with rate limiting)
        # Note: max_workers is NOT passed here so it defaults to None and uses dynamic logic
        combined_df = fetch_all_stocks_data(stocks, days_back=days_back, interval=interval_lower)
        
        if combined_df is None:
            return f"ERROR: Could not fetch any stock data for Nifty {nifty_index}"
        
    
        # Create output directory and save CSV
        output_dir = os.path.join(tempfile.gettempdir(), 'nifty_data')
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_filename = os.path.join(output_dir, f"NIFTY{nifty_index}_{interval.upper()}_{timestamp}.csv")
        combined_df.to_csv(csv_filename, index=False)
        
        logger.info(f"Data saved to: {csv_filename}")
        return csv_filename
    
    except ValueError as e:
        return f"ERROR: {str(e)}"
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return f"ERROR: {str(e)}"










# # ============================================================
# # TOOL 2: GET TOP 10 MOMENTUM STOCKS
# # ============================================================

# def calculate_ema(series, period):
#     """Calculate Exponential Moving Average"""
#     return series.ewm(span=period, adjust=False).mean()

# def calculate_sma(series, period):
#     """Calculate Simple Moving Average"""
#     return series.rolling(window=period).mean()

# def calculate_rsi(series, period=14):
#     """Calculate Relative Strength Index"""
#     delta = series.diff()
#     gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
#     loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
#     rs = gain / loss
#     rsi = 100 - (100 / (1 + rs))
#     return rsi

# def calculate_macd(series, fast=12, slow=26, signal=9):
#     """Calculate MACD and Signal line"""
#     ema_fast = calculate_ema(series, fast)
#     ema_slow = calculate_ema(series, slow)
#     macd_line = ema_fast - ema_slow
#     signal_line = calculate_ema(macd_line, signal)
#     histogram = macd_line - signal_line
#     return macd_line, signal_line, histogram

# def load_and_prepare_data(filepath):
#     """Load CSV and prepare datetime index"""
#     df = pd.read_csv(filepath)
#     df['DateTime'] = pd.to_datetime(df['DateTime'])
#     df = df.sort_values(['Symbol', 'DateTime']).reset_index(drop=True)
#     return df

# def aggregate_to_daily(df):
#     """Aggregate hourly data to daily candles"""
#     daily = df.groupby(['Symbol', df['DateTime'].dt.date]).agg({
#         'Open': 'first',
#         'High': 'max',
#         'Low': 'min',
#         'Close': 'last',
#         'Volume': 'sum'
#     }).reset_index()
#     daily.columns = ['Symbol', 'Date', 'Open', 'High', 'Low', 'Close', 'Volume']
#     daily['Date'] = pd.to_datetime(daily['Date'])
#     return daily

# def aggregate_to_weekly(daily_df):
#     """Aggregate daily data to weekly candles"""
#     daily_df['Week'] = daily_df['Date'].dt.isocalendar().week
#     daily_df['Year'] = daily_df['Date'].dt.year
    
#     weekly = daily_df.groupby(['Symbol', 'Year', 'Week']).agg({
#         'Date': 'first',
#         'Open': 'first',
#         'High': 'max',
#         'Low': 'min',
#         'Close': 'last',
#         'Volume': 'sum'
#     }).reset_index()
#     weekly = weekly.sort_values(['Symbol', 'Year', 'Week']).reset_index(drop=True)
#     return weekly

# def add_indicators_hourly(df):
#     """Add technical indicators to hourly data"""
#     result = []
#     for symbol in df['Symbol'].unique():
#         stock_df = df[df['Symbol'] == symbol].copy()
#         stock_df['EMA_9'] = calculate_ema(stock_df['Close'], 9)
#         stock_df['RSI_14'] = calculate_rsi(stock_df['Close'], 14)
#         stock_df['MACD'], stock_df['MACD_Signal'], stock_df['MACD_Hist'] = calculate_macd(stock_df['Close'])
#         result.append(stock_df)
#     return pd.concat(result, ignore_index=True)

# def add_indicators_daily(df):
#     """Add technical indicators to daily data"""
#     result = []
#     for symbol in df['Symbol'].unique():
#         stock_df = df[df['Symbol'] == symbol].copy()
#         stock_df['SMA_20'] = calculate_sma(stock_df['Close'], 20)
#         stock_df['EMA_9'] = calculate_ema(stock_df['Close'], 9)
#         stock_df['RSI_14'] = calculate_rsi(stock_df['Close'], 14)
#         stock_df['MACD'], stock_df['MACD_Signal'], stock_df['MACD_Hist'] = calculate_macd(stock_df['Close'])
#         result.append(stock_df)
#     return pd.concat(result, ignore_index=True)

# def calculate_hh_hl_score(highs, lows, weights=None):
#     """Calculate Higher Highs + Higher Lows score"""
#     if len(highs) < 2:
#         return 0
    
#     n = len(highs)
#     if weights is None:
#         weights = np.linspace(0.5, 1.5, n)
    
#     hh_scores = []
#     hl_scores = []
    
#     for i in range(1, n):
#         weight = weights[i] if i < len(weights) else weights[-1]
        
#         if highs.iloc[i] > highs.iloc[i-1]:
#             hh_scores.append(1 * weight)
#         else:
#             hh_scores.append(0)
        
#         if lows.iloc[i] > lows.iloc[i-1]:
#             hl_scores.append(1 * weight)
#         else:
#             hl_scores.append(0)
    
#     if not hh_scores:
#         return 0
    
#     max_possible = sum(weights[1:]) if len(weights) > 1 else len(hh_scores)
#     hh_score = (sum(hh_scores) / max_possible) * 50
#     hl_score = (sum(hl_scores) / max_possible) * 50
    
#     return hh_score + hl_score

# def calculate_weekly_trend_score(weekly_df, symbol):
#     """Calculate trend score at weekly level"""
#     stock_weekly = weekly_df[weekly_df['Symbol'] == symbol].tail(4)
    
#     if len(stock_weekly) < 2:
#         return 0
    
#     n = len(stock_weekly)
#     weights = np.array([0.10, 0.20, 0.30, 0.40])[:n]
#     weights = weights / weights.sum() * n
    
#     return calculate_hh_hl_score(
#         stock_weekly['High'].reset_index(drop=True),
#         stock_weekly['Low'].reset_index(drop=True),
#         weights
#     )

# def calculate_daily_trend_score(daily_df, symbol):
#     """Calculate trend score at daily level"""
#     stock_daily = daily_df[daily_df['Symbol'] == symbol].copy()
    
#     if len(stock_daily) < 5:
#         return 0
    
#     stock_daily = stock_daily.tail(20)
#     n = len(stock_daily)
#     weights = np.exp(np.linspace(0, 2, n))
#     weights = weights / weights.sum() * n
    
#     return calculate_hh_hl_score(
#         stock_daily['High'].reset_index(drop=True),
#         stock_daily['Low'].reset_index(drop=True),
#         weights
#     )

# def calculate_hourly_recent_score(hourly_df, symbol):
#     """Calculate trend score for last week's hourly data"""
#     stock_hourly = hourly_df[hourly_df['Symbol'] == symbol].copy()
#     stock_hourly = stock_hourly.tail(40)
    
#     if len(stock_hourly) < 5:
#         return 0
    
#     n = len(stock_hourly)
#     weights = np.exp(np.linspace(0, 3, n))
#     weights = weights / weights.sum() * n
    
#     return calculate_hh_hl_score(
#         stock_hourly['High'].reset_index(drop=True),
#         stock_hourly['Low'].reset_index(drop=True),
#         weights
#     )

# def calculate_ma_score(hourly_df, daily_df, symbol):
#     """Score based on price position relative to MAs"""
#     score = 0
    
#     hourly_stock = hourly_df[hourly_df['Symbol'] == symbol].tail(1)
#     if len(hourly_stock) > 0 and not pd.isna(hourly_stock['EMA_9'].iloc[-1]):
#         if hourly_stock['Close'].iloc[-1] > hourly_stock['EMA_9'].iloc[-1]:
#             score += 50
    
#     daily_stock = daily_df[daily_df['Symbol'] == symbol].tail(1)
#     if len(daily_stock) > 0 and not pd.isna(daily_stock['SMA_20'].iloc[-1]):
#         if daily_stock['Close'].iloc[-1] > daily_stock['SMA_20'].iloc[-1]:
#             score += 50
    
#     return score

# def calculate_rsi_score(daily_df, symbol):
#     """RSI Score: Best in 50-65 range"""
#     stock = daily_df[daily_df['Symbol'] == symbol].tail(1)
    
#     if len(stock) == 0 or pd.isna(stock['RSI_14'].iloc[-1]):
#         return 50
    
#     rsi = stock['RSI_14'].iloc[-1]
    
#     if 50 <= rsi <= 65:
#         return 100
#     elif 40 <= rsi < 50:
#         return 70
#     elif 65 < rsi <= 75:
#         return 60
#     elif rsi > 75:
#         return 30
#     elif rsi < 40:
#         return 40
#     else:
#         return 50

# def calculate_macd_score(daily_df, symbol):
#     """MACD Score based on histogram direction"""
#     stock = daily_df[daily_df['Symbol'] == symbol].tail(3)
    
#     if len(stock) < 3:
#         return 50
    
#     hist = stock['MACD_Hist'].values
    
#     if pd.isna(hist[-1]):
#         return 50
    
#     score = 50
    
#     if hist[-1] > 0:
#         score += 25
#     if len(hist) >= 2 and hist[-1] > hist[-2]:
#         score += 25
    
#     return min(score, 100)

# def calculate_volume_score(daily_df, symbol):
#     """Volume trend score"""
#     stock = daily_df[daily_df['Symbol'] == symbol].tail(10)
    
#     if len(stock) < 5:
#         return 50
    
#     up_days = stock[stock['Close'] > stock['Open']]
    
#     if len(up_days) < 2:
#         return 50
    
#     vol_trend = up_days['Volume'].pct_change().mean()
    
#     if vol_trend > 0.1:
#         return 100
#     elif vol_trend > 0:
#         return 75
#     elif vol_trend > -0.1:
#         return 50
#     else:
#         return 25

# def calculate_composite_score(symbol, hourly_df, daily_df, weekly_df):
#     """Calculate final composite score"""
#     scores = {}
    
#     scores['weekly_trend'] = calculate_weekly_trend_score(weekly_df, symbol)
#     scores['daily_trend'] = calculate_daily_trend_score(daily_df, symbol)
#     scores['hourly_recent'] = calculate_hourly_recent_score(hourly_df, symbol)
    
#     scores['ma_position'] = calculate_ma_score(hourly_df, daily_df, symbol)
#     scores['rsi'] = calculate_rsi_score(daily_df, symbol)
#     scores['macd'] = calculate_macd_score(daily_df, symbol)
#     scores['volume'] = calculate_volume_score(daily_df, symbol)
    
#     composite = (
#         scores['weekly_trend'] * 0.15 +
#         scores['daily_trend'] * 0.20 +
#         scores['hourly_recent'] * 0.15 +
#         scores['ma_position'] * 0.20 +
#         scores['rsi'] * 0.10 +
#         scores['macd'] * 0.10 +
#         scores['volume'] * 0.10
#     )
    
#     scores['composite'] = round(composite, 2)
#     return scores

# @mcp.tool()
# def get_top_10_momentum(csv_filepath: str) -> str:
#     """
#     Analyze stock data from CSV file and identify top 10 momentum stocks using technical analysis.
    
#     INPUT:
#     ------
#     csv_filepath (required): Path to CSV file generated by get_stocks_data()
#         • Example: "nifty_data/NIFTY50_1H_20250106_155816.csv"
#         • Must contain columns: DateTime, Symbol, Open, High, Low, Close, Volume
#         • Works with any Nifty index (broad or sectoral)
#         • Works with any interval (1m, 5m, 15m, 30m, 1h, 1d)
    
#     OUTPUT:
#     -------
#     Formatted analysis table with:
#     • Rank: 1-10 (best to worst momentum)
#     • Symbol: Stock ticker with .NS suffix
#     • Composite Score: 0-100 (higher = stronger momentum)
#     • Component Scores:
#         - Weekly Trend: 4-week price pattern (Higher Highs + Higher Lows)
#         - Daily Trend: 20-day price pattern (trend continuation)
#         - Recent (Hourly): Last 40 hours trend strength
#         - MA (Moving Average): Price vs EMA9 & SMA20 position
#         - RSI: Momentum indicator (optimal 50-65 range)
#         - MACD: Trend direction confirmation
#         - Volume: Volume trend strength
    
#     FEATURES:
#     ---------
#     • Multi-timeframe analysis: Combines weekly, daily, hourly trends
#     • Technical indicators: EMA9, SMA20, RSI14, MACD
#     • Weighted scoring: Recent price action weighted more heavily
#     • Higher Highs/Lows detection: Identifies uptrend continuation
#     • Volume confirmation: Validates trends with volume data
#     • Robust: Handles any index and timeframe
    
#     SCORING WEIGHTS:
#     ----------------
#     • Weekly trend: 15% (0-100)
#     • Daily trend: 20% (0-100)
#     • Recent hourly: 15% (0-100)
#     • MA position: 20% (0-100)
#     • RSI: 10% (0-100, best at 50-65)
#     • MACD: 10% (histogram direction + strength)
#     • Volume: 10% (volume trend on up days)
    
#     EXAMPLES:
#     ---------
#     • Analyze bank stocks:
#       csv_filepath="nifty_data/NIFTYbank_1D_20250106_155816.csv"
#       → Returns top 10 bank stocks by momentum
    
#     • Analyze hourly data:
#       csv_filepath="nifty_data/NIFTY50_1H_20250106_155816.csv"
#       → Returns top 10 momentum stocks from 1-hour candles
    
#     INTERPRETATION:
#     ----------------
#     • Rank 1: Strongest uptrend with confirmed momentum
#     • Score 80+: Very strong momentum (high conviction buys)
#     • Score 50-80: Moderate momentum (watch for confirmation)
#     • Score <50: Weak momentum (not recommended)
#     • All scores 0-100: Relative ranking within dataset
    
#     NOTES:
#     ------
#     • Requires minimum 20 days of data for reliable analysis
#     • Works with any Nifty index (50, 100, 200, 500, bank, it, etc.)
#     • Works with any interval (minute to daily)
#     • Logging output includes aggregation progress to stock_mcp_server.log
#     """
#     try:
#         logger.info(f"Loading data from: {csv_filepath}")
        
#         # Step 1: Load data
#         hourly_df = load_and_prepare_data(csv_filepath)
#         logger.info(f"Loaded {len(hourly_df)} records for {hourly_df['Symbol'].nunique()} stocks")
        
#         # Step 2: Aggregate to daily
#         daily_df = aggregate_to_daily(hourly_df)
#         logger.info(f"Aggregated to {len(daily_df)} daily records")
        
#         # Step 3: Aggregate to weekly
#         weekly_df = aggregate_to_weekly(daily_df)
#         logger.info(f"Aggregated to {len(weekly_df)} weekly records")
        
#         # Step 4: Add technical indicators
#         hourly_df = add_indicators_hourly(hourly_df)
#         daily_df = add_indicators_daily(daily_df)
#         logger.info("Technical indicators calculated (EMA, SMA, RSI, MACD)")
        
#         # Step 5: Calculate scores for all stocks
#         all_scores = []
#         symbols = hourly_df['Symbol'].unique()
        
#         for symbol in symbols:
#             scores = calculate_composite_score(symbol, hourly_df, daily_df, weekly_df)
#             scores['Symbol'] = symbol
#             all_scores.append(scores)
        
#         # Create results dataframe and rank
#         results_df = pd.DataFrame(all_scores)
#         results_df = results_df.sort_values('composite', ascending=False).reset_index(drop=True)
        
#         # Get top 10
#         top_10 = results_df.head(10).copy()
        
#         # Format output table
#         output = "\n" + "=" * 90 + "\n"
#         output += "TOP 10 MOMENTUM STOCKS - TECHNICAL ANALYSIS RESULTS\n"
#         output += "=" * 90 + "\n\n"
#         output += f"{'Rank':<5} {'Symbol':<15} {'Composite':<10} {'Weekly':<8} {'Daily':<8} {'Recent':<8} {'MA':<6} {'RSI':<6} {'MACD':<6} {'Vol':<6}\n"
#         output += "-" * 90 + "\n"
        
#         for idx, row in top_10.iterrows():
#             rank = idx + 1
#             output += f"{rank:<5} {row['Symbol']:<15} {row['composite']:<10.1f} " \
#                       f"{row['weekly_trend']:<8.1f} {row['daily_trend']:<8.1f} {row['hourly_recent']:<8.1f} " \
#                       f"{row['ma_position']:<6.0f} {row['rsi']:<6.0f} {row['macd']:<6.0f} {row['volume']:<6.0f}\n"
        
#         output += "=" * 90 + "\n"
#         output += "\nScore Range: 0-100 (higher is better momentum)\n"
#         output += "For detailed interpretation, see function documentation.\n"
        
#         logger.info("Top 10 momentum analysis complete")
#         return output
    
#     except Exception as e:
#         logger.error(f"Error analyzing momentum: {str(e)}")
#         return f"ERROR: {str(e)}"















# ============================================================
# TOOL 2: INTRADAY STOCK ANALYZER (BULLISH + BEARISH)
# ============================================================

# Configuration
VALID_COMBINATIONS = {
    "10min": ["1m"],
    "30min": ["1m", "5m"],
    "1hr": ["5m", "15m"],
    "2hr": ["15m", "1h"]
}

CANDLES_PER_DAY = {
    "1m": 375,
    "5m": 75,
    "15m": 25,
    "1h": 7
}

INTRADAY_INDICATOR_WEIGHTS = {
    "rsi": 0.15,
    "volume_spike": 0.15,
    "vwap_position": 0.20,
    "hh_hl": 0.20,
    "momentum": 0.15,
    "trend_confirm": 0.15
}

# ============================================================
# VALIDATION & HELPERS
# ============================================================

def validate_intraday_inputs(interval, target_horizon):
    """Validate interval matches target horizon"""
    if target_horizon not in VALID_COMBINATIONS:
        valid = ", ".join(VALID_COMBINATIONS.keys())
        return False, f"Invalid target_horizon '{target_horizon}'. Valid: {valid}"
    
    if interval not in VALID_COMBINATIONS[target_horizon]:
        valid = ", ".join(VALID_COMBINATIONS[target_horizon])
        return False, f"Interval '{interval}' invalid for {target_horizon} target. Use: {valid}"
    
    return True, "Valid"

def calculate_intraday_weights(n_candles):
    """Generate exponential decay weights favoring recent candles"""
    if n_candles < 2:
        return np.array([1.0])
    decay = np.exp(np.linspace(0, 3, n_candles))
    weights = decay / decay.sum()
    return weights

# ============================================================
# BULLISH INDICATORS (UNCHANGED)
# ============================================================

def calc_bullish_rsi(closes, period=7):
    """RSI for bullish. Sweet spot 40-65."""
    if len(closes) < period + 1:
        return 50
    
    delta = closes.diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    current_rsi = rsi.iloc[-1]
    
    if pd.isna(current_rsi):
        return 50
    
    if 40 <= current_rsi <= 65:
        return 100
    elif 65 < current_rsi <= 75:
        return 80
    elif 35 <= current_rsi < 40:
        return 60
    elif current_rsi > 75:
        return 50
    elif current_rsi < 35:
        return 30
    return 50

def calc_bullish_volume_spike(volumes):
    """Volume spike vs session average for bullish."""
    if len(volumes) < 5:
        return 50
    
    avg_volume = volumes[:-1].mean()
    current_volume = volumes.iloc[-1]
    
    if avg_volume == 0:
        return 50
    
    ratio = current_volume / avg_volume
    
    if ratio >= 2.0:
        return 100
    elif ratio >= 1.5:
        return 85
    elif ratio >= 1.2:
        return 70
    elif ratio >= 0.8:
        return 50
    else:
        return 30

def calc_bullish_vwap_position(df):
    """VWAP position for bullish. Above VWAP = good."""
    if len(df) < 3:
        return 50
    
    typical_price = (df['High'] + df['Low'] + df['Close']) / 3
    vwap = (typical_price * df['Volume']).cumsum() / df['Volume'].cumsum()
    
    current_price = df['Close'].iloc[-1]
    current_vwap = vwap.iloc[-1]
    
    if pd.isna(current_vwap) or current_vwap == 0:
        return 50
    
    distance_pct = ((current_price - current_vwap) / current_vwap) * 100
    
    if distance_pct > 1.0:
        return 100
    elif distance_pct > 0.5:
        return 85
    elif distance_pct > 0:
        return 70
    elif distance_pct > -0.5:
        return 50
    elif distance_pct > -1.0:
        return 35
    else:
        return 20

def calc_bullish_hh_hl(highs, lows, weights):
    """Higher Highs + Higher Lows for bullish."""
    if len(highs) < 3:
        return 50
    
    n = len(highs)
    if len(weights) != n:
        weights = calculate_intraday_weights(n)
    
    hh_score = 0
    hl_score = 0
    max_score = 0
    
    for i in range(1, n):
        w = weights[i]
        max_score += w
        
        if highs.iloc[i] > highs.iloc[i-1]:
            hh_score += w
        
        if lows.iloc[i] > lows.iloc[i-1]:
            hl_score += w
    
    if max_score == 0:
        return 50
    
    combined = ((hh_score / max_score) * 50) + ((hl_score / max_score) * 50)
    return combined

def calc_bullish_momentum(closes, weights):
    """Positive momentum for bullish."""
    if len(closes) < 3:
        return 50
    
    returns = closes.pct_change().dropna()
    
    if len(returns) == 0:
        return 50
    
    w = weights[1:len(returns)+1] if len(weights) > len(returns) else calculate_intraday_weights(len(returns))
    
    weighted_return = (returns.values * w[:len(returns)]).sum() / w[:len(returns)].sum()
    
    if weighted_return > 0.015:
        return 100
    elif weighted_return > 0.01:
        return 90
    elif weighted_return > 0.005:
        return 75
    elif weighted_return > 0:
        return 60
    elif weighted_return > -0.005:
        return 45
    elif weighted_return > -0.01:
        return 30
    else:
        return 15

# ============================================================
# BEARISH INDICATORS (NEW)
# ============================================================

def calc_bearish_rsi(closes, period=7):
    """RSI for bearish. Sweet spot 30-50 (sliding down, not oversold)."""
    if len(closes) < period + 1:
        return 50
    
    delta = closes.diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    current_rsi = rsi.iloc[-1]
    
    if pd.isna(current_rsi):
        return 50
    
    if 30 <= current_rsi <= 50:
        return 100  # Sweet spot for shorts
    elif 50 < current_rsi <= 60:
        return 70   # Starting to weaken
    elif 20 <= current_rsi < 30:
        return 50   # Oversold, risky to short
    elif current_rsi < 20:
        return 20   # Too oversold, bounce likely
    elif current_rsi > 60:
        return 30   # Still too strong
    return 50

def calc_bearish_volume(df):
    """Red candle volume vs green candle volume. Red dominance = bearish."""
    if len(df) < 6:
        return 50
    
    recent_df = df.tail(10)
    
    red_candles = recent_df[recent_df['Close'] < recent_df['Open']]
    green_candles = recent_df[recent_df['Close'] >= recent_df['Open']]
    
    red_vol = red_candles['Volume'].sum() if len(red_candles) > 0 else 0
    green_vol = green_candles['Volume'].sum() if len(green_candles) > 0 else 1
    
    ratio = red_vol / green_vol if green_vol > 0 else 0
    
    if ratio >= 2.0:
        return 100  # Heavy selling
    elif ratio >= 1.5:
        return 85
    elif ratio >= 1.2:
        return 70
    elif ratio >= 0.8:
        return 50   # Neutral
    else:
        return 30   # Buyers dominating

def calc_bearish_vwap_position(df):
    """VWAP position for bearish. Below VWAP = good for shorts."""
    if len(df) < 3:
        return 50
    
    typical_price = (df['High'] + df['Low'] + df['Close']) / 3
    vwap = (typical_price * df['Volume']).cumsum() / df['Volume'].cumsum()
    
    current_price = df['Close'].iloc[-1]
    current_vwap = vwap.iloc[-1]
    
    if pd.isna(current_vwap) or current_vwap == 0:
        return 50
    
    distance_pct = ((current_price - current_vwap) / current_vwap) * 100
    
    # Inverted: Below VWAP is good for bearish
    if distance_pct < -1.0:
        return 100  # Well below VWAP
    elif distance_pct < -0.5:
        return 85
    elif distance_pct < 0:
        return 70   # Slightly below
    elif distance_pct < 0.5:
        return 40   # Near VWAP
    else:
        return 20   # Above VWAP, bad for shorts

def calc_bearish_lh_ll(highs, lows, weights):
    """Lower Highs + Lower Lows for bearish. LH weighted more (60/40)."""
    if len(highs) < 3:
        return 50
    
    n = len(highs)
    if len(weights) != n:
        weights = calculate_intraday_weights(n)
    
    lh_score = 0  # Lower Highs
    ll_score = 0  # Lower Lows
    max_score = 0
    
    for i in range(1, n):
        w = weights[i]
        max_score += w
        
        # Lower High (more important - buyers giving up)
        if highs.iloc[i] < highs.iloc[i-1]:
            lh_score += w
        
        # Lower Low
        if lows.iloc[i] < lows.iloc[i-1]:
            ll_score += w
    
    if max_score == 0:
        return 50
    
    # LH weighted 60%, LL weighted 40%
    combined = ((lh_score / max_score) * 60) + ((ll_score / max_score) * 40)
    return combined

def calc_bearish_momentum(closes, weights):
    """Negative momentum for bearish."""
    if len(closes) < 3:
        return 50
    
    returns = closes.pct_change().dropna()
    
    if len(returns) == 0:
        return 50
    
    w = weights[1:len(returns)+1] if len(weights) > len(returns) else calculate_intraday_weights(len(returns))
    
    weighted_return = (returns.values * w[:len(returns)]).sum() / w[:len(returns)].sum()
    
    # Inverted: negative return = good for bearish
    if weighted_return < -0.015:
        return 100
    elif weighted_return < -0.01:
        return 90
    elif weighted_return < -0.005:
        return 75
    elif weighted_return < 0:
        return 60
    elif weighted_return < 0.005:
        return 45
    elif weighted_return < 0.01:
        return 30
    else:
        return 15

# ============================================================
# COMPOSITE SCORING
# ============================================================

def score_bullish_stock(df, weights):
    """Calculate bullish composite score"""
    scores = {}
    
    scores['rsi'] = calc_bullish_rsi(df['Close'])
    scores['volume_spike'] = calc_bullish_volume_spike(df['Volume'])
    scores['vwap_position'] = calc_bullish_vwap_position(df)
    scores['hh_hl'] = calc_bullish_hh_hl(df['High'], df['Low'], weights)
    scores['momentum'] = calc_bullish_momentum(df['Close'], weights)
    
    # SMA 20 Trend Confirmation
    sma_20 = df['Close'].rolling(window=20).mean().iloc[-1]
    current_price = df['Close'].iloc[-1]
    if pd.isna(sma_20):
        scores['trend_confirm'] = 50  # Neutral if not enough data
    elif current_price > sma_20:
        scores['trend_confirm'] = 100  # In uptrend
    else:
        scores['trend_confirm'] = 0  # Below SMA, risky for longs
    
    composite = sum(
        scores[ind] * INTRADAY_INDICATOR_WEIGHTS[ind] 
        for ind in INTRADAY_INDICATOR_WEIGHTS
    )
    scores['composite'] = round(composite, 2)
    
    return scores

def score_bearish_stock(df, weights):
    """Calculate bearish composite score"""
    scores = {}
    
    scores['rsi'] = calc_bearish_rsi(df['Close'])
    scores['volume_spike'] = calc_bearish_volume(df)
    scores['vwap_position'] = calc_bearish_vwap_position(df)
    scores['hh_hl'] = calc_bearish_lh_ll(df['High'], df['Low'], weights)
    scores['momentum'] = calc_bearish_momentum(df['Close'], weights)
    
    # SMA 20 Trend Confirmation
    sma_20 = df['Close'].rolling(window=20).mean().iloc[-1]
    current_price = df['Close'].iloc[-1]
    if pd.isna(sma_20):
        scores['trend_confirm'] = 50  # Neutral if not enough data
    elif current_price < sma_20:
        scores['trend_confirm'] = 100  # In downtrend, good for shorts
    else:
        scores['trend_confirm'] = 0  # Above SMA, risky for shorts
    
    composite = sum(
        scores[ind] * INTRADAY_INDICATOR_WEIGHTS[ind] 
        for ind in INTRADAY_INDICATOR_WEIGHTS
    )
    scores['composite'] = round(composite, 2)
    
    return scores

# ============================================================
# MAIN MCP TOOL
# ============================================================

@mcp.tool()
def analyze_intraday_stocks(csv_path: str, interval: str, target_horizon: str) -> str:
    """
    Analyze intraday stock data and return top 5 momentum picks.
    
    INPUTS:
    -------
    csv_path (required): Path to CSV file with today's intraday data
        • Must be output from get_stocks_data tool
        • Should contain today's data only
        • Columns: DateTime, Symbol, Interval, Open, High, Low, Close, Volume
    
    interval (required): Candle interval of the CSV data
        • Options: "1m", "5m", "15m", "1h"
        • Must match the interval used when fetching data
    
    target_horizon (required): User's trading target timeframe
        • Options: "10min", "30min", "1hr", "2hr"
        • Determines which intervals are valid:
            - "10min": Only "1m" candles allowed
            - "30min": "1m" or "5m" candles allowed
            - "1hr": "5m" or "15m" candles allowed
            - "2hr": "15m" or "1h" candles allowed
    
    OUTPUT:
    -------
    Returns formatted string with:
        • Top 5 BULLISH stocks (for long positions)
        • Top 5 BEARISH stocks (for short positions)
        • Individual indicator scores for each stock
        • Detailed breakdown for top 3 picks in each category
        • Saves full results to CSV file
    
    INDICATORS USED:
    ----------------
    BULLISH:
    • RSI (7-period): Sweet spot 40-65
    • Volume Spike: Current volume vs session average (2x+ = strong)
    • VWAP Position: Above VWAP = bullish
    • HH/HL Pattern: Higher Highs + Higher Lows
    • Momentum: Positive weighted rate of change
    
    BEARISH:
    • RSI (7-period): Sweet spot 30-50 (sliding, not oversold)
    • Volume: Red candle volume > Green candle volume
    • VWAP Position: Below VWAP = bearish
    • LH/LL Pattern: Lower Highs (60%) + Lower Lows (40%)
    • Momentum: Negative weighted rate of change
    
    WEIGHT DISTRIBUTION:
    --------------------
    • HH/HL or LH/LL Pattern: 25%
    • RSI: 20%
    • Volume: 20%
    • VWAP Position: 20%
    • Momentum: 15%
    
    EXAMPLES:
    ---------
    • Quick scalp (next 10 min):
      csv_path="nifty_data/NIFTY50_1M_20260106.csv", interval="1m", target_horizon="10min"
    
    • Short trade (next 30 min):
      csv_path="nifty_data/NIFTYBANK_5M_20260106.csv", interval="5m", target_horizon="30min"
    
    WORKFLOW:
    ---------
    1. First call get_stocks_data with appropriate interval and days_back=1
    2. Then call this tool with the generated CSV path
    3. Tool validates interval matches target_horizon
    4. Scores all stocks for both bullish and bearish setups
    5. Returns top 5 in each category
    
    NOTES:
    ------
    • Designed for today's data only (intraday trading)
    • Automatically adjusts weights based on available candle count
    • Stocks with <5 candles are skipped
    • Results saved to: intraday_top5_{interval}_{target_horizon}.csv
    """
    
    # Validate inputs
    is_valid, message = validate_intraday_inputs(interval, target_horizon)
    if not is_valid:
        return f"ERROR: {message}"
    
    try:
        # Load CSV data
        logger.info(f"Loading intraday data from {csv_path}")
        df = pd.read_csv(csv_path)
        df['DateTime'] = pd.to_datetime(df['DateTime'])
        df = df.sort_values(['Symbol', 'DateTime']).reset_index(drop=True)
        
        symbols = df['Symbol'].unique()
        logger.info(f"Loaded {len(df)} candles for {len(symbols)} stocks")
        
        # Score each stock
        bullish_scores = []
        bearish_scores = []
        skipped = 0
        
        for symbol in symbols:
            stock_df = df[df['Symbol'] == symbol].copy().reset_index(drop=True)
            n_candles = len(stock_df)
            
            if n_candles < 5:
                skipped += 1
                continue
            
            weights = calculate_intraday_weights(n_candles)
            
            # Bullish scoring
            bull_scores = score_bullish_stock(stock_df, weights)
            bull_scores['Symbol'] = symbol
            bull_scores['Candles'] = n_candles
            bull_scores['Current_Price'] = round(stock_df['Close'].iloc[-1], 2)
            bull_scores['Day_Change_Pct'] = round(
                ((stock_df['Close'].iloc[-1] - stock_df['Open'].iloc[0]) / stock_df['Open'].iloc[0]) * 100, 2
            )
            bullish_scores.append(bull_scores)
            
            # Bearish scoring
            bear_scores = score_bearish_stock(stock_df, weights)
            bear_scores['Symbol'] = symbol
            bear_scores['Candles'] = n_candles
            bear_scores['Current_Price'] = round(stock_df['Close'].iloc[-1], 2)
            bear_scores['Day_Change_Pct'] = round(
                ((stock_df['Close'].iloc[-1] - stock_df['Open'].iloc[0]) / stock_df['Open'].iloc[0]) * 100, 2
            )
            bearish_scores.append(bear_scores)
        
        if not bullish_scores:
            return "ERROR: No stocks with sufficient data (minimum 5 candles required)"
        
        # Rank stocks
        bullish_df = pd.DataFrame(bullish_scores).sort_values('composite', ascending=False).reset_index(drop=True)
        bearish_df = pd.DataFrame(bearish_scores).sort_values('composite', ascending=False).reset_index(drop=True)
        
        top_5_bullish = bullish_df.head(5)
        top_5_bearish = bearish_df.head(5)
        
        # Format output
        output_lines = [
            "=" * 70,
            "INTRADAY STOCK ANALYZER",
            f"Interval: {interval} | Target: {target_horizon}",
            "=" * 70,
            "",
            "=" * 70,
            "TOP 5 BULLISH STOCKS (LONG POSITIONS)",
            "=" * 70,
            "",
            f"{'Rank':<5} {'Symbol':<15} {'Score':<8} {'RSI':<6} {'Vol':<6} {'VWAP':<6} {'HH/HL':<6} {'Mom':<6} {'Chg%':<7}",
            "-" * 80
        ]
        
        for idx, row in top_5_bullish.iterrows():
            rank = idx + 1
            output_lines.append(
                f"{rank:<5} {row['Symbol']:<15} {row['composite']:<8.1f} "
                f"{row['rsi']:<6.0f} {row['volume_spike']:<6.0f} {row['vwap_position']:<6.0f} "
                f"{row['hh_hl']:<6.0f} {row['momentum']:<6.0f} {row['Day_Change_Pct']:<+7.2f}"
            )
        
        # Detailed breakdown for top 3 bullish
        output_lines.extend([
            "",
            "-" * 70,
            "DETAILED ANALYSIS - TOP 3 BULLISH",
            "-" * 70
        ])
        
        for idx, row in top_5_bullish.head(3).iterrows():
            output_lines.extend([
                "",
                f"#{idx+1} {row['Symbol']}",
                f"  Composite Score: {row['composite']:.1f}/100",
                f"  Current Price: Rs.{row['Current_Price']:.2f} | Day Change: {row['Day_Change_Pct']:+.2f}%",
                f"  RSI: {row['rsi']:.0f} | Volume: {row['volume_spike']:.0f} | VWAP: {row['vwap_position']:.0f} | HH/HL: {row['hh_hl']:.0f} | Mom: {row['momentum']:.0f}"
            ])
        
        # Bearish section
        output_lines.extend([
            "",
            "",
            "=" * 70,
            "TOP 5 BEARISH STOCKS (SHORT POSITIONS)",
            "=" * 70,
            "",
            f"{'Rank':<5} {'Symbol':<15} {'Score':<8} {'RSI':<6} {'Vol':<6} {'VWAP':<6} {'LH/LL':<6} {'Mom':<6} {'Chg%':<7}",
            "-" * 80
        ])
        
        for idx, row in top_5_bearish.iterrows():
            rank = idx + 1
            output_lines.append(
                f"{rank:<5} {row['Symbol']:<15} {row['composite']:<8.1f} "
                f"{row['rsi']:<6.0f} {row['volume_spike']:<6.0f} {row['vwap_position']:<6.0f} "
                f"{row['hh_hl']:<6.0f} {row['momentum']:<6.0f} {row['Day_Change_Pct']:<+7.2f}"
            )
        
        # Detailed breakdown for top 3 bearish
        output_lines.extend([
            "",
            "-" * 70,
            "DETAILED ANALYSIS - TOP 3 BEARISH",
            "-" * 70
        ])
        
        for idx, row in top_5_bearish.head(3).iterrows():
            output_lines.extend([
                "",
                f"#{idx+1} {row['Symbol']}",
                f"  Composite Score: {row['composite']:.1f}/100",
                f"  Current Price: Rs.{row['Current_Price']:.2f} | Day Change: {row['Day_Change_Pct']:+.2f}%",
                f"  RSI: {row['rsi']:.0f} | Volume: {row['volume_spike']:.0f} | VWAP: {row['vwap_position']:.0f} | LH/LL: {row['hh_hl']:.0f} | Mom: {row['momentum']:.0f}"
            ])
        
      
        # Save results
        output_dir = os.path.join(tempfile.gettempdir(), 'nifty_results')
        os.makedirs(output_dir, exist_ok=True)

        output_file_bull = os.path.join(output_dir, f"intraday_bullish_top5_{interval}_{target_horizon}.csv")
        output_file_bear = os.path.join(output_dir, f"intraday_bearish_top5_{interval}_{target_horizon}.csv")
        bullish_df.to_csv(output_file_bull, index=False)
        bearish_df.to_csv(output_file_bear, index=False)
        
        output_lines.extend([
            "",
            "=" * 70,
            f"Stocks analyzed: {len(bullish_scores)} | Skipped (low data): {skipped}",
            f"Bullish results saved to: {output_file_bull}",
            f"Bearish results saved to: {output_file_bear}",
            "=" * 70
        ])
        
        logger.info(f"Intraday analysis complete. Top bullish: {top_5_bullish.iloc[0]['Symbol']}, Top bearish: {top_5_bearish.iloc[0]['Symbol']}")
        
        return "\n".join(output_lines)
    
    except FileNotFoundError:
        return f"ERROR: CSV file not found: {csv_path}"
    except Exception as e:
        logger.error(f"Error in intraday analysis: {str(e)}")
        return f"ERROR: {str(e)}"
    

    

# # ============================================================
# # TOOL 2: INTRADAY STOCK ANALYZER
# # ============================================================

# # Configuration
# VALID_COMBINATIONS = {
#     "10min": ["1m"],
#     "30min": ["1m", "5m"],
#     "1hr": ["5m", "15m"],
#     "2hr": ["15m", "1h"]
# }

# CANDLES_PER_DAY = {
#     "1m": 375,
#     "5m": 75,
#     "15m": 25,
#     "1h": 7
# }

# INTRADAY_INDICATOR_WEIGHTS = {
#     "rsi": 0.20,
#     "volume_spike": 0.20,
#     "vwap_position": 0.20,
#     "hh_hl": 0.25,
#     "momentum": 0.15
# }

# # ============================================================
# # INTRADAY HELPER FUNCTIONS
# # ============================================================

# def validate_intraday_inputs(interval, target_horizon):
#     """Validate interval matches target horizon"""
#     if target_horizon not in VALID_COMBINATIONS:
#         valid = ", ".join(VALID_COMBINATIONS.keys())
#         return False, f"Invalid target_horizon '{target_horizon}'. Valid: {valid}"
    
#     if interval not in VALID_COMBINATIONS[target_horizon]:
#         valid = ", ".join(VALID_COMBINATIONS[target_horizon])
#         return False, f"Interval '{interval}' invalid for {target_horizon} target. Use: {valid}"
    
#     return True, "Valid"

# def calculate_intraday_weights(n_candles):
#     """Generate exponential decay weights favoring recent candles"""
#     if n_candles < 2:
#         return np.array([1.0])
#     decay = np.exp(np.linspace(0, 3, n_candles))
#     weights = decay / decay.sum()
#     return weights

# def calc_intraday_rsi(closes, period=7):
#     """RSI with short period for intraday. Returns score 0-100."""
#     if len(closes) < period + 1:
#         return 50
    
#     delta = closes.diff()
#     gain = delta.where(delta > 0, 0).rolling(window=period).mean()
#     loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
#     rs = gain / loss
#     rsi = 100 - (100 / (1 + rs))
#     current_rsi = rsi.iloc[-1]
    
#     if pd.isna(current_rsi):
#         return 50
    
#     if 40 <= current_rsi <= 65:
#         return 100
#     elif 65 < current_rsi <= 75:
#         return 80
#     elif 35 <= current_rsi < 40:
#         return 60
#     elif current_rsi > 75:
#         return 50
#     elif current_rsi < 35:
#         return 30
#     return 50

# def calc_intraday_volume_spike(volumes):
#     """Check if recent volume is spiking vs session average. Returns score 0-100."""
#     if len(volumes) < 5:
#         return 50
    
#     avg_volume = volumes[:-1].mean()
#     current_volume = volumes.iloc[-1]
    
#     if avg_volume == 0:
#         return 50
    
#     ratio = current_volume / avg_volume
    
#     if ratio >= 2.0:
#         return 100
#     elif ratio >= 1.5:
#         return 85
#     elif ratio >= 1.2:
#         return 70
#     elif ratio >= 0.8:
#         return 50
#     else:
#         return 30

# def calc_intraday_vwap_position(df):
#     """Calculate VWAP and score based on price position. Returns score 0-100."""
#     if len(df) < 3:
#         return 50
    
#     typical_price = (df['High'] + df['Low'] + df['Close']) / 3
#     vwap = (typical_price * df['Volume']).cumsum() / df['Volume'].cumsum()
    
#     current_price = df['Close'].iloc[-1]
#     current_vwap = vwap.iloc[-1]
    
#     if pd.isna(current_vwap) or current_vwap == 0:
#         return 50
    
#     distance_pct = ((current_price - current_vwap) / current_vwap) * 100
    
#     if distance_pct > 1.0:
#         return 100
#     elif distance_pct > 0.5:
#         return 85
#     elif distance_pct > 0:
#         return 70
#     elif distance_pct > -0.5:
#         return 50
#     elif distance_pct > -1.0:
#         return 35
#     else:
#         return 20

# def calc_intraday_hh_hl(highs, lows, weights):
#     """Higher Highs + Higher Lows with decay weights. Returns score 0-100."""
#     if len(highs) < 3:
#         return 50
    
#     n = len(highs)
#     if len(weights) != n:
#         weights = calculate_intraday_weights(n)
    
#     hh_score = 0
#     hl_score = 0
#     max_score = 0
    
#     for i in range(1, n):
#         w = weights[i]
#         max_score += w
        
#         if highs.iloc[i] > highs.iloc[i-1]:
#             hh_score += w
        
#         if lows.iloc[i] > lows.iloc[i-1]:
#             hl_score += w
    
#     if max_score == 0:
#         return 50
    
#     combined = ((hh_score / max_score) * 50) + ((hl_score / max_score) * 50)
#     return combined

# def calc_intraday_momentum(closes, weights):
#     """Rate of change with decay weights. Returns score 0-100."""
#     if len(closes) < 3:
#         return 50
    
#     returns = closes.pct_change().dropna()
    
#     if len(returns) == 0:
#         return 50
    
#     w = weights[1:len(returns)+1] if len(weights) > len(returns) else calculate_intraday_weights(len(returns))
    
#     weighted_return = (returns.values * w[:len(returns)]).sum() / w[:len(returns)].sum()
    
#     if weighted_return > 0.015:
#         return 100
#     elif weighted_return > 0.01:
#         return 90
#     elif weighted_return > 0.005:
#         return 75
#     elif weighted_return > 0:
#         return 60
#     elif weighted_return > -0.005:
#         return 45
#     elif weighted_return > -0.01:
#         return 30
#     else:
#         return 15

# def score_intraday_stock(df, weights):
#     """Calculate composite score for a single stock"""
#     scores = {}
    
#     closes = df['Close']
#     highs = df['High']
#     lows = df['Low']
#     volumes = df['Volume']
    
#     scores['rsi'] = calc_intraday_rsi(closes)
#     scores['volume_spike'] = calc_intraday_volume_spike(volumes)
#     scores['vwap_position'] = calc_intraday_vwap_position(df)
#     scores['hh_hl'] = calc_intraday_hh_hl(highs, lows, weights)
#     scores['momentum'] = calc_intraday_momentum(closes, weights)
    
#     composite = sum(
#         scores[ind] * INTRADAY_INDICATOR_WEIGHTS[ind] 
#         for ind in INTRADAY_INDICATOR_WEIGHTS
#     )
#     scores['composite'] = round(composite, 2)
    
#     return scores

# # ============================================================
# # MAIN MCP TOOL
# # ============================================================

# @mcp.tool()
# def analyze_intraday_stocks(csv_path: str, interval: str, target_horizon: str) -> str:
#     """
#     Analyze intraday stock data and return top 5 momentum picks.
    
#     INPUTS:
#     -------
#     csv_path (required): Path to CSV file with today's intraday data
#         • Must be output from get_stocks_data tool
#         • Should contain today's data only
#         • Columns: DateTime, Symbol, Interval, Open, High, Low, Close, Volume
    
#     interval (required): Candle interval of the CSV data
#         • Options: "1m", "5m", "15m", "1h"
#         • Must match the interval used when fetching data
    
#     target_horizon (required): User's trading target timeframe
#         • Options: "10min", "30min", "1hr", "2hr"
#         • Determines which intervals are valid:
#             - "10min": Only "1m" candles allowed
#             - "30min": "1m" or "5m" candles allowed
#             - "1hr": "5m" or "15m" candles allowed
#             - "2hr": "15m" or "1h" candles allowed
    
#     OUTPUT:
#     -------
#     Returns formatted string with:
#         • Top 5 stocks ranked by composite momentum score
#         • Individual indicator scores for each stock
#         • Detailed breakdown for top 3 picks
#         • Saves full results to CSV file
    
#     INDICATORS USED:
#     ----------------
#     • RSI (7-period): Short-term momentum, sweet spot 40-65
#     • Volume Spike: Current volume vs session average (2x+ = strong)
#     • VWAP Position: Price distance from Volume Weighted Average Price
#     • HH/HL Pattern: Higher Highs + Higher Lows with recency weighting
#     • Momentum: Weighted rate of change favoring recent candles
    
#     WEIGHT DISTRIBUTION:
#     --------------------
#     • HH/HL Pattern: 25%
#     • RSI: 20%
#     • Volume Spike: 20%
#     • VWAP Position: 20%
#     • Momentum: 15%
    
#     Recency bias: Last 20% of candles receive ~50% of total weight
    
#     EXAMPLES:
#     ---------
#     • Quick scalp (next 10 min):
#       csv_path="nifty_data/NIFTY50_1M_20260106.csv", interval="1m", target_horizon="10min"
    
#     • Short trade (next 30 min):
#       csv_path="nifty_data/NIFTYBANK_5M_20260106.csv", interval="5m", target_horizon="30min"
    
#     • Intraday swing (next 1-2 hours):
#       csv_path="nifty_data/NIFTY50_15M_20260106.csv", interval="15m", target_horizon="1hr"
    
#     WORKFLOW:
#     ---------
#     1. First call get_stocks_data with appropriate interval and days_back=1
#     2. Then call this tool with the generated CSV path
#     3. Tool validates interval matches target_horizon
#     4. Scores all stocks and returns top 5
    
#     NOTES:
#     ------
#     • Designed for today's data only (intraday trading)
#     • Automatically adjusts weights based on available candle count
#     • Stocks with <5 candles are skipped
#     • Results saved to: intraday_top5_{interval}_{target_horizon}.csv
#     """
    
#     # Validate inputs
#     is_valid, message = validate_intraday_inputs(interval, target_horizon)
#     if not is_valid:
#         return f"ERROR: {message}"
    
#     try:
#         # Load CSV data
#         logger.info(f"Loading intraday data from {csv_path}")
#         df = pd.read_csv(csv_path)
#         df['DateTime'] = pd.to_datetime(df['DateTime'])
#         df = df.sort_values(['Symbol', 'DateTime']).reset_index(drop=True)
        
#         symbols = df['Symbol'].unique()
#         logger.info(f"Loaded {len(df)} candles for {len(symbols)} stocks")
        
#         # Score each stock
#         all_scores = []
#         skipped = 0
        
#         for symbol in symbols:
#             stock_df = df[df['Symbol'] == symbol].copy().reset_index(drop=True)
#             n_candles = len(stock_df)
            
#             if n_candles < 5:
#                 skipped += 1
#                 continue
            
#             weights = calculate_intraday_weights(n_candles)
#             scores = score_intraday_stock(stock_df, weights)
            
#             scores['Symbol'] = symbol
#             scores['Candles'] = n_candles
#             scores['Current_Price'] = round(stock_df['Close'].iloc[-1], 2)
#             scores['Day_Change_Pct'] = round(
#                 ((stock_df['Close'].iloc[-1] - stock_df['Open'].iloc[0]) / stock_df['Open'].iloc[0]) * 100, 2
#             )
            
#             all_scores.append(scores)
        
#         if not all_scores:
#             return "ERROR: No stocks with sufficient data (minimum 5 candles required)"
        
#         # Rank stocks
#         results_df = pd.DataFrame(all_scores)
#         results_df = results_df.sort_values('composite', ascending=False).reset_index(drop=True)
#         top_5 = results_df.head(5)
        
#         # Format output
#         output_lines = [
#             "=" * 70,
#             "INTRADAY STOCK ANALYZER - TOP 5 MOMENTUM PICKS",
#             f"Interval: {interval} | Target: {target_horizon}",
#             "=" * 70,
#             "",
#             f"{'Rank':<5} {'Symbol':<15} {'Score':<8} {'RSI':<6} {'Vol':<6} {'VWAP':<6} {'HH/HL':<6} {'Mom':<6} {'Chg%':<7}",
#             "-" * 80
#         ]
        
#         for idx, row in top_5.iterrows():
#             rank = idx + 1
#             output_lines.append(
#                 f"{rank:<5} {row['Symbol']:<15} {row['composite']:<8.1f} "
#                 f"{row['rsi']:<6.0f} {row['volume_spike']:<6.0f} {row['vwap_position']:<6.0f} "
#                 f"{row['hh_hl']:<6.0f} {row['momentum']:<6.0f} {row['Day_Change_Pct']:<+7.2f}"
#             )
        
#         # Detailed breakdown for top 3
#         output_lines.extend([
#             "",
#             "=" * 70,
#             "DETAILED ANALYSIS - TOP 3",
#             "=" * 70
#         ])
        
#         for idx, row in top_5.head(3).iterrows():
#             output_lines.extend([
#                 "",
#                 f"#{idx+1} {row['Symbol']}",
#                 "-" * 40,
#                 f"  Composite Score: {row['composite']:.1f}/100",
#                 f"  Current Price: Rs.{row['Current_Price']:.2f}",
#                 f"  Day Change: {row['Day_Change_Pct']:+.2f}%",
#                 f"  Candles Analyzed: {row['Candles']}",
#                 f"  Indicators:",
#                 f"    - RSI (7):        {row['rsi']:.0f}",
#                 f"    - Volume Spike:   {row['volume_spike']:.0f}",
#                 f"    - VWAP Position:  {row['vwap_position']:.0f}",
#                 f"    - HH/HL Pattern:  {row['hh_hl']:.0f}",
#                 f"    - Momentum:       {row['momentum']:.0f}"
#             ])
        
#         # Save results
#         output_file = f"intraday_top5_{interval}_{target_horizon}.csv"
#         results_df.to_csv(output_file, index=False)
        
#         output_lines.extend([
#             "",
#             "=" * 70,
#             f"Stocks analyzed: {len(all_scores)} | Skipped (low data): {skipped}",
#             f"Full results saved to: {output_file}",
#             "=" * 70
#         ])
        
#         logger.info(f"Intraday analysis complete. Top pick: {top_5.iloc[0]['Symbol']}")
        
#         return "\n".join(output_lines)
    
#     except FileNotFoundError:
#         return f"ERROR: CSV file not found: {csv_path}"
#     except Exception as e:
#         logger.error(f"Error in intraday analysis: {str(e)}")
#         return f"ERROR: {str(e)}"







# ============================================================
# ============================================================
# TOOL 3: SWING TRADE STOCK ANALYZER
# ============================================================

# Configuration
SWING_MIN_CANDLES = 50
SWING_MAX_CANDLES = 100
SWING_MIN_GAIN_PCT = 2.0

SWING_INDICATOR_WEIGHTS = {
    "rsi": 0.15,
    "macd": 0.15,
    "volume_trend": 0.15,
    "hh_hl": 0.30,
    "momentum": 0.15,
    "ma_position": 0.10
}

# ============================================================
# SWING HELPER FUNCTIONS
# ============================================================

def validate_swing_data(df):
    """Validate CSV has appropriate data for swing analysis"""
    symbols = df['Symbol'].unique()
    candle_counts = df.groupby('Symbol').size()
    avg_candles = candle_counts.mean()
    
    if avg_candles < SWING_MIN_CANDLES:
        return False, f"Insufficient data. Expected ~70 hourly candles (2 weeks), got avg {avg_candles:.0f}"
    
    if avg_candles > SWING_MAX_CANDLES:
        return False, f"Too much data. Expected ~70 hourly candles (2 weeks), got avg {avg_candles:.0f}. Use 2 weeks of 1h data."
    
    return True, f"Valid: {len(symbols)} stocks, avg {avg_candles:.0f} candles each"

def calculate_swing_weights(n_candles):
    """
    Generate steep decay weights for swing trading.
    Last 25% candles (~3-4 days) get ~50% weight.
    """
    if n_candles < 2:
        return np.array([1.0])
    
    # Steeper decay than intraday
    decay = np.exp(np.linspace(0, 4, n_candles))
    weights = decay / decay.sum()
    return weights

def calc_swing_rsi(closes, period=14):
    """RSI with standard period. Returns score 0-100."""
    if len(closes) < period + 1:
        return 50
    
    delta = closes.diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    current_rsi = rsi.iloc[-1]
    
    if pd.isna(current_rsi):
        return 50
    
    # Swing trading: favor 50-70 range (strong momentum)
    if 50 <= current_rsi <= 70:
        return 100
    elif 70 < current_rsi <= 80:
        return 80  # Still good for momentum
    elif 40 <= current_rsi < 50:
        return 60
    elif current_rsi > 80:
        return 40  # Overbought risk
    elif current_rsi < 40:
        return 30
    return 50

def calc_swing_macd(closes):
    """MACD histogram direction and crossover. Returns score 0-100."""
    if len(closes) < 26:
        return 50
    
    ema_12 = closes.ewm(span=12, adjust=False).mean()
    ema_26 = closes.ewm(span=26, adjust=False).mean()
    macd_line = ema_12 - ema_26
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    histogram = macd_line - signal_line
    
    if len(histogram) < 3:
        return 50
    
    current_hist = histogram.iloc[-1]
    prev_hist = histogram.iloc[-2]
    
    if pd.isna(current_hist):
        return 50
    
    score = 50
    
    # Histogram positive
    if current_hist > 0:
        score += 25
    
    # Histogram increasing
    if current_hist > prev_hist:
        score += 25
    
    # MACD above signal (bullish)
    if macd_line.iloc[-1] > signal_line.iloc[-1]:
        score += 0  # Already captured
    
    return min(score, 100)

def calc_swing_volume_trend(df):
    """Volume trend on up days. Returns score 0-100."""
    if len(df) < 10:
        return 50
    
    df = df.copy()
    df['Up'] = df['Close'] > df['Open']
    
    # Split into halves
    mid = len(df) // 2
    first_half = df.iloc[:mid]
    second_half = df.iloc[mid:]
    
    # Average volume on up days
    first_up_vol = first_half[first_half['Up']]['Volume'].mean()
    second_up_vol = second_half[second_half['Up']]['Volume'].mean()
    
    if pd.isna(first_up_vol) or first_up_vol == 0:
        return 50
    
    ratio = second_up_vol / first_up_vol if first_up_vol > 0 else 1
    
    if ratio >= 1.5:
        return 100  # Strong accumulation
    elif ratio >= 1.2:
        return 85
    elif ratio >= 1.0:
        return 70
    elif ratio >= 0.8:
        return 50
    else:
        return 30  # Distribution

def calc_swing_hh_hl(highs, lows, weights):
    """Higher Highs + Higher Lows with steep decay weights. Returns score 0-100."""
    if len(highs) < 5:
        return 50
    
    n = len(highs)
    if len(weights) != n:
        weights = calculate_swing_weights(n)
    
    hh_score = 0
    hl_score = 0
    max_score = 0
    
    for i in range(1, n):
        w = weights[i]
        max_score += w
        
        if highs.iloc[i] > highs.iloc[i-1]:
            hh_score += w
        
        if lows.iloc[i] > lows.iloc[i-1]:
            hl_score += w
    
    if max_score == 0:
        return 50
    
    combined = ((hh_score / max_score) * 50) + ((hl_score / max_score) * 50)
    return combined

def calc_swing_momentum(closes, weights):
    """Weighted rate of change. Returns score 0-100."""
    if len(closes) < 5:
        return 50
    
    returns = closes.pct_change().dropna()
    
    if len(returns) == 0:
        return 50
    
    w = weights[1:len(returns)+1] if len(weights) > len(returns) else calculate_swing_weights(len(returns))
    
    weighted_return = (returns.values * w[:len(returns)]).sum() / w[:len(returns)].sum()
    
    # Swing targets ~2%+ over 2-4 days
    if weighted_return > 0.02:
        return 100
    elif weighted_return > 0.015:
        return 90
    elif weighted_return > 0.01:
        return 80
    elif weighted_return > 0.005:
        return 65
    elif weighted_return > 0:
        return 50
    elif weighted_return > -0.01:
        return 35
    else:
        return 20

def calc_swing_ma_position(closes):
    """Price position relative to 9 EMA and 20 SMA. Returns score 0-100."""
    if len(closes) < 20:
        return 50
    
    ema_9 = closes.ewm(span=9, adjust=False).mean()
    sma_20 = closes.rolling(window=20).mean()
    
    current_price = closes.iloc[-1]
    current_ema9 = ema_9.iloc[-1]
    current_sma20 = sma_20.iloc[-1]
    
    if pd.isna(current_ema9) or pd.isna(current_sma20):
        return 50
    
    score = 0
    
    # Price above EMA 9
    if current_price > current_ema9:
        score += 35
    
    # Price above SMA 20
    if current_price > current_sma20:
        score += 35
    
    # EMA 9 above SMA 20 (trend alignment)
    if current_ema9 > current_sma20:
        score += 30
    
    return score

def calc_total_gain(df):
    """Calculate total percentage gain from first to last candle."""
    if len(df) < 2:
        return 0
    first_open = df['Open'].iloc[0]
    last_close = df['Close'].iloc[-1]
    return round(((last_close - first_open) / first_open) * 100, 2)

def score_swing_stock(df, weights):
    """Calculate composite score for swing trading."""
    scores = {}
    
    closes = df['Close']
    highs = df['High']
    lows = df['Low']
    
    scores['rsi'] = calc_swing_rsi(closes)
    scores['macd'] = calc_swing_macd(closes)
    scores['volume_trend'] = calc_swing_volume_trend(df)
    scores['hh_hl'] = calc_swing_hh_hl(highs, lows, weights)
    scores['momentum'] = calc_swing_momentum(closes, weights)
    scores['ma_position'] = calc_swing_ma_position(closes)
    
    composite = sum(
        scores[ind] * SWING_INDICATOR_WEIGHTS[ind]
        for ind in SWING_INDICATOR_WEIGHTS
    )
    scores['composite'] = round(composite, 2)
    
    return scores

# ============================================================
# MAIN MCP TOOL
# ============================================================

@mcp.tool()
def analyze_swing_stocks(csv_path: str) -> str:
    """
    Analyze stocks for swing trading (2-4 days, 2%+ gain target).
    
    INPUTS:
    -------
    csv_path (required): Path to CSV file with 2 weeks of hourly data
        • Must be output from get_stocks_data tool
        • Required: interval="1h", days_back=14
        • Columns: DateTime, Symbol, Interval, Open, High, Low, Close, Volume
    
    OUTPUT:
    -------
    Returns formatted string with:
        • Top 5 stocks ranked by composite swing score
        • Only stocks with 2%+ recent momentum included
        • Individual indicator scores for each stock
        • Detailed breakdown for top 3 picks
        • Saves full results to CSV file
    
    INDICATORS USED:
    ----------------
    • HH/HL Pattern (30%): Higher Highs + Higher Lows with steep recency weighting
    • RSI (15%): 14-period, sweet spot 50-70 for momentum
    • MACD (15%): Histogram direction and trend
    • Volume Trend (15%): Increasing volume on up days (accumulation)
    • Momentum (15%): Weighted rate of change, last 3-4 days heavy
    • MA Position (10%): Price vs 9 EMA and 20 SMA alignment
    
    WEIGHT DISTRIBUTION:
    --------------------
    Last 25% candles (~3-4 trading days) receive ~50% of total weight.
    Steep exponential decay favors recent price action.
    
    VALIDATION:
    -----------
    • Expects 50-100 candles per stock (~2 weeks of 1h data)
    • Rejects if data too little (<50) or too much (>100)
    • Filters out stocks with <2% recent gain
    
    EXAMPLE WORKFLOW:
    -----------------
    1. Call get_stocks_data:
       get_stocks_data(nifty_index="50", interval="1h", days_back=14)
    
    2. Call this tool:
       analyze_swing_stocks(csv_path="nifty_data/NIFTY50_1H_20260106.csv")
    
    3. Returns top 5 swing candidates with scores
    
    NOTES:
    ------
    • Designed for 2-4 day holding period
    • Minimum 2% gain filter applied
    • Best used with Nifty 50/100/200 or sector indices
    • Results saved to: swing_top5.csv
    """
    
    try:
        # Load CSV data
        logger.info(f"Loading swing data from {csv_path}")
        df = pd.read_csv(csv_path)
        df['DateTime'] = pd.to_datetime(df['DateTime'])
        df = df.sort_values(['Symbol', 'DateTime']).reset_index(drop=True)
        
        # Validate data
        is_valid, message = validate_swing_data(df)
        if not is_valid:
            return f"ERROR: {message}"
        
        symbols = df['Symbol'].unique()
        logger.info(f"Validated: {len(symbols)} stocks")
        
        # Score each stock
        all_scores = []
        skipped_low_data = 0
        skipped_low_gain = 0
        
        for symbol in symbols:
            stock_df = df[df['Symbol'] == symbol].copy().reset_index(drop=True)
            n_candles = len(stock_df)
            
            if n_candles < 20:
                skipped_low_data += 1
                continue
            
            # Check minimum gain threshold
            total_gain = calc_total_gain(stock_df)
            if total_gain < SWING_MIN_GAIN_PCT:
                skipped_low_gain += 1
                continue
            
            weights = calculate_swing_weights(n_candles)
            scores = score_swing_stock(stock_df, weights)
            
            scores['Symbol'] = symbol
            scores['Candles'] = n_candles
            scores['Current_Price'] = round(stock_df['Close'].iloc[-1], 2)
            scores['Total_Gain_Pct'] = total_gain
            
            all_scores.append(scores)
        
        if not all_scores:
            return f"ERROR: No stocks met criteria. Skipped: {skipped_low_data} (low data), {skipped_low_gain} (gain <2%)"
        
        # Rank stocks
        results_df = pd.DataFrame(all_scores)
        results_df = results_df.sort_values('composite', ascending=False).reset_index(drop=True)
        top_5 = results_df.head(5)
        
        # Format output
        output_lines = [
            "=" * 70,
            "SWING TRADE ANALYZER - TOP 5 MOMENTUM PICKS",
            "Target: 2-4 days | Min Gain: 2%+",
            "=" * 70,
            "",
            f"{'Rank':<5} {'Symbol':<15} {'Score':<8} {'HH/HL':<7} {'RSI':<6} {'MACD':<6} {'Vol':<6} {'Mom':<6} {'Gain%':<7}",
            "-" * 80
        ]
        
        for idx, row in top_5.iterrows():
            rank = idx + 1
            output_lines.append(
                f"{rank:<5} {row['Symbol']:<15} {row['composite']:<8.1f} "
                f"{row['hh_hl']:<7.0f} {row['rsi']:<6.0f} {row['macd']:<6.0f} "
                f"{row['volume_trend']:<6.0f} {row['momentum']:<6.0f} {row['Total_Gain_Pct']:<+7.2f}"
            )
        
        # Detailed breakdown for top 3
        output_lines.extend([
            "",
            "=" * 70,
            "DETAILED ANALYSIS - TOP 3",
            "=" * 70
        ])
        
        for idx, row in top_5.head(3).iterrows():
            output_lines.extend([
                "",
                f"#{idx+1} {row['Symbol']}",
                "-" * 40,
                f"  Composite Score: {row['composite']:.1f}/100",
                f"  Current Price: Rs.{row['Current_Price']:.2f}",
                f"  2-Week Gain: {row['Total_Gain_Pct']:+.2f}%",
                f"  Candles Analyzed: {row['Candles']}",
                f"  Indicators:",
                f"    - HH/HL Pattern:  {row['hh_hl']:.0f} (30%)",
                f"    - RSI (14):       {row['rsi']:.0f} (15%)",
                f"    - MACD:           {row['macd']:.0f} (15%)",
                f"    - Volume Trend:   {row['volume_trend']:.0f} (15%)",
                f"    - Momentum:       {row['momentum']:.0f} (15%)",
                f"    - MA Position:    {row['ma_position']:.0f} (10%)"
            ])
        

        # Save results
        output_dir = os.path.join(tempfile.gettempdir(), 'nifty_results')
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, "swing_top5.csv")
        results_df.to_csv(output_file, index=False)
        
        output_lines.extend([
            "",
            "=" * 70,
            f"Qualified stocks: {len(all_scores)} | Skipped: {skipped_low_data} (low data), {skipped_low_gain} (gain <2%)",
            f"Full results saved to: {output_file}",
            "=" * 70
        ])
        
        logger.info(f"Swing analysis complete. Top pick: {top_5.iloc[0]['Symbol']}")
        
        return "\n".join(output_lines)
    
    except FileNotFoundError:
        return f"ERROR: CSV file not found: {csv_path}"
    except Exception as e:
        logger.error(f"Error in swing analysis: {str(e)}")
        return f"ERROR: {str(e)}"


if __name__ == "__main__":
    logger.info("Starting Stock Analysis MCP Server...")
    mcp.run(transport="stdio")
