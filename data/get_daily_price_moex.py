"""
MOEX (Moscow Exchange) Data Fetcher
Fetches historical daily price data from Moscow Exchange API
and converts it to Alpha Vantage compatible format
"""

import requests
import json
import time
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import os


# IMOEX Index constituents (top 50 most liquid stocks on Moscow Exchange)
# Updated as of 2025 - you may want to verify current composition
all_imoex_symbols = [
    # Top tier - highest liquidity
    "SBER",   # Sberbank
    "GAZP",   # Gazprom
    "LKOH",   # Lukoil
    "GMKN",   # Norilsk Nickel
    "NVTK",   # Novatek
    "SBERP",  # Sberbank Preferred
    "YNDX",   # Yandex
    "ROSN",   # Rosneft
    "TATN",   # Tatneft
    "MGNT",   # Magnit
    
    # Second tier
    "SNGS",   # Surgutneftegaz
    "ALRS",   # Alrosa
    "VTBR",   # VTB Bank
    "MOEX",   # Moscow Exchange
    "PLZL",   # Polyus
    "MTSS",   # MTS
    "NLMK",   # NLMK
    "PHOR",   # PhosAgro
    "CHMF",   # Severstal
    "RUAL",   # Rusal
    
    # Third tier
    "IRAO",   # Inter RAO
    "FEES",   # FGC UES
    "AFKS",   # AFK Sistema
    "POLY",   # Polymetal
    "TCSG",   # TCS Group
    "HYDR",   # RusHydro
    "TRNFP",  # Transneft Preferred
    "AFLT",   # Aeroflot
    "PIKK",   # PIK Group
    "FIVE",   # X5 Retail Group
    
    # Additional constituents
    "CBOM",   # Credit Bank of Moscow
    "OZON",   # Ozon
    "FIXP",   # Fix Price
    "SMLT",   # Samolet
    "BELU",   # Eurochem
    "MAGN",   # MMK
    "RNFT",   # RussNeft
    "UPRO",   # Unipro
    "SGZH",   # Segezha Group
    "SIBN",   # Gazprom Neft
    "TRMK",   # TMK
    "TATNP",  # Tatneft Preferred
    "SNGS",   # Surgut Preferred
    "MVID",   # M.video
    "DSKY",   # Detsky Mir
]


class MOEXDataFetcher:
    """Fetches and transforms MOEX data to Alpha Vantage compatible format"""
    
    BASE_URL = "https://iss.moex.com/iss"
    
    def __init__(self, start_date: Optional[str] = None, end_date: Optional[str] = None):
        """
        Initialize MOEX data fetcher
        
        Args:
            start_date: Start date in YYYY-MM-DD format (default: 100 days ago)
            end_date: End date in YYYY-MM-DD format (default: today)
        """
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")
        
        if start_date is None:
            # Default to 100 days of history (Alpha Vantage compact mode)
            start_date = (datetime.now() - timedelta(days=100)).strftime("%Y-%m-%d")
        
        self.start_date = start_date
        self.end_date = end_date
        
    def fetch_historical_data(self, symbol: str) -> Optional[Dict]:
        """
        Fetch historical data from MOEX API
        
        Args:
            symbol: Stock symbol (e.g., 'SBER')
            
        Returns:
            Dictionary with historical data or None if error
        """
        url = f"{self.BASE_URL}/history/engines/stock/markets/shares/securities/{symbol}.json"
        params = {
            "from": self.start_date,
            "till": self.end_date,
            "start": 0  # Start from first record
        }
        
        all_data = []
        
        try:
            while True:
                response = requests.get(url, params=params, timeout=30)
                response.raise_for_status()
                
                data = response.json()
                
                if "history" not in data:
                    print(f"Warning: No 'history' key in response for {symbol}")
                    break
                
                history = data["history"]
                columns = history.get("columns", [])
                rows = history.get("data", [])
                
                if not rows:
                    break  # No more data
                
                all_data.extend(rows)
                
                # MOEX API pagination: check if there's more data
                # MOEX returns max 100 records per request
                if len(rows) < 100:
                    break
                    
                params["start"] += len(rows)
                time.sleep(0.1)  # Be nice to the API
            
            if not all_data:
                print(f"No data found for {symbol}")
                return None
            
            return {
                "columns": columns,
                "data": all_data,
                "symbol": symbol
            }
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None
    
    def transform_to_alpha_vantage_format(self, moex_data: Dict) -> Dict:
        """
        Transform MOEX data format to Alpha Vantage compatible format
        
        Args:
            moex_data: Raw data from MOEX API
            
        Returns:
            Dictionary in Alpha Vantage format
        """
        if not moex_data:
            return None
        
        symbol = moex_data["symbol"]
        columns = moex_data["columns"]
        rows = moex_data["data"]
        
        # Find column indices
        try:
            date_idx = columns.index("TRADEDATE")
            open_idx = columns.index("OPEN")
            high_idx = columns.index("HIGH")
            low_idx = columns.index("LOW")
            close_idx = columns.index("CLOSE")
            volume_idx = columns.index("VOLUME")
            boardid_idx = columns.index("BOARDID")
        except ValueError as e:
            print(f"Missing required column: {e}")
            return None
        
        # Build time series - only use main board (TQBR) data
        time_series = {}
        last_refreshed = None
        
        for row in rows:
            # Filter for main trading board only
            if row[boardid_idx] != "TQBR":
                continue
            
            trade_date = row[date_idx]
            open_price = row[open_idx]
            high_price = row[high_idx]
            low_price = row[low_idx]
            close_price = row[close_idx]
            volume = row[volume_idx]
            
            # Skip rows with missing data
            if any(v is None for v in [open_price, high_price, low_price, close_price, volume]):
                continue
            
            # Convert to strings with proper formatting
            time_series[trade_date] = {
                "1. open": f"{open_price:.4f}",
                "2. high": f"{high_price:.4f}",
                "3. low": f"{low_price:.4f}",
                "4. close": f"{close_price:.4f}",
                "5. volume": str(int(volume))
            }
            
            if last_refreshed is None or trade_date > last_refreshed:
                last_refreshed = trade_date
        
        # Build Alpha Vantage compatible structure
        result = {
            "Meta Data": {
                "1. Information": "Daily Prices (open, high, low, close) and Volumes",
                "2. Symbol": symbol,
                "3. Last Refreshed": last_refreshed or "N/A",
                "4. Output Size": "Compact",
                "5. Time Zone": "Europe/Moscow",
                "6. Data Source": "Moscow Exchange (MOEX)"
            },
            "Time Series (Daily)": time_series
        }
        
        return result
    
    def get_daily_price(self, symbol: str, save_to_file: bool = True) -> Optional[Dict]:
        """
        Fetch and transform daily price data for a symbol
        
        Args:
            symbol: Stock symbol
            save_to_file: Whether to save to JSON file
            
        Returns:
            Transformed data in Alpha Vantage format
        """
        print(f"Fetching data for {symbol}...")
        
        moex_data = self.fetch_historical_data(symbol)
        if not moex_data:
            return None
        
        transformed_data = self.transform_to_alpha_vantage_format(moex_data)
        if not transformed_data:
            return None
        
        if save_to_file:
            output_file = f'./daily_prices_{symbol}.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(transformed_data, f, ensure_ascii=False, indent=4)
            print(f"✓ Saved {symbol} to {output_file}")
        
        return transformed_data


