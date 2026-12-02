"""
ASCP-RAG Final -- Answer Generator
====================================
Supports Ollama (local, primary) -> Gemini (cloud fallback) -> Extractive (last resort).

Key improvements:
  - Robust retry / timeout handling for Ollama.
  - Prompt template forces shortest extractive span.
  - Hallucination detection uses NLTK-tokenised overlap.
  - Full stats tracking (calls, latency, mode breakdown).
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Dict, List

from nltk.corpus import stopwords as nltk_stopwords
from nltk.tokenize import word_tokenize

try:
    _SW = set(nltk_stopwords.words("english"))
except LookupError:
    import nltk
    nltk.download("stopwords", quiet=True)
    nltk.download("punkt",     quiet=True)
    nltk.download("punkt_tab", quiet=True)
    _SW = set(nltk_stopwords.words("english"))


# ---------------------------------------------------------------------------
# Prompt template
# ---------------------------------------------------------------------------
_QA_PROMPT = (
    "Extract the shortest possible answer from the context.\n"
    "Rules:\n"
    "- Give ONLY the answer span (1–6 words maximum).\n"
    "- Copy EXACT words from the context. Do NOT rephrase.\n"
    "- If the answer is a name, date, number, or place — give ONLY that.\n"
    "- Do NOT write full sentences. Do NOT explain.\n"
    "- If the context does not contain the answer, reply: INSUFFICIENT_CONTEXT\n\n"
    "Context:\n{context}\n\n"
    "Question: {question}\n\n"
    "Answer:"
)

_INSUFFICIENT_PHRASES = frozenset([
    "INSUFFICIENT_CONTEXT", "INSUFFICIENT CONTEXT",
    "NOT ENOUGH INFORMATION", "CANNOT ANSWER",
    "DOES NOT CONTAIN", "NOT MENTIONED", "CANNOT BE DETERMINED",
])


# ---------------------------------------------------------------------------
# Data containers
# ---------------------------------------------------------------------------

@dataclass
class GenerationResult:
    answer:          str
    is_hallucination: bool
    confidence:      float
    mode:            str            # 'ollama' | 'gemini' | 'extractive'


@dataclass
class GeneratorStats:
    total_calls:   int = 0
    total_latency: float = 0.0
    errors:        int = 0
    mode_counts:   Dict[str, int] = field(default_factory=dict)

    def record(self, mode: str, latency: float, error: bool = False) -> None:
        self.total_calls += 1
        self.total_latency += latency
        if error:
            self.errors += 1
        self.mode_counts[mode] = self.mode_counts.get(mode, 0) + 1

    def to_dict(self) -> Dict:
        return {
            "total_calls":   self.total_calls,
            "total_latency": round(self.total_latency, 3),
            "avg_latency":   round(self.total_latency / max(self.total_calls, 1), 3),
            "errors":        self.errors,
            "mode_counts":   self.mode_counts,
        }


# ---------------------------------------------------------------------------
# Generator
# ---------------------------------------------------------------------------

class AnswerGenerator:
    """
    Generate extractive answers using a local Ollama model.

    Falls back to Gemini API, then to a simple extractive heuristic.
    """

    def __init__(
        self,
        ollama_url:   str   = "http://localhost:11434",
        ollama_model: str   = "qwen2.5:3b",
        gemini_key:   str   = "",
        gemini_model: str   = "gemini-2.0-flash-lite",
        timeout:      int   = 60,
        max_tokens:   int   = 150,
        temperature:  float = 0.1,
    ):
        self.ollama_url   = ollama_url
        self.ollama_model = ollama_model
        self.gemini_key   = gemini_key
        self.gemini_model = gemini_model
        self.timeout      = timeout
        self.max_tokens   = max_tokens
        self.temperature  = temperature
        self.stats        = GeneratorStats()
        self.cache_dir    = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data_cache")
        self.cache_file   = os.path.join(self.cache_dir, "llm_cache.pkl")
        self._cache: Dict[str, GenerationResult] = {}
        if os.path.exists(self.cache_file):
            try:
                import pickle
                with open(self.cache_file, "rb") as fh:
                    self._cache = pickle.load(fh)
                print(f"  [Generator] Loaded {len(self._cache):,} cached LLM responses from disk")
            except Exception:
                pass

        # Determine active backend
        if self._probe_ollama():
            self.mode = "ollama"
            print(f"  [Generator] Ollama online -> model={ollama_model}")
        elif gemini_key and self._probe_gemini():
            self.mode = "gemini"
            print(f"  [Generator] Gemini fallback -> model={gemini_model}")
        else:
            self.mode = "extractive"
            print("  [Generator] Extractive mode (no LLM).")

    def save_cache(self) -> None:
        """Persist in-memory cache to disk."""
        try:
            import pickle
            os.makedirs(self.cache_dir, exist_ok=True)
            with open(self.cache_file, "wb") as fh:
                pickle.dump(self._cache, fh)
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def generate(
        self,
        query:   str,
        context: List[str],
        scores:  List[float] = None,
    ) -> GenerationResult:
        if not context:
            return GenerationResult("", False, 0.0, self.mode)

        import hashlib
        cache_key = hashlib.md5((query + "||" + " ".join(context)).encode("utf-8")).hexdigest()
        if cache_key in self._cache:
            return self._cache[cache_key]

        ctx_str = "\n\n".join(
            f"[P{i+1}]: {c}" for i, c in enumerate(context)
        )
        prompt = _QA_PROMPT.format(context=ctx_str, question=query)

        raw = ""
        if self.mode == "ollama":
            raw = self._call_ollama(prompt)
        elif self.mode == "gemini":
            raw = self._call_gemini(prompt)

        if not raw:
            res = self._extractive(query, context)
            self._cache[cache_key] = res
            return res

        raw = raw.strip()
        if any(p in raw.upper() for p in _INSUFFICIENT_PHRASES):
            res = GenerationResult("", False, 0.0, self.mode)
            self._cache[cache_key] = res
            return res

        answer = self._clean(raw)
        halluc = self._is_hallucination(answer, context)
        conf   = 0.5 if halluc else 1.0
        res = GenerationResult(answer, halluc, conf, self.mode)
        self._cache[cache_key] = res
        return res

    def get_stats(self) -> Dict:
        return self.stats.to_dict()

    # ------------------------------------------------------------------
    # Backend callers
    # ------------------------------------------------------------------

    def _probe_ollama(self) -> bool:
        try:
            url  = f"{self.ollama_url}/api/generate"
            body = json.dumps({
                "model": self.ollama_model, "prompt": "Say: OK",
                "stream": False, "options": {"num_predict": 5},
            }).encode()
            req = urllib.request.Request(url, data=body, method="POST")
            req.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
                return bool(resp.get("response", "").strip())
        except Exception:
            return False

    def _probe_gemini(self) -> bool:
        try:
            return bool(self._call_gemini("Say: OK"))
        except Exception:
            return False

    def _call_ollama(self, prompt: str) -> str:
        url  = f"{self.ollama_url}/api/generate"
        body = json.dumps({
            "model":  self.ollama_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": self.max_tokens,
                "temperature": self.temperature,
                "top_p": 0.9,
            },
        }).encode()
        req = urllib.request.Request(url, data=body, method="POST")
        req.add_header("Content-Type", "application/json")

        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                lat = time.time() - t0
                self.stats.record("ollama", lat)
                return json.loads(r.read()).get("response", "")
        except Exception as e:
            self.stats.record("ollama", time.time() - t0, error=True)
            return ""

    def _call_gemini(self, prompt: str) -> str:
        url  = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.gemini_model}:generateContent?key={self.gemini_key}"
        )
        body = json.dumps({
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "maxOutputTokens": self.max_tokens,
                "temperature":     self.temperature,
            },
        }).encode()

        for attempt in range(3):
            t0  = time.time()
            req = urllib.request.Request(url, data=body, method="POST")
            req.add_header("Content-Type", "application/json")
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    lat  = time.time() - t0
                    data = json.loads(r.read())
                    self.stats.record("gemini", lat)
                    parts = (
                        data.get("candidates", [{}])[0]
                            .get("content", {})
                            .get("parts", [])
                    )
                    for p in parts:
                        if "text" in p:
                            return p["text"]
                    return ""
            except urllib.error.HTTPError as e:
                if e.code in (429, 503) and attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                self.stats.record("gemini", time.time() - t0, error=True)
                return ""
            except Exception:
                self.stats.record("gemini", time.time() - t0, error=True)
                return ""
        return ""

    # ------------------------------------------------------------------
    # Extractive fallback
    # ------------------------------------------------------------------

    def _extractive(self, query: str, context: List[str]) -> GenerationResult:
        """Best-matching sentence by Jaccard similarity."""
        q_tokens = self._tok(query)
        best_score, best_sent = -1.0, ""
        for passage in context:
            for sent in re.split(r"(?<=[.!?])\s+", passage):
                sent = sent.strip()
                if len(sent) < 15:
                    continue
                sc = self._jaccard(q_tokens, self._tok(sent))
                if sc > best_score:
                    best_score, best_sent = sc, sent
        self.stats.record("extractive", 0.0)
        return GenerationResult(
            best_sent, best_score < 0.05, best_score, "extractive"
        )

    # ------------------------------------------------------------------
    # Text utilities (NLTK-based)
    # ------------------------------------------------------------------

    def _tok(self, text: str) -> set:
        """NLTK word tokens minus stop-words."""
        try:
            tokens = word_tokenize(text.lower())
        except Exception:
            tokens = re.findall(r"\b\w+\b", text.lower())
        return {t for t in tokens if t.isalpha() and t not in _SW}

    @staticmethod
    def _jaccard(s1: set, s2: set) -> float:
        if not s1 or not s2:
            return 0.0
        return len(s1 & s2) / len(s1 | s2)

    def _is_hallucination(self, answer: str, context: List[str]) -> bool:
        """True if < 30% of answer tokens appear in combined context."""
        ans_tok = self._tok(answer)
        if not ans_tok:
            return False
        ctx_tok = self._tok(" ".join(context))
        overlap = len(ans_tok & ctx_tok) / len(ans_tok)
        return overlap < 0.30

    # ------------------------------------------------------------------
    # Answer cleaning
    # ------------------------------------------------------------------

    @staticmethod
    def _clean(text: str) -> str:
        text = text.split("\n")[0].strip()
        prefixes = [
            "answer:", "a:", "the answer is", "the answer is:",
            "based on the context,", "according to the passage,",
            "from the context,", "it is", "it was",
        ]
        lo = text.lower()
        for p in prefixes:
            if lo.startswith(p):
                text = text[len(p):].lstrip(".:, ")
                lo   = text.lower()
        if len(text) > 2 and text[0] in '"\'' and text[-1] in '"\'':
            text = text[1:-1]
        if text.endswith(".") and len(text.split()) <= 10:
            text = text[:-1]
        return text.strip()
