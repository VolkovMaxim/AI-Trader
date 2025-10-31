#!/usr/bin/env python
"""
Test script to verify MOEX integration is working correctly
"""

import json
import os
from datetime import datetime

def test_merged_data():
    """Test that merged.jsonl exists and has correct data"""
    print("=" * 60)
    print("Testing MOEX Data Integration")
    print("=" * 60)
    
    merged_file = "data/merged.jsonl"
    
    if not os.path.exists(merged_file):
        print("❌ FAIL: merged.jsonl not found!")
        print("   Run: cd data && python merge_jsonl.py")
        return False
    
    print("✓ merged.jsonl exists")
    
    # Read and validate data
    stocks = {}
    with open(merged_file, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            data = json.loads(line)
            symbol = data.get('Meta Data', {}).get('2. Symbol')
            if symbol:
                stocks[symbol] = data
    
    print(f"✓ Found {len(stocks)} stocks in merged.jsonl")
    
    # Check expected IMOEX stocks
    expected_stocks = [
        "SBER", "GAZP", "LKOH", "GMKN", "NVTK",
        "ROSN", "TATN", "MGNT", "VTBR", "MOEX"
    ]
    
    missing = []
    for symbol in expected_stocks:
        if symbol in stocks:
            print(f"  ✓ {symbol}")
        else:
            print(f"  ✗ {symbol} - MISSING")
            missing.append(symbol)
    
    if missing:
        print(f"\n❌ Missing stocks: {', '.join(missing)}")
        return False
    
    # Validate data structure
    print("\n✓ Validating data structure...")
    test_symbol = "SBER"
    test_data = stocks.get(test_symbol)
    
    if not test_data:
        print(f"❌ Cannot find {test_symbol} for validation")
        return False
    
    # Check metadata
    meta = test_data.get('Meta Data', {})
    assert meta.get('2. Symbol') == test_symbol, "Symbol mismatch"
    refresh_date = meta.get('3. Last Refreshed')
    if refresh_date:
        print(f"  ✓ Last Refreshed: {refresh_date}")
    print(f"  ✓ Metadata valid for {test_symbol}")
    
    # Check time series
    series = test_data.get('Time Series (Daily)', {})
    if not series:
        print(f"❌ No time series data for {test_symbol}")
        return False
    
    dates = sorted(series.keys())
    print(f"  ✓ {len(dates)} days of data ({dates[0]} to {dates[-1]})")
    
    # Check OHLCV data for a random date (use second-to-last as latest may only have buy price)
    if len(dates) > 1:
        sample_date = dates[-2]
    else:
        sample_date = dates[-1]
    sample_bar = series[sample_date]
    
    required_fields = ['1. buy price', '2. high', '3. low', '4. sell price', '5. volume']
    for field in required_fields:
        if field not in sample_bar:
            print(f"  ✗ Missing field: {field}")
            return False
    
    print(f"  ✓ OHLCV fields present for {sample_date}")
    print(f"    Open: {sample_bar.get('1. buy price')}")
    print(f"    High: {sample_bar.get('2. high')}")
    print(f"    Low: {sample_bar.get('3. low')}")
    print(f"    Close: {sample_bar.get('4. sell price')}")
    print(f"    Volume: {sample_bar.get('5. volume')}")
    
    # Check timezone
    timezone = meta.get('5. Time Zone')
    if 'Moscow' in str(timezone):
        print(f"  ✓ Timezone correct: {timezone}")
    else:
        print(f"  ⚠ Timezone may be incorrect: {timezone}")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Update configs/default_config.json with date range:")
    print(f"   init_date: {dates[0]}")
    print(f"   end_date: {dates[-1]}")
    print("\n2. Start MCP services:")
    print("   cd agent_tools && python start_mcp_services.py")
    print("\n3. Run trading simulation:")
    print("   python main.py configs/default_config.json")
    print("=" * 60)
    
    return True


def test_symbol_lists():
    """Test that all files have been updated with IMOEX symbols"""
    print("\n" + "=" * 60)
    print("Testing Symbol Lists")
    print("=" * 60)
    
    files_to_check = [
        "tools/price_tools.py",
        "agent/base_agent/base_agent.py",
        "prompts/agent_prompt.py",
        "data/merge_jsonl.py"
    ]
    
    all_good = True
    
    for filepath in files_to_check:
        if not os.path.exists(filepath):
            print(f"✗ {filepath} - NOT FOUND")
            all_good = False
            continue
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for IMOEX symbols
        if 'SBER' in content and 'GAZP' in content:
            print(f"✓ {filepath} - Contains IMOEX symbols")
        else:
            print(f"✗ {filepath} - Missing IMOEX symbols")
            all_good = False
        
        # Warn if still has NASDAQ references
        if 'all_nasdaq_100_symbols' in content and '# all_nasdaq_100_symbols' not in content:
            print(f"  ⚠ Still has active NASDAQ-100 references")
    
    if all_good:
        print("\n✅ All symbol lists updated")
    else:
        print("\n❌ Some files need updating")
    
    return all_good


def test_moex_fetcher():
    """Test that MOEX fetcher exists"""
    print("\n" + "=" * 60)
    print("Testing MOEX Fetcher")
    print("=" * 60)
    
    fetcher_file = "data/get_daily_price_moex.py"
    
    if not os.path.exists(fetcher_file):
        print(f"❌ {fetcher_file} not found")
        return False
    
    print(f"✓ {fetcher_file} exists")
    
    # Check if it has the right class
    with open(fetcher_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'MOEXDataFetcher' in content:
        print("✓ MOEXDataFetcher class found")
    else:
        print("✗ MOEXDataFetcher class not found")
        return False
    
    if 'iss.moex.com' in content:
        print("✓ MOEX API endpoint configured")
    else:
        print("✗ MOEX API endpoint not found")
        return False
    
    print("✅ MOEX fetcher ready")
    return True


if __name__ == "__main__":
    try:
        # Run all tests
        test1 = test_moex_fetcher()
        test2 = test_symbol_lists()
        test3 = test_merged_data()
        
        print("\n" + "=" * 60)
        if test1 and test2 and test3:
            print("🎉 ALL TESTS PASSED - MOEX INTEGRATION COMPLETE!")
        else:
            print("⚠️  SOME TESTS FAILED - CHECK OUTPUT ABOVE")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ TEST ERROR: {e}")
        import traceback
        traceback.print_exc()

