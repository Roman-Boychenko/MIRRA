# ==================== main.py ====================
import asyncio, yaml, json, datetime
from core.data_fetcher import DataFetcher
from core.context_builder import ContextBuilder
from core.risk_gate import RiskGate
from core.execution import ExecutionEmulator
from core.memory import SimpleMemory
from brain.llm_service import LLMService
from brain.pipelines import DecisionPipeline
from portfolio import Portfolio

async def main():
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    portfolio = Portfolio()
    fetcher = DataFetcher(config)
    builder = ContextBuilder()
    memory = SimpleMemory(config['memory']['index_path'])
    llm = LLMService(config)
    pipeline = DecisionPipeline(llm, memory)
    risk_gate = RiskGate(config, portfolio)
    executor = ExecutionEmulator(portfolio)

    while True:
        # 1. данные
        data_all = await fetcher.gather_all()
        for sec, data in data_all.items():
            # добавляем стакан в data
            async with aiohttp.ClientSession() as sess:
                ob = await fetcher.fetch_moex_orderbook(sess, sec)
            data['orderbook'] = ob

            ctx = builder.build_text_context(sec, data)
            if ctx == "Нет данных":
                continue

            # 2. проверка стопов / тейков по последним ценам
            last_candle = data['candles'].iloc[-1]
            portfolio.check_stop_take(last_candle['high'], last_candle['low'])

            # 3. классификация режима и решение
            regime = pipeline.classify_regime(ctx)
            signal = pipeline.decide(ctx, regime)

            # 4. риск-гейт
            atr = builder.compute_indicators(data['candles'])['ATR']
            final_signal = risk_gate.validate(signal, atr)

            # 5. исполнение
            price = last_candle['close']
            executor.execute(final_signal, price)

            # 6. логирование
            log_entry = {
                'time': datetime.datetime.now().isoformat(),
                'sec': sec,
                'context': ctx,
                'regime': regime,
                'signal': signal,
                'final_signal': final_signal,
                'equity': portfolio.equity
            }
            with open('trading_log.json', 'a') as log:
                log.write(json.dumps(log_entry, ensure_ascii=False) + '\n')

            # 7. если сделка закрыта — рефлексия
            if final_signal and final_signal['action'] == 'close' and portfolio.trades:
                last_trade = portfolio.trades[-1]
                trade_info = {
                    'context': ctx,
                    'action': last_trade['type'],
                    'pnl': last_trade['pnl']
                }
                asyncio.create_task(reflect(pipeline, trade_info))

        await asyncio.sleep(config['general']['trading_interval_sec'])

async def reflect(pipeline, trade_info):
    await asyncio.sleep(0)  # не блокируем цикл
    pipeline.reflect(trade_info)

if __name__ == '__main__':
    asyncio.run(main())