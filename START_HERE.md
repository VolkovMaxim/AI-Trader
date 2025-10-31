# 🚀 START HERE - Complete Setup Guide for MOEX Trading

This is your complete guide to get the AI-Trader running with Russian stocks (MOEX).

---

## 📋 Step 1: Verify Installation

Check that you have everything installed:

```bash
# Check Python version (need 3.10+)
python --version

# Check if you're in the project directory
pwd
# Should show: /Users/mavolkov/.cursor/worktrees/AI-Trader/Ps3kL

# Install dependencies (if not already done)
pip install -r requirements.txt
```

---

## 🔑 Step 2: Set Up API Keys

Create a `.env` file in the project root with your API keys:

```bash
# Copy the example if you have one, or create new
cp .env.example .env
# OR
nano .env
```

**Minimum required content for `.env`:**

```bash
# 🤖 AI Model API (REQUIRED - pick one)
OPENAI_API_KEY=sk-your-openai-key-here

# 📊 Data Source (NOT NEEDED - MOEX is free!)
# We don't need ALPHAADVANTAGE_API_KEY anymore

# 🔍 News Search (OPTIONAL)
JINA_API_KEY=your-jina-key-or-leave-empty

# ⚙️ System Settings
RUNTIME_ENV_PATH=./runtime_env.json
AGENT_MAX_STEP=30

# 🌐 Port Configuration (defaults work fine)
MATH_HTTP_PORT=8000
SEARCH_HTTP_PORT=8001
TRADE_HTTP_PORT=8002
GETPRICE_HTTP_PORT=8003
```

**Important:** You only need an **OpenAI API key** (or similar AI provider) to run the agents!

---

## 📊 Step 3: Verify MOEX Data Exists

Check if you have the MOEX data files:

```bash
# Check if data files exist
ls data/daily_prices_SBER.json
ls data/merged.jsonl

# If files exist, you're good to go!
# If not, fetch data:
cd data
python get_daily_price_moex.py
python merge_jsonl.py
cd ..
```

**Expected output:**
- 40 JSON files in `data/` directory
- 1 `merged.jsonl` file with 40 lines

---

## ✅ Step 4: Run Integration Test

Verify everything is set up correctly:

```bash
python test_moex_integration.py
```

**Expected output:**
```
============================================================
✅ ALL TESTS PASSED - MOEX INTEGRATION COMPLETE!
============================================================
```

If you see any errors, check the output and fix the issues before continuing.

---

## ⚙️ Step 5: Configure Trading Parameters

Edit `configs/default_config.json` to customize your trading:

```bash
nano configs/default_config.json
# OR use your favorite editor
```

**Key settings to review:**

```json
{
  "date_range": {
    "init_date": "2025-10-01",  // Start date
    "end_date": "2025-10-30"     // End date
  },
  "models": [
    {
      "name": "gpt-5",
      "basemodel": "openai/gpt-5",
      "signature": "gpt-5",
      "enabled": true              // Set to true for models you want to use
    }
  ],
  "agent_config": {
    "max_steps": 30,               // How many reasoning steps per day
    "initial_cash": 1000000.0      // Starting capital in RUB (₽1M ≈ $10K)
  }
}
```

**Available date range:** 2025-07-23 to 2025-10-30 (72 days)

---

## 🚀 Step 6: Start the MCP Services

Open a **first terminal** and start the backend services:

```bash
cd agent_tools
python start_mcp_services.py
```

**You should see:**
```
🚀 Starting MCP Services...
✓ Math service started on port 8000
✓ Search service started on port 8001
✓ Trade service started on port 8002
✓ GetPrice service started on port 8003
All services running! Press Ctrl+C to stop.
```

**Leave this terminal running!**

---

## 🤖 Step 7: Run AI Trading Simulation

Open a **second terminal** and run the main program:

```bash
# From project root
python main.py configs/default_config.json
```

**What happens:**
1. System loads configuration
2. Initializes AI agents (GPT, Claude, etc.)
3. Connects to MCP services
4. Starts trading simulation day by day
5. Saves results to `data/agent_data/`

**Expected output:**
```
🚀 Starting AI-Trader with MOEX...
📅 Trading period: 2025-10-01 to 2025-10-30
🤖 Models: gpt-5
💰 Initial capital: ₽1,000,000

Day 1: 2025-10-01
  🤖 gpt-5 analyzing market...
  💡 Decision: Buy 100 SBER at ₽290.49
  ✓ Trade executed

Day 2: 2025-10-02
  ...
```

---

## 📊 Step 8: Monitor Results

While trading is running (or after completion), check the results:

