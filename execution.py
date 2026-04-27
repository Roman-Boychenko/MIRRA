# ==================== core/execution.py ====================
class ExecutionEmulator:
    """Эмулятор тестового контура — просто заносит сделки в портфель"""
    def __init__(self, portfolio):
        self.portfolio = portfolio

    def execute(self, signal, price):
        if signal is None:
            return
        action = signal['action']
        qty = signal['quantity']
        sl = signal['stop_loss']
        tp = signal['take_profit']
        if action == 'buy':
            self.portfolio.open_long(price, qty, sl, tp)
        elif action == 'sell':
            self.portfolio.open_short(price, qty, sl, tp)
        elif action == 'close':
            self.portfolio.close_position(price)
        elif action == 'hold':
            pass