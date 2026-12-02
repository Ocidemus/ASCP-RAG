"""
ASCP-RAG Final — Embedding Model
==================================
Wraps sentence-transformers all-MiniLM-L6-v2.

Improvements over original:
  • Batch encoding with configurable batch size (no OOM on large KB).
  • L2-normalisation applied once here so downstream FAISS uses inner-product
    directly as cosine similarity.
  • MD5-based disk cache so re-runs skip heavy encoding.
"""

import hashlib
import os
import pickle
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingModel:
    """
    Encode text to L2-normalised 384-dim dense vectors.

    Parameters
    ----------
    model_name  : HuggingFace model identifier.
    batch_size  : Sentences per forward pass.
    cache_dir   : Directory for on-disk cache files.
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        batch_size: int = 64,
        cache_dir: str = None,
    ):
        self.model_name = model_name
        self.batch_size = batch_size
        self.cache_dir  = cache_dir
        if cache_dir:
            os.makedirs(cache_dir, exist_ok=True)

        print(f"  Loading embedding model: {model_name}")
        self._model = SentenceTransformer(model_name)
        self._dim   = self._model.get_sentence_embedding_dimension()
        print(f"  Embedding dim: {self._dim}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def dim(self) -> int:
        return self._dim

    def encode(self, texts: List[str], show_progress: bool = False) -> np.ndarray:
        """
        Encode a list of texts -> L2-normalised float32 matrix (N x dim).
        Uses disk cache when cache_dir is set.
        """
        if not texts:
            return np.zeros((0, self._dim), dtype=np.float32)

        cache_path = self._cache_path(texts) if self.cache_dir else None
        if cache_path and os.path.exists(cache_path):
            with open(cache_path, "rb") as fh:
                return pickle.load(fh)

        embs = self._model.encode(
            texts,
            batch_size=self.batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True,
            normalize_embeddings=True,
        ).astype(np.float32)

        if cache_path:
            with open(cache_path, "wb") as fh:
                pickle.dump(embs, fh)

        return embs

    def encode_single(self, text: str) -> np.ndarray:
        """Encode one string -> 1-D float32 array."""
        return self.encode([text])[0]

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def _cache_path(self, texts: List[str]) -> str:
        key = hashlib.md5(("".join(texts) + self.model_name).encode()).hexdigest()
        return os.path.join(self.cache_dir, f"emb_{key}.pkl")
