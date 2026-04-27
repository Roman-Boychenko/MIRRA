# ==================== portfolio.py ====================
class Portfolio:
    def __init__(self, initial_capital=100000):
        self.capital = initial_capital
        self.equity = initial_capital
        self.position = None  # {'type': 'long'/'short', 'entry', 'qty', 'sl', 'tp'}
        self.trades = []
        self.consecutive_losses = 0

    def daily_loss_pct(self):
        return max(0, (self.capital - self.equity) / self.capital * 100)

    def open_long(self, price, qty, sl, tp):
        if self.position:
            self.close_position(price)
        self.position = {'type': 'long', 'entry': price, 'qty': qty, 'sl': sl, 'tp': tp}

    def open_short(self, price, qty, sl, tp):
        if self.position:
            self.close_position(price)
        self.position = {'type': 'short', 'entry': price, 'qty': qty, 'sl': sl, 'tp': tp}

    def close_position(self, price):
        if not self.position:
            return
        entry = self.position['entry']
        qty = self.position['qty']
        pnl = (price - entry) * qty if self.position['type'] == 'long' else (entry - price) * qty
        self.equity += pnl
        self.trades.append({
            'type': self.position['type'],
            'entry': entry,
            'exit': price,
            'qty': qty,
            'pnl': pnl
        })
        if pnl < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0
        self.position = None

    def check_stop_take(self, high, low):
        if not self.position:
            return
        sl = self.position['sl']
        tp = self.position['tp']
        if self.position['type'] == 'long':
            if low <= sl:
                self.close_position(sl)
            elif high >= tp:
                self.close_position(tp)
        else:
            if high >= sl:
                self.close_position(sl)
            elif low <= tp:
                self.close_position(tp)