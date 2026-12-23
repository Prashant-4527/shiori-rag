"""Turn text into vectors with a sentence-transformers model, and cache them on disk."""

import hashlib
from collections.abc import Callable
from pathlib import Path

import numpy as np

from shiori_rag.config import PROCESSED_DIR

MODEL_NAME = "BAAI/bge-m3"
CACHE_DIR = PROCESSED_DIR / "embeddings"

Encode = Callable[[list[str]], np.ndarray]


class Encoder:
    """Wraps a sentence-transformers model. Every vector has length 1 (normalized)."""

    def __init__(self, name: str = MODEL_NAME, batch_size: int = 16, max_length: int = 512):
        from sentence_transformers import SentenceTransformer

        self.name, self.batch_size = name, batch_size
        self.model = SentenceTransformer(name)
        self.model.max_seq_length = max_length

    def __call__(self, texts: list[str]) -> np.ndarray:
        vectors = self.model.encode(
            texts,
            batch_size=self.batch_size,
            normalize_embeddings=True,
            show_progress_bar=len(texts) > 50,
        )
        return np.ascontiguousarray(vectors, dtype="float32")


def cache_path(model_name: str, texts: list[str], cache_dir: Path = CACHE_DIR) -> Path:
    """File name that changes whenever the model or any text changes."""
    digest = hashlib.sha256(model_name.encode())
    for text in texts:
        digest.update(b"\x00" + text.encode("utf-8"))
    return cache_dir / f"{digest.hexdigest()[:16]}.npy"


def embed_corpus(
    encode: Encode, model_name: str, texts: list[str], cache_dir: Path = CACHE_DIR
) -> np.ndarray:
    """Embed all texts once. A second call with the same model and texts loads from disk."""
    path = cache_path(model_name, texts, cache_dir)
    if path.exists():
        return np.load(path)
    vectors = encode(texts)
    cache_dir.mkdir(parents=True, exist_ok=True)
    np.save(path, vectors)
    return vectors