def fetch_imoex_index_data():
    """Fetch IMOEX index ETF data as benchmark"""
    # IMOEX is the index itself, fetch using different endpoint
    fetcher = MOEXDataFetcher()
    
    url = f"{fetcher.BASE_URL}/history/engines/stock/markets/index/securities/IMOEX.json"
    params = {
        "from": fetcher.start_date,
        "till": fetcher.end_date,
        "start": 0
    }
    
    all_data = []
    
    try:
        while True:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            history = data.get("history", {})
            columns = history.get("columns", [])
            rows = history.get("data", [])
            
            if not rows:
                break
            
            all_data.extend(rows)
            
            if len(rows) < 100:
                break
                
            params["start"] += len(rows)
            time.sleep(0.1)
        
        if not all_data:
            print("No IMOEX index data found")
            return None
        
        # Transform IMOEX index data
        moex_data = {
            "columns": columns,
            "data": all_data,
            "symbol": "IMOEX"
        }
        
        fetcher_obj = MOEXDataFetcher()
        transformed = fetcher_obj.transform_to_alpha_vantage_format(moex_data)
        
        if transformed:
            # Save both as IMOEX and as AIMOEX (similar to QQQ/AQQQ pattern)
            with open('./daily_prices_IMOEX.json', 'w', encoding='utf-8') as f:
                json.dump(transformed, f, ensure_ascii=False, indent=4)
            with open('./Adaily_prices_IMOEX.json', 'w', encoding='utf-8') as f:
                json.dump(transformed, f, ensure_ascii=False, indent=4)
            print("✓ Saved IMOEX index data")
        
        return transformed
        
    except Exception as e:
        print(f"Error fetching IMOEX index: {e}")
        return None


def main():
    """Main execution function"""
    print("=" * 60)
    print("MOEX Data Fetcher - Moscow Exchange API")
    print("=" * 60)
    print(f"Fetching data for {len(all_imoex_symbols)} stocks")
    print("=" * 60)
    
    # Initialize fetcher with date range
    fetcher = MOEXDataFetcher()
    
    success_count = 0
    failed_symbols = []
    
    # Fetch data for all IMOEX symbols
    for i, symbol in enumerate(all_imoex_symbols, 1):
        print(f"\n[{i}/{len(all_imoex_symbols)}] Processing {symbol}...")
        
        result = fetcher.get_daily_price(symbol, save_to_file=True)
        
        if result:
            success_count += 1
        else:
            failed_symbols.append(symbol)
            print(f"✗ Failed to fetch {symbol}")
        
        # Rate limiting - be respectful to MOEX API
        time.sleep(0.2)
    
    # Fetch IMOEX index as benchmark
    print("\n" + "=" * 60)
    print("Fetching IMOEX Index data...")
    fetch_imoex_index_data()
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"✓ Successfully fetched: {success_count}/{len(all_imoex_symbols)}")
    
    if failed_symbols:
        print(f"✗ Failed symbols: {', '.join(failed_symbols)}")
    
    print("\nNext steps:")
    print("1. Run: python merge_jsonl.py  (to merge all data)")
    print("2. Update configuration files with IMOEX symbols")
    print("3. Test with: python main.py")
    print("=" * 60)


if __name__ == "__main__":
    main()

