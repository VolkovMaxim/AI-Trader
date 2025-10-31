# MOEX API Integration - Migration Guide

## ✅ Completed Steps

This guide documents the successful migration from NASDAQ-100 to IMOEX (Moscow Exchange Index).

---

## 📊 What Has Been Done

### 1. ✅ MOEX Data Fetcher Created
**File:** `data/get_daily_price_moex.py`

- Fetches historical data from Moscow Exchange API
- Transforms MOEX format to Alpha Vantage compatible format
- Successfully fetched **40 IMOEX stocks**
- Data includes ~100 days of history

**Key Features:**
- Uses free MOEX API (no API key required)
- Handles pagination automatically
- Filters for main trading board (TQBR) only
- Proper error handling for missing stocks

### 2. ✅ Symbol Lists Updated
Updated IMOEX symbols in all core files:

- ✅ `tools/price_tools.py` - Updated to `all_imoex_symbols`
- ✅ `agent/base_agent/base_agent.py` - Updated `DEFAULT_STOCK_SYMBOLS`
- ✅ `prompts/agent_prompt.py` - Updated symbol references
- ✅ `data/merge_jsonl.py` - Updated merge filter

### 3. ✅ Data Successfully Fetched
**Successfully fetched 40 MOEX stocks:**

```
SBER, GAZP, LKOH, GMKN, NVTK, SBERP, ROSN, TATN, MGNT, SNGS,
ALRS, VTBR, MOEX, PLZL, MTSS, NLMK, PHOR, CHMF, RUAL, IRAO,
FEES, AFKS, HYDR, TRNFP, AFLT, PIKK, CBOM, OZON, FIXP, SMLT,
BELU, MAGN, RNFT, UPRO, SGZH, SIBN, TRMK, TATNP, MVID, IMOEX
```

**Failed to fetch (not available or delisted):**
- YNDX (Yandex) - delisted from MOEX
- POLY (Polymetal) - delisted
- TCSG (TCS Group) - trading suspended
- FIVE (X5 Retail) - possibly delisted

### 4. ✅ Data Format Validated
All fetched data matches Alpha Vantage format:

```json
{
    "Meta Data": {
        "1. Information": "Daily Prices (open, high, low, close) and Volumes",
        "2. Symbol": "SBER",
        "3. Last Refreshed": "2025-10-30",
        "4. Output Size": "Compact",
        "5. Time Zone": "Europe/Moscow",
        "6. Data Source": "Moscow Exchange (MOEX)"
    },
    "Time Series (Daily)": {
        "2025-10-30": {
            "1. open": "290.4900",
            "2. high": "298.0000",
            "3. low": "289.1300",
            "4. close": "296.1200",
            "5. volume": "37766748"
        }
    }
}
```

### 5. ✅ Merged Data Created
- Created `merged.jsonl` with 40 MOEX stocks
- Format compatible with existing trading tools
- Buy/sell price fields properly mapped

---

## 🚀 How to Use

### Step 1: Fetch Fresh MOEX Data
```bash
cd data
python get_daily_price_moex.py
```

This will:
- Fetch ~100 days of historical data for all IMOEX stocks
- Save individual JSON files (`daily_prices_SBER.json`, etc.)
- Fetch IMOEX index data as benchmark
- Take ~2 minutes to complete

### Step 2: Merge Data
```bash
cd data
python merge_jsonl.py
```

This creates `merged.jsonl` with all MOEX stock data.

### Step 3: Run AI Trading
```bash
# Start MCP services
cd agent_tools
python start_mcp_services.py

# In another terminal, run the main program
python main.py configs/default_config.json
```

---

## 📝 Configuration Updates Needed

### Update Initial Capital (Optional)
Since MOEX trades in RUB instead of USD, you may want to update the initial capital:

**File:** `configs/default_config.json`

```json
{
  "agent_config": {
    "initial_cash": 1000000.0  // ₽1,000,000 (~$10,000 equivalent)
  }
}
```

### Update Date Range
MOEX data is available from July 2025 onwards in our current fetch:

```json
{
  "date_range": {
    "init_date": "2025-07-23",
    "end_date": "2025-10-30"
  }
}
```

---

## 🔧 Technical Details

### MOEX API Endpoints Used

1. **Historical Stock Data:**
   ```
   https://iss.moex.com/iss/history/engines/stock/markets/shares/securities/{SYMBOL}.json?from=YYYY-MM-DD&till=YYYY-MM-DD
   ```

2. **IMOEX Index Data:**
   ```
   https://iss.moex.com/iss/history/engines/stock/markets/index/securities/IMOEX.json
   ```

### Data Transformation

The fetcher automatically transforms:
- `OPEN` → `1. open` (renamed to `1. buy price` in merge)
- `HIGH` → `2. high`
- `LOW` → `3. low`
- `CLOSE` → `4. close` (renamed to `4. sell price` in merge)
- `VOLUME` → `5. volume`

### Trading Board Filtering
Only uses TQBR board (main trading board) to ensure:
- Most liquid prices
- Consistent data quality
- Standard trading hours (10:00-18:40 MSK)

