from typing import List
from pathlib import Path

import numpy as np
import pickle
import re

from src.config.settings import PATHS, RAG_CONFIG


class Retriever:
    def __init__(self) -> None:
        self.bm25 = None
        self.tokenized = None
        self.chunks = None
        self.meta = None
        self._load()

    def _load(self) -> None:
        chunks_path = PATHS["retrieval_index"] / "chunks.npy"
        meta_path = PATHS["retrieval_index"] / "meta.npy"
        bm25_path = PATHS["retrieval_index"] / "bm25.pkl"
        if bm25_path.exists() and chunks_path.exists() and meta_path.exists():
            with open(bm25_path, "rb") as f:
                data = pickle.load(f)
                self.bm25 = data.get("bm25")
                self.tokenized = data.get("tokenized")
            self.chunks = np.load(chunks_path, allow_pickle=True)
            self.meta = np.load(meta_path, allow_pickle=True)

    def is_ready(self) -> bool:
        return self.bm25 is not None and self.chunks is not None

    def query(self, question: str, top_k: int | None = None) -> List[str]:
        if not self.is_ready():
            return []
        k = top_k or RAG_CONFIG["top_k"]
        tokens = re.findall(r"[A-Za-z0-9]+", question.lower())
        scores = self.bm25.get_scores(tokens)
        # get top k indices
        top_idx = np.argsort(scores)[::-1][:k]
        contexts: List[str] = []
        for i in top_idx:
            if i >= 0 and i < len(self.chunks):
                contexts.append(str(self.chunks[i]))
        return contexts
