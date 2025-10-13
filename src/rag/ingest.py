import os
from pathlib import Path
from typing import List, Tuple

import numpy as np
import pandas as pd
import re
import pickle

from src.config.settings import PATHS, RAG_CONFIG


def _read_text_like(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _read_csv(path: Path) -> str:
    try:
        df = pd.read_csv(path)
        return df.to_csv(index=False)
    except Exception:
        return path.read_text(encoding="utf-8", errors="ignore")


def _read_excel(path: Path) -> str:
    try:
        df = pd.read_excel(path)
        return df.to_csv(index=False)
    except Exception:
        return ""


def read_text_files(root: Path) -> List[Tuple[str, str]]:
    """Read .txt/.md/.csv/.json and Excel (.xlsx/.xls) as text payloads.
    Returns list of (doc_id, text).
    """
    texts: List[Tuple[str, str]] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        try:
            content = ""
            lower = p.suffix.lower()
            if lower in {".txt", ".md", ".json"}:
                content = _read_text_like(p)
            elif lower in {".csv"}:
                content = _read_csv(p)
            elif lower in {".xlsx", ".xls"}:
                content = _read_excel(p)
            else:
                continue
            if content:
                texts.append((str(p.relative_to(root)), content))
        except Exception:
            continue
    return texts


def chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    if len(text) <= chunk_size:
        return [text]
    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - chunk_overlap
        if start < 0:
            start = 0
    return chunks


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9]+", text.lower())


def build_bm25_index(docs: List[Tuple[str, str]]) -> None:
    from rank_bm25 import BM25Okapi

    chunk_size = RAG_CONFIG["chunk_size"]
    chunk_overlap = RAG_CONFIG["chunk_overlap"]

    all_chunks: List[str] = []
    chunk_meta: List[Tuple[str, int]] = []  # (doc_id, chunk_idx)

    for doc_id, text in docs:
        for idx, ch in enumerate(chunk_text(text, chunk_size, chunk_overlap)):
            all_chunks.append(ch)
            chunk_meta.append((doc_id, idx))

    tokenized_corpus = [_tokenize(c) for c in all_chunks]
    bm25 = BM25Okapi(tokenized_corpus)

    # Save artifacts
    PATHS["retrieval_index"].mkdir(parents=True, exist_ok=True)
    np.save(PATHS["retrieval_index"] / "chunks.npy", np.array(all_chunks, dtype=object))
    np.save(PATHS["retrieval_index"] / "meta.npy", np.array(chunk_meta, dtype=object))
    with open(PATHS["retrieval_index"] / "bm25.pkl", "wb") as f:
        pickle.dump({"bm25": bm25, "tokenized": tokenized_corpus}, f)


def ingest_corpus() -> int:
    """Ingests files from PATHS['knowledge'] and builds BM25 index.
    Returns number of chunks indexed.
    """
    docs = read_text_files(PATHS["knowledge"]) 
    if not docs:
        return 0
    build_bm25_index(docs)
    chunks = np.load(PATHS["retrieval_index"] / "chunks.npy", allow_pickle=True)
    return len(chunks)
