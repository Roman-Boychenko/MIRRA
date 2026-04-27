# ==================== brain/pipelines.py ====================
import json

class DecisionPipeline:
    def __init__(self, llm, memory):
        self.llm = llm
        self.memory = memory

    def _call_llm(self, prompt):
        raw = self.llm.generate(prompt)
        # вытаскиваем JSON из ответа
        try:
            start = raw.index('{')
            end = raw.rindex('}') + 1
            return json.loads(raw[start:end])
        except:
            return {"action": "hold", "reasoning": "ошибка парсинга"}

    def classify_regime(self, context):
        prompt = (f"Определи рыночный режим в одном-двух словах (тренд/боковик/шок/вечерний распил):\n{context}\nРежим:")
        return self.llm.generate(prompt).strip().lower()

    def decide(self, context, regime):
        # ищем похожие уроки
        lessons = self.memory.search(context)
        memory_text = ""
        for l in lessons:
            memory_text += f"Похожая ситуация ({l['regime']}): {l['lesson']}\n"

        prompt = (
            "Ты — автономный трейдер. Действуй строго по правилам:\n"
            "- Всегда ставь стоп-лосс и тейк-профит.\n"
            "- Не входи при резких движениях без отката.\n"
            "- После трёх убытков сокращай объём.\n\n"
            f"Текущий режим: {regime}\n"
            f"Извлечённый опыт:\n{memory_text}\n"
            f"Рынок:\n{context}\n\n"
            "Верни JSON: {\"action\": \"buy\"/\"sell\"/\"hold\"/\"close\", \"quantity\": число, "
            "\"stop_loss\": число, \"take_profit\": число, \"reasoning\": \"краткое обоснование\"}"
        )
        return self._call_llm(prompt)

    def reflect(self, trade):
        context = trade['context']
        pnl = trade['pnl']
        action = trade['action']
        prompt = (
            f"Проанализируй сделку:\n{context}\nДействие: {action}\nРезультат PnL: {pnl:.2f}\n"
            "Какой урок можно извлечь? Опиши кратко."
        )
        lesson = self.llm.generate(prompt).strip()
        regime = self.classify_regime(context)  # повторно определяем режим для записи
        self.memory.add(regime, context, lesson)
        return lesson