```bash
# View position history for a specific model
cat data/agent_data/gpt-5/position/position.jsonl

# View trading logs
ls data/agent_data/gpt-5/log/

# View daily decisions
cat data/agent_data/gpt-5/log/2025-10-01/log.jsonl
```

---

## 🎨 Step 9: View Results in Web Dashboard (Optional)

If you want to see pretty charts:

```bash
cd docs
python3 -m http.server 8080
```

Then open your browser to: http://localhost:8080

**Note:** You may need to update the dashboard to work with MOEX data (currently set for NASDAQ).

---

## 📈 Quick Commands Reference

### **Refresh MOEX Data**
```bash
cd data
python get_daily_price_moex.py  # Fetch latest (takes ~2 min)
python merge_jsonl.py            # Merge into one file
cd ..
```

### **Run a Quick Test**
```bash
# Test just one day with one model
python main.py configs/default_config.json
```

### **Stop Everything**
```bash
# In the MCP services terminal:
Ctrl+C

# In the trading terminal:
Ctrl+C
```

### **Clean Up Old Results**
```bash
# Remove old trading logs (be careful!)
rm -rf data/agent_data/*/log/*
rm -rf data/agent_data/*/position/position.jsonl
```

---

## 🐛 Troubleshooting

### **Error: "Module not found"**
```bash
pip install -r requirements.txt
```

### **Error: "No OPENAI_API_KEY"**
- Check your `.env` file exists
- Check the API key is correct
- Make sure `.env` is in the project root

### **Error: "No data found for date"**
- Check `data/merged.jsonl` exists
- Verify date range in config matches available data (2025-07-23 to 2025-10-30)
- Re-run merge script: `cd data && python merge_jsonl.py`

### **Error: "Connection refused" on port 8003**
- Make sure MCP services are running (Step 6)
- Check no other programs are using ports 8000-8003
- Try different ports in `.env`

### **AI Agent Makes No Trades**
- Check `AGENT_MAX_STEP` is sufficient (30 is good)
- Review logs in `data/agent_data/{model}/log/`
- Verify the model has access to API
- Check if the AI's reasoning makes sense

### **"Too Many API Requests"**
- Reduce number of models in config (test with 1 model first)
- Increase `base_delay` in config
- Check your API rate limits

---

## 📚 Additional Resources

- **MOEX_INTEGRATION_SUMMARY.md** - Overview of what changed
- **MOEX_MIGRATION_GUIDE.md** - Detailed technical guide
- **MOEX_QUICK_START.md** - Quick reference
- **test_moex_integration.py** - Run to verify setup

---

## 🎯 Typical First Run

Here's what a typical first run looks like:

```bash
# Terminal 1: Start services
cd agent_tools
python start_mcp_services.py
# Leave running

# Terminal 2: Run trading
cd /path/to/AI-Trader/Ps3kL
python main.py configs/default_config.json

# Wait for it to complete (can take 10-30 min depending on date range)

# Check results
cat data/agent_data/gpt-5/position/position.jsonl

# View final portfolio
tail -1 data/agent_data/gpt-5/position/position.jsonl | python -m json.tool
```

---

## 💡 Pro Tips

1. **Start Small:** Test with 1 model and 3-5 days first
2. **Watch Logs:** Monitor the log output to see AI reasoning
3. **Check Costs:** Each day uses several API calls (can add up!)
4. **Save Results:** Copy `agent_data/` to backup successful runs
5. **Iterate:** Adjust prompts in `prompts/agent_prompt.py` for better results

---

## 🎉 Success Criteria

You'll know it's working when you see:

✅ MCP services all running (4 services on ports 8000-8003)
✅ AI agent starts reasoning about market conditions
✅ Trades are executed (buy/sell decisions)
✅ Position files are created in `data/agent_data/`
✅ Daily logs show AI's thought process
✅ Final portfolio shows profit/loss

---

## 🆘 Need Help?

1. **Run test:** `python test_moex_integration.py`
2. **Check docs:** Read `MOEX_MIGRATION_GUIDE.md`
3. **Review logs:** Look at `data/agent_data/{model}/log/`
4. **API issues:** Verify `.env` file is correct
5. **Data issues:** Re-run `python data/get_daily_price_moex.py`

---

## 🎊 Ready to Go!

You're now ready to run AI-powered trading on Russian stocks!

**Minimal quick start:**
```bash
# Terminal 1
cd agent_tools && python start_mcp_services.py

# Terminal 2 (new window)
python main.py configs/default_config.json
```

**Good luck with your trading! 🚀**

---

*Last updated: After successful MOEX integration*
*Data available: 2025-07-23 to 2025-10-30 (72 days)*
*Stocks available: 40 Russian equities from IMOEX index*

