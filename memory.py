# ==================== core/memory.py ====================
import json, os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SimpleMemory:
    def __init__(self, index_path):
        self.index_path = index_path
        self.records = []
        self.vec = TfidfVectorizer()
        self.embeddings = None
        self._load()

    def _load(self):
        if os.path.exists(self.index_path):
            with open(self.index_path, 'r') as f:
                self.records = json.load(f)

    def save(self):
        with open(self.index_path, 'w') as f:
            json.dump(self.records, f, ensure_ascii=False, indent=2)

    def add(self, regime, text, lesson):
        self.records.append({'regime': regime, 'text': text, 'lesson': lesson})
        self.save()

    def search(self, query, top_k=3):
        if not self.records:
            return []
        texts = [r['text'] for r in self.records]
        try:
            tfidf = self.vec.fit_transform([query] + texts)
            sim = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()
            idx = sim.argsort()[-top_k:][::-1]
            return [self.records[i] for i in idx if sim[i] > 0.1]
        except:
            return []