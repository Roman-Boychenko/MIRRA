# ==================== core/data_fetcher.py ====================
import asyncio, aiohttp, pandas as pd, xml.etree.ElementTree as ET
from yfinance import Ticker

class DataFetcher:
    def __init__(self, config):
        self.moex_url = config['data_sources']['moex_iss']['base_url']
        self.securities = config['data_sources']['moex_iss']['securities']
        self.interval = config['data_sources']['moex_iss']['interval']
        self.cbr_url = config['data_sources']['cbr']['url']
        self.yf_tickers = config['data_sources']['yfinance']['tickers']

    async def fetch_moex_candles(self, session, sec, start=0, limit=10):
        url = f"{self.moex_url}engines/stock/markets/shares/boards/TQBR/securities/{sec}/candles.json"
        params = {'interval': self.interval, 'start': start, 'limit': limit}
        try:
            async with session.get(url, params=params, timeout=2) as r:
                data = await r.json()
                candles = data['candles']['data']
                cols = data['candles']['columns']
                df = pd.DataFrame(candles, columns=cols)
                df['time'] = pd.to_datetime(df['begin'])
                df = df[['time', 'open', 'close', 'high', 'low', 'volume']]
                return df
        except Exception as e:
            print(f"MOEX {sec}: {e}")
            return pd.DataFrame()

    async def fetch_moex_orderbook(self, session, sec):
        url = f"{self.moex_url}engines/stock/markets/shares/boards/TQBR/securities/{sec}/orderbook.json"
        try:
            async with session.get(url, timeout=2) as r:
                return await r.json()
        except:
            return {}

    async def fetch_cbr_rates(self, session):
        try:
            async with session.get(self.cbr_url, timeout=2) as r:
                xml_text = await r.text()
                root = ET.fromstring(xml_text)
                rates = {}
                for v in root.findall('Valute'):
                    code = v.find('CharCode').text
                    if code in ('USD', 'EUR', 'CNY'):
                        rates[code] = float(v.find('Value').text.replace(',', '.'))
                return rates
        except:
            return {}

    def fetch_yfinance(self):
        res = {}
        for t in self.yf_tickers:
            try:
                tk = Ticker(t)
                hist = tk.history(period='1d', interval='5m')
                if not hist.empty:
                    res[t] = hist['Close'].iloc[-1]
            except:
                pass
        return res

    async def gather_all(self):
        async with aiohttp.ClientSession() as session:
            tasks = [self.fetch_moex_candles(session, s) for s in self.securities]
            cbr_task = asyncio.create_task(self.fetch_cbr_rates(session))
            candles = await asyncio.gather(*tasks, return_exceptions=True)
            rates = await cbr_task
            loop = asyncio.get_running_loop()
            yf = await loop.run_in_executor(None, self.fetch_yfinance)

        result = {}
        for sec, df in zip(self.securities, candles):
            if isinstance(df, pd.DataFrame) and not df.empty:
                result[sec] = {'candles': df, 'rates': rates, 'yf': yf}
        return result