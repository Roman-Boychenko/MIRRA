# ==================== core/risk_gate.py ====================
class RiskGate:
    def __init__(self, config, portfolio):
        cfg = config['risk']
        self.max_daily_loss = cfg['max_daily_loss_pct']
        self.max_pos = cfg['max_position_pct']
        self.sl_mult = cfg['stop_loss_atr_multiplier']
        self.tp_mult = cfg['take_profit_atr_multiplier']
        self.max_consecutive = cfg['max_consecutive_losses']
        self.portfolio = portfolio

    def validate(self, signal, atr):
        # signal: dict с action, quantity, stop_loss, take_profit
        if self.portfolio.consecutive_losses >= self.max_consecutive:
            signal['quantity'] = max(1, signal.get('quantity', 1) // 2)  # уменьшаем объём
        # проверка дневного убытка
        if self.portfolio.daily_loss_pct() >= self.max_daily_loss:
            return None  # блокируем
        # проверка размера позиции
        max_qty = int(self.portfolio.equity * self.max_pos / 100)
        signal['quantity'] = min(signal.get('quantity', 1), max_qty)
        # стоп/тейк по ATR
        signal['stop_loss'] = signal.get('stop_loss', atr * self.sl_mult)
        signal['take_profit'] = signal.get('take_profit', atr * self.tp_mult)
        return signal