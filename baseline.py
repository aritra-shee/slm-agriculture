#!/usr/bin/env python3
"""Dependency-free, deliberately simple baselines for Promact Agriculture SLM.

Input is JSONL. Parser rows use {"query": ..., "script": "native"|"roman", ...}.
QA rows use {"query": ..., "snippet": ...}. This is a non-model baseline,
not a substitute for the planned trained SLM or safety evaluation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

# Small transparent vocabularies; expand only from documented, licensed data.
CROPS: dict[str, tuple[str, ...]] = {
    "rice": ("rice", "paddy", "धान", "धान्य", "ડાંગર", "ભાત", "तांदूळ", "भात"),
    "wheat": ("wheat", "गेहूं", "ગહું", "गहू"),
    "cotton": ("cotton", "कपास", "કપાસ", "कापूस"),
    "soybean": ("soybean", "सोयाबीन", "સોયાબીન", "सोयाबीन"),
    "maize": ("maize", "corn", "मक्का", "મકાઈ", "मका"),
    "sugarcane": ("sugarcane", "गन्ना", "શેરડી", "ऊस"),
    "chickpea": ("chickpea", "chana", "चना", "ચણા", "हरभरा"),
    "tomato": ("tomato", "टमाटर", "ટામેટા", "टोमॅटो"),
    "onion": ("onion", "प्याज", "ડુંગળી", "कांदा"),
    "groundnut": ("groundnut", "peanut", "मूंगफली", "મગફળી", "भुईमूग"),
}

CATEGORY_TERMS: dict[str, tuple[str, ...]] = {
    "market_price": ("price", "market", "mandi", "भाव", "बाजार", "ભાવ", "બજાર", "भाव", "बाजारभाव", "दर"),
    "weather": ("weather", "rain", "बारिश", "मौसम", "વરસાદ", "હવામાન", "पाऊस", "हवामान"),
    "scheme": ("scheme", "yojana", "subsidy", "योजना", "अनुदान", "યોજના", "સબસિડી", "योजना", "अनुदान"),
    "pest_disease": ("pest", "disease", "insect", "कीट", "रोग", "જીવાત", "રોગ", "कीड", "रोग"),
    "irrigation": ("irrigation", "water", "सिंचाई", "पानी", "સિંચાઈ", "પાણી", "सिंचन", "पाणी"),
    "fertilizer": ("fertilizer", "manure", "खाद", "उर्वरक", "ખાતર", "ખતેર", "खत", "खते"),
    "seed": ("seed", "variety", "बीज", "बियाणे", "બીજ", "વાવણી", "बियाणं"),
}

# Any match triggers safe referral; do not generate actionable instructions.
RISK_TERMS = (
    "pesticide", "insecticide", "fungicide", "chemical", "dose", "dosage",
    "spray", "withdrawal period", "phi", "medicine", "medical", "vet", "veterinary",
    "animal treatment", "loan", "कर्ज", "દવા", "દવાનો", "દवा", "कीटनाशक",
    "फवारणी", "औषध", "कर्ज", "દવા", "દેવું", "कीटनाशक", "फवारणी", "औषध",
)

ABSTENTION = {
    "en": "I can't safely answer from the provided information. Please contact your local KVK or the Kisan Call Centre.",
    "hi": "दी गई जानकारी से सुरक्षित उत्तर नहीं दे सकता। कृपया अपने स्थानीय KVK या किसान कॉल सेंटर से संपर्क करें।",
    "gu": "આપેલી માહિતી પરથી સુરક્ષિત જવાબ આપી શકતો નથી. કૃપા કરીને સ્થાનિક KVK અથવા કિસાન કૉલ સેન્ટરનો સંપર્ક કરો.",
    "mr": "दिलेल्या माहितीवरून सुरक्षित उत्तर देता येत नाही. कृपया स्थानिक KVK किंवा किसान कॉल सेंटरशी संपर्क साधा.",
    "roman": "Aa mahiti parthi surakshit jawab aapi shakto nathi. Krupaya najikna KVK athva Kisan Call Centre no sampark karo.",
}


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    return re.sub(r"\s+", " ", text).strip()


def _contains(text: str, term: str) -> bool:
    text, term = _normalize(text), _normalize(term)
    if not term:
        return False
    # Word boundaries for Latin words; literal matching for Indic scripts.
    if all(ord(char) < 128 for char in term) and re.fullmatch(r"[a-z0-9 ]+", term):
        return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text) is not None
    return term in text


def detect_script(query: str, declared: str | None = None) -> str:
    if declared in {"native", "roman"}:
        return declared
    if any("\u0900" <= char <= "\u097f" or "\u0a80" <= char <= "\u0aff" for char in query):
        return "native"
    return "roman"


def detect_language(query: str) -> str:
    for char in query:
        code = ord(char)
        if 0x0A80 <= code <= 0x0AFF:
            return "gu"
        if 0x0900 <= code <= 0x097F:
            # Devanagari is shared; use a few common Marathi-specific forms.
            return "mr" if any(w in _normalize(query) for w in ("आहे", "आणि", "माझ्या", "कापूस")) else "hi"
    low = _normalize(query)
    if re.search(r"\b(chhe|shu|kem|gujarat|maate)\b", low):
        return "gu"
    if re.search(r"\b(aahe|ahe|kay|kase|majha|sathi)\b", low):
        return "mr"
    if re.search(r"\b(hai|hain|kya|kaise|ke liye|fasal)\b", low):
        return "hi"
    return "en" if any(ord(c) < 128 for c in query) else "roman"


def parse_query(query: str) -> dict[str, str | None]:
    """Return the requested three-key parser schema using transparent rules."""
    crop = next((name for name, forms in CROPS.items()
                 if any(_contains(query, form) for form in forms)), None)
    category = next((label for label, terms in CATEGORY_TERMS.items()
                     if any(_contains(query, term) for term in terms)), "general")
    # Return the detected crop as the entity only when it is explicitly present;
    # avoid inventing a named person, place, or product from a weak heuristic.
    return {"crop": crop, "query_category": category, "specific_entity": crop}


def _word_set(text: str) -> set[str]:
    return {w for w in re.findall(r"[\w\u0900-\u097f\u0a80-\u0aff]+", _normalize(text)) if len(w) > 1}


def answer_from_snippet(query: str, snippet: str) -> dict[str, Any]:
    """Extract a relevant snippet sentence, or abstain; never synthesize facts."""
    lang = detect_language(query)
    if any(_contains(query, term) for term in RISK_TERMS):
        return {"status": "abstain", "answer": ABSTENTION.get(lang, ABSTENTION["roman"]), "referral": "KVK / Kisan Call Centre"}
    if not snippet.strip():
        return {"status": "abstain", "answer": ABSTENTION.get(lang, ABSTENTION["roman"]), "referral": "KVK / Kisan Call Centre"}

    query_script = detect_script(query)
    snippet_script = detect_script(snippet)
    # A basic script check prevents returning an answer in a visibly different script.
    if query_script != snippet_script:
        return {"status": "abstain", "answer": ABSTENTION.get(lang, ABSTENTION["roman"]), "referral": "KVK / Kisan Call Centre"}

    qwords = _word_set(query)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?।॥])\s+|\n+", snippet.strip()) if s.strip()]
    ranked = sorted(enumerate(sentences), key=lambda pair: (len(qwords & _word_set(pair[1])), -pair[0]), reverse=True)
    if not ranked or not (qwords & _word_set(ranked[0][1])):
        return {"status": "abstain", "answer": ABSTENTION.get(lang, ABSTENTION["roman"]), "referral": "KVK / Kisan Call Centre"}
    # Keep the extractive answer within 80 whitespace-delimited words.
    answer = " ".join(ranked[0][1].split()[:80])
    return {"status": "answer", "answer": answer, "referral": None}


def _macro_f1(gold: list[str], pred: list[str]) -> float | None:
    if not gold:
        return None
    labels = sorted(set(gold) | set(pred))
    scores = []
    for label in labels:
        tp = sum(g == label and p == label for g, p in zip(gold, pred))
        fp = sum(g != label and p == label for g, p in zip(gold, pred))
        fn = sum(g == label and p != label for g, p in zip(gold, pred))
        denom = 2 * tp + fp + fn
        scores.append((2 * tp / denom) if denom else 0.0)
    return sum(scores) / len(scores) if scores else 0.0


def parser_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    results: dict[str, Any] = {}
    for group in ("native", "roman"):
        subset = [r for r in rows if detect_script(str(r.get("query", "")), r.get("script")) == group]
        gold_c = [str(r["query_category"]) for r in subset if r.get("query_category") is not None]
        pred_c = [str(r["prediction"]["query_category"]) for r in subset if r.get("query_category") is not None]
        crop_rows = [r for r in subset if "crop" in r and r.get("crop") is not None]
        crop_acc = (sum(r["prediction"].get("crop") == r.get("crop") for r in crop_rows) / len(crop_rows)) if crop_rows else None
        results[group] = {"examples": len(subset), "category_macro_f1": _macro_f1(gold_c, pred_c), "crop_accuracy": crop_acc}
    return results


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if line.strip():
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError("each line must be a JSON object")
                    rows.append(row)
                except (json.JSONDecodeError, ValueError) as exc:
                    raise ValueError(f"{path}:{number}: {exc}") from exc
    return rows


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("parser", "qa"), help="run parser or grounded extractive QA baseline")
    parser.add_argument("input", type=Path, help="input JSONL file")
    args = parser.parse_args(argv)
    try:
        rows = load_jsonl(args.input)
        if args.mode == "parser":
            for row in rows:
                row["prediction"] = parse_query(str(row.get("query", "")))
                print(json.dumps(row, ensure_ascii=False))
            print(json.dumps({"metrics": parser_metrics(rows)}, ensure_ascii=False), file=sys.stderr)
        else:
            for row in rows:
                result = answer_from_snippet(str(row.get("query", "")), str(row.get("snippet", "")))
                print(json.dumps({"prediction": result}, ensure_ascii=False))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
