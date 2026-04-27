# ==================== core/context_builder.py ====================
import pandas as pd, numpy as np
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange

class ContextBuilder:
    @staticmethod
    def compute_indicators(df):
        df = df.copy()
        typical = (df['high'] + df['low'] + df['close']) / 3
        df['VWAP'] = (df['volume'] * typical).cumsum() / df['volume'].cumsum()
        df['RSI'] = RSIIndicator(close=df['close'], window=14).rsi()
        df['ATR'] = AverageTrueRange(high=df['high'], low=df['low'], close=df['close'], window=14).average_true_range()
        df['avg_vol20'] = df['volume'].rolling(20).mean()
        return df.iloc[-1]

    @staticmethod
    def parse_orderbook(book):
        if not book:
            return "нет данных стакана"
        bids = book.get('bids', [])
        asks = book.get('asks', [])
        bid_vol = sum(b['quantity'] for b in bids[:5]) if bids else 0
        ask_vol = sum(a['quantity'] for a in asks[:5]) if asks else 0
        if ask_vol > bid_vol * 1.5:
            return "преобладают продавцы"
        elif bid_vol > ask_vol * 1.5:
            return "преобладают покупатели"
        return "баланс"

    def build_text_context(self, sec, data):
        candles = data.get('candles')
        if candles is None or candles.empty:
            return "Нет данных"
        last = self.compute_indicators(candles)
        price = last['close']
        vwap = last['VWAP']
        dev = (price / vwap - 1) * 100 if vwap else 0
        rsi = last['RSI']
        atr = last['ATR']
        vol_ratio = last['volume'] / last['avg_vol20'] if last['avg_vol20'] else 1
        ob_text = self.parse_orderbook(data.get('orderbook', {}))
        rates = data.get('rates', {})
        yf = data.get('yf', {})
        brent = yf.get('BZ=F', '—')
        usd = rates.get('USD', '—')

        ctx = (
            f"Инструмент: {sec}\n"
            f"Последняя цена: {price:.2f}\n"
            f"VWAP: {vwap:.2f} (отклонение {dev:+.2f}%)\n"
            f"RSI(14): {rsi:.1f}\n"
            f"ATR(14): {atr:.2f}\n"
            f"Объём в {vol_ratio:.1f} раз выше среднего\n"
            f"Стакан: {ob_text}\n"
            f"Внешний фон: USD/RUB {usd}, Brent {brent}"
        )
        return ctx