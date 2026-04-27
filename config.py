# ==================== config.yaml ====================
general:
  trading_interval_sec: 30
  history_bars: 50

risk:
  max_daily_loss_pct: 5.0
  max_position_pct: 10.0
  stop_loss_atr_multiplier: 2.0
  take_profit_atr_multiplier: 4.0
  max_consecutive_losses: 3
  volatility_filter: true
  volatility_lookback: 5

llm:
  primary_model_name: "Qwen/Qwen2.5-7B-Instruct"
  fallback_model_name: "Qwen/Qwen2.5-1.5B-Instruct"
  use_vllm: false
  vllm_api_base: "http://localhost:8000/v1"
  temperature: 0.3
  max_tokens: 256

memory:
  type: "bm25"            # bm25 или faiss
  index_path: "./memory_index"
  embedder: "paraphrase-multilingual-MiniLM-L12-v2"

data_sources:
  moex_iss:
    base_url: "https://iss.moex.com/iss/"
    securities: ["SBER"]
    interval: 5
  cbr:
    url: "https://www.cbr.ru/scripts/XML_daily.asp"
  yfinance:
    tickers: ["BZ=F"]