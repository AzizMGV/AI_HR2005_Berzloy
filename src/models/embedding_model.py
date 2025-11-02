import re
from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer

from ..utils.config import CONFIG


class EmbeddingModel:
    def __init__(self, model_name: str = None, multilingual_name: str = None):
        # Базовая (англ) и мультиязычная (RU/…)
        cfg = CONFIG.get('model', {}) or {}
        self.model_name_base = model_name or cfg.get('embedding_model', 'all-MiniLM-L6-v2')
        self.model_name_multi = multilingual_name or cfg.get(
            'embedding_model_multilingual', 'paraphrase-multilingual-MiniLM-L12-v2'
        )
        self.batch_size = cfg.get('batch_size', 32)
        self.normalize = cfg.get('normalize_embeddings', True)
        # грузим обе — чтобы не дергать дисковую подсистему во время первого вызова encode
        self.model_base = SentenceTransformer(self.model_name_base)
        self.model_multi = SentenceTransformer(self.model_name_multi)
    
    def _need_multilingual(self, texts) -> bool:
        # простая эвристика: если есть кириллица — берем мультиязычную
        if isinstance(texts, str):
            texts = [texts]
        joined = " ".join([t for t in texts if isinstance(t, str)])
        return bool(re.search(r'[А-Яа-яЁё]', joined))
    
    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        if isinstance(texts, str):
            texts = [texts]
        
        model = self.model_multi if self._need_multilingual(texts) else self.model_base
        vecs = model.encode(
            texts,
            batch_size=self.batch_size,
            show_progress_bar=False,
            convert_to_numpy=True
        )
        if self.normalize:
            norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-12
            vecs = vecs / norms
        return vecs
    
    def similarity(self, text1: str, text2: str) -> float:
        embeddings = self.encode([text1, text2])
        similarity = self._cosine_similarity(embeddings[0], embeddings[1])
        
        return float(similarity)
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)

_embedding_model = None


def get_embedding_model() -> EmbeddingModel:
    global _embedding_model
    
    if _embedding_model is None:
        _embedding_model = EmbeddingModel()
    
    return _embedding_model
