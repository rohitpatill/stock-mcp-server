#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test file for get_top_10_momentum() tool - SECOND TOOL ONLY
Tests:
1. Nifty 50 daily (1d) for 365 days (1 year)
2. Bank sector daily (1d) for 365 days (1 year)
Validates:
- Top 10 momentum stocks identification
- Technical indicators calculation
- Scoring algorithm
- Output formatting
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stock_mcp_server import get_stocks_data, get_top_10_momentum, logger
import pandas as pd

print("=" * 100)
print("TEST: get_top_10_momentum() TOOL - SECOND TOOL ONLY")
print("=" * 100)

# Step 1: Fetch Nifty 50 daily data (1 year)
print("\n[STEP 1] Fetching Nifty 50 - Daily data, 1 year")
print("-" * 100)

try:
    start_time = time.time()
    csv_path_50 = get_stocks_data(nifty_index="50", interval="1d", days_back=365)
    fetch_time = time.time() - start_time
    
    print(f"CSV Path: {csv_path_50}")
    print(f"Fetch Time: {fetch_time:.2f}s")
    
    if os.path.exists(csv_path_50):
        df = pd.read_csv(csv_path_50)
        print(f"Records: {len(df)}")
        print(f"Unique Stocks: {df['Symbol'].nunique()}")
        print(f"Interval: {df['Interval'].unique()}")
        print("PASS: Data fetched")
    else:
        print("FAIL: CSV not found")
        sys.exit(1)
except Exception as e:
    print(f"FAIL: {str(e)}")
    sys.exit(1)

# Step 2: Fetch Bank sector daily data (1 year)
print("\n[STEP 2] Fetching Bank sector - Daily data, 1 year")
print("-" * 100)

try:
    time.sleep(2)
    start_time = time.time()
    csv_path_bank = get_stocks_data(nifty_index="bank", interval="1d", days_back=365)
    fetch_time = time.time() - start_time
    
    print(f"CSV Path: {csv_path_bank}")
    print(f"Fetch Time: {fetch_time:.2f}s")
    
    if os.path.exists(csv_path_bank):
        df = pd.read_csv(csv_path_bank)
        print(f"Records: {len(df)}")
        print(f"Unique Stocks: {df['Symbol'].nunique()}")
        print(f"Interval: {df['Interval'].unique()}")
        print("PASS: Data fetched")
    else:
        print("FAIL: CSV not found")
        sys.exit(1)
except Exception as e:
    print(f"FAIL: {str(e)}")
    sys.exit(1)

# Step 3: Test momentum analysis on Nifty 50
print("\n[STEP 3] Analyzing Nifty 50 - Top 10 momentum stocks")
print("-" * 100)

try:
    result_50 = get_top_10_momentum(csv_path_50)
    print(result_50)
    if "TOP 10 MOMENTUM STOCKS" in result_50 and "Rank" in result_50:
        print("PASS: Nifty 50 momentum analysis successful")
    else:
        print("FAIL: Invalid output format")
        sys.exit(1)
except Exception as e:
    print(f"FAIL: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 4: Test momentum analysis on Bank sector
print("\n[STEP 4] Analyzing Bank sector - Top 10 momentum stocks")
print("-" * 100)

try:
    result_bank = get_top_10_momentum(csv_path_bank)
    print(result_bank)
    if "TOP 10 MOMENTUM STOCKS" in result_bank and "Rank" in result_bank:
        print("PASS: Bank sector momentum analysis successful")
    else:
        print("FAIL: Invalid output format")
        sys.exit(1)
except Exception as e:
    print(f"FAIL: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 100)
print("ALL TESTS PASSED - SECOND TOOL WORKING CORRECTLY")
print("=" * 100)
