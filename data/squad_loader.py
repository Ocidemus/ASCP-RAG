"""
ASCP-RAG Final -- Data loader (SQuAD 2.0)
=========================================
Downloads and pre-processes the SQuAD 2.0 dev set.

Key improvements over the original:
  - Uses all available SQuAD dev examples (~11 k answerable + 5.9 k unanswerable)
    when config.USE_ALL_SQUAD is True -- no more artificial 200-sample limit.
  - Returns *all* unique Wikipedia context paragraphs in the knowledge base, not
    just the ones that appear in the sampled questions.
  - Attaches all gold answers (not just answers[0]) so multi-span EM/F1 can be
    computed correctly.
  - Reproducible shuffling via numpy rather than the stdlib random module.
"""

import json
import os
import urllib.request
from typing import Dict, List, Tuple

import numpy as np


class SQuADLoader:
    """Load SQuAD 2.0 dev set and build a knowledge base."""

    def __init__(self, data_cache: str, seed: int = 42):
        self.data_cache = data_cache
        self.rng = np.random.default_rng(seed)
        os.makedirs(data_cache, exist_ok=True)

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def load(
        self,
        url: str,
        filename: str,
        n_answerable: int = 0,
        n_unanswerable: int = 0,
        use_all: bool = True,
    ) -> Tuple[List[Dict], List[str]]:
        """
        Download (once) and parse the SQuAD 2.0 JSON file.

        Parameters
        ----------
        url            : Remote URL.
        filename       : Local cache filename.
        n_answerable   : Max answerable samples (0 = all). Ignored when *use_all*.
        n_unanswerable : Max unanswerable samples (0 = all). Ignored when *use_all*.
        use_all        : If True, use every available QA pair.

        Returns
        -------
        samples  : list of sample dicts.
        passages : list of unique passage strings (full knowledge base).
        """
        raw = self._load_json(url, filename)
        return self._parse(raw, n_answerable, n_unanswerable, use_all)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_json(self, url: str, filename: str) -> Dict:
        path = os.path.join(self.data_cache, filename)
        if not os.path.exists(path):
            print(f"  Downloading {filename} …")
            urllib.request.urlretrieve(url, path)
            print(f"  Saved -> {path}")
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)

    def _parse(
        self,
        raw: Dict,
        n_answerable: int,
        n_unanswerable: int,
        use_all: bool,
    ) -> Tuple[List[Dict], List[str]]:
        answerable: List[Dict] = []
        unanswerable: List[Dict] = []
        all_passages: List[str] = []          # preserves order; de-duped below
        seen_passages = set()

        for article in raw["data"]:
            title = article.get("title", "")
            for para in article["paragraphs"]:
                ctx = para["context"]
                # Collect every unique passage for the knowledge base
                if ctx not in seen_passages:
                    all_passages.append(ctx)
                    seen_passages.add(ctx)

                for qa in para["qas"]:
                    impossible = qa.get("is_impossible", False)
                    q_text = qa["question"]

                    # Collect all human-authored gold answers
                    gold_answers = [a["text"] for a in qa.get("answers", [])]
                    # For plausible answers in unanswerable questions
                    if impossible:
                        gold_answers = []

                    sample = {
                        "question":     q_text,
                        "ground_truth": gold_answers[0] if gold_answers else "",
                        "all_answers":  gold_answers,
                        "is_answerable": not impossible,
                        "domain":       title,
                        "context":      ctx,
                    }
                    if impossible:
                        unanswerable.append(sample)
                    else:
                        if gold_answers:          # skip QAs with no answers
                            answerable.append(sample)

        # Shuffle deterministically
        self.rng.shuffle(answerable)
        self.rng.shuffle(unanswerable)

        if not use_all:
            if n_answerable:
                answerable = answerable[:n_answerable]
            if n_unanswerable:
                unanswerable = unanswerable[:n_unanswerable]

        samples = answerable + unanswerable
        self.rng.shuffle(samples)

        print(
            f"  [Dataset] {len(answerable):,} answerable  +  "
            f"{len(unanswerable):,} unanswerable  =  {len(samples):,} total"
        )
        print(f"  [KB]      {len(all_passages):,} unique passages")

        return samples, all_passages

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------

    @staticmethod
    def get_labels(samples: List[Dict]) -> List[int]:
        """Binary labels: 1 = answerable, 0 = unanswerable."""
        return [1 if s["is_answerable"] else 0 for s in samples]
