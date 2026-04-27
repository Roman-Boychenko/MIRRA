# ==================== brain/llm_service.py ====================
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

class LLMService:
    def __init__(self, config):
        self.primary = config['llm']['primary_model_name']
        self.fallback = config['llm']['fallback_model_name']
        self.temperature = config['llm']['temperature']
        self.max_tokens = config['llm']['max_tokens']
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model = None
        self.tokenizer = None
        self._load(self.primary)  # пробуем основную

    def _load(self, name):
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(name)
            self.model = AutoModelForCausalLM.from_pretrained(name).to(self.device)
        except Exception as e:
            print(f"Не удалось загрузить {name}: {e}")
            if name != self.fallback:
                print(f"Пробую fallback {self.fallback}")
                self._load(self.fallback)

    def generate(self, prompt):
        if self.model is None:
            return '{"action": "hold", "reasoning": "модель не загружена"}'
        inputs = self.tokenizer(prompt, return_tensors='pt').to(self.device)
        out = self.model.generate(**inputs, max_new_tokens=self.max_tokens, temperature=self.temperature)
        return self.tokenizer.decode(out[0], skip_special_tokens=True)