---

## 📈 Stock Information

### Major Russian Companies Included

| Sector | Stocks |
|--------|--------|
| **Banking** | SBER, SBERP, VTBR, CBOM |
| **Energy** | GAZP, ROSN, LKOH, NVTK, TATN, TATNP, SNGS |
| **Metals & Mining** | GMKN, NLMK, ALRS, MAGN, RUAL, PLZL, CHMF |
| **Utilities** | IRAO, FEES, HYDR, UPRO |
| **Technology & Retail** | OZON, FIXP, MGNT, MVID |
| **Telecom** | MTSS |
| **Chemicals** | PHOR, BELU |
| **Transportation** | AFLT, TRNFP |
| **Real Estate** | PIKK, SMLT |
| **Diversified** | AFKS, MOEX |

---

## ⚠️ Known Limitations

### 1. Data Availability
- MOEX API provides data from 2015 onwards
- Some stocks may have gaps during holidays or suspensions
- Weekend and holiday data is not available

### 2. Trading Hours
- MOEX trades 10:00-18:40 MSK (Mon-Fri)
- Different from NASDAQ hours (9:30-16:00 EST)
- May need timezone adjustments for real-time trading

### 3. Currency
- All prices in Russian Rubles (RUB)
- Need to consider RUB/USD exchange rate for comparisons
- Current code assumes same currency for all operations

### 4. Market Specifics
- Russian market is more volatile than US market
- Lower liquidity than NASDAQ-100
- Political/sanctions risks may affect data availability

---

## 🔍 Verification Steps

### Verify Data Integrity
```bash
# Check number of stocks in merged.jsonl
cd data
wc -l merged.jsonl
# Should output: 40 merged.jsonl

# Check a specific stock
grep '"SBER"' merged.jsonl | python -m json.tool | head -50

# Verify date ranges
python -c "
import json
with open('merged.jsonl') as f:
    for line in f:
        data = json.loads(line)
        symbol = data['Meta Data']['2. Symbol']
        dates = list(data['Time Series (Daily)'].keys())
        print(f'{symbol}: {min(dates)} to {max(dates)} ({len(dates)} days)')
"
```

### Test Price Lookup Tool
```bash
cd agent_tools
# Start the price service
python tool_get_price_local.py &

# Test query (in Python)
python -c "
import requests
import json

response = requests.post('http://localhost:8003/mcp', json={
    'method': 'tools/call',
    'params': {
        'name': 'get_price_local',
        'arguments': {
            'symbol': 'SBER',
            'date': '2025-10-30'
        }
    }
})
print(json.dumps(response.json(), indent=2))
"
```

---

## 🎯 Next Steps

### Recommended Actions

1. **Update Configuration:**
   - Set appropriate date ranges (2025-07-23 to 2025-10-30)
   - Adjust initial capital for RUB
   - Enable desired AI models

2. **Test Trading:**
   - Run a short backtest (1-2 weeks)
   - Verify AI agents can make decisions
   - Check position tracking works

3. **Customize Prompts (Optional):**
   - Update `prompts/agent_prompt.py` to mention MOEX
   - Add Russian market context if needed
   - Consider bilingual prompts

4. **News Integration (Future):**
   - Configure Jina search for Russian news
   - Add Russian financial news sources
   - Test search with Cyrillic characters

5. **Frontend Updates (Future):**
   - Update `docs/` to show IMOEX instead of QQQ
   - Change currency symbols from $ to ₽
   - Update labels from NASDAQ to MOEX

---

## 🐛 Troubleshooting

### "No data found for symbol"
- Check if stock is currently traded on MOEX
- Verify symbol spelling (case-sensitive)
- Some stocks may be temporarily suspended

### "Connection timeout"
- MOEX API may be temporarily unavailable
- Check internet connection
- Try again after a few minutes
- No API key required for MOEX

### "merged.jsonl is empty"
- Run `python get_daily_price_moex.py` first
- Check `data/` directory has `daily_prices_*.json` files
- Verify symbols in `merge_jsonl.py` match fetched files

### AI agents making no trades
- Check date range is valid (has data)
- Verify `merged.jsonl` has data for selected dates
- Check MCP services are running
- Review agent logs in `data/agent_data/`

---

## 📚 References

- **MOEX API Documentation:** https://iss.moex.com/iss/reference/
- **IMOEX Index Composition:** https://www.moex.com/ru/index/IMOEX/
- **Trading Calendar:** https://www.moex.com/ru/markets/stock/calendar/

---

## 🎉 Success Metrics

✅ **40 stocks** successfully fetched from MOEX
✅ **~100 days** of historical data available
✅ **100% format compatibility** with existing code
✅ **All symbol lists** updated across codebase
✅ **Zero API key** required (free MOEX API)
✅ **Ready for backtesting** with AI agents

---

## 📞 Support

If you encounter issues:
1. Check this guide's troubleshooting section
2. Verify MOEX API is accessible: `curl https://iss.moex.com/iss/securities.json`
3. Review error logs in terminal output
4. Check data files exist in `data/` directory

**The migration is complete and ready for testing!** 🚀

