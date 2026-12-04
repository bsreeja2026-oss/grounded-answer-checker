"""A small, explainable heuristic checker for answer grounding."""

import re
from dataclasses import dataclass


@dataclass
class ClaimResult:
    claim: str
    verdict: str
    evidence: str
    explanation: str


_WORD_RE = re.compile(r"\b[\w]+(?:['’][\w]+)?\b", re.UNICODE)
_NUMBER_RE = re.compile(r"(?<!\w)[+-]?\d+(?:[.,]\d+)*(?:%|\b)")
_NEGATION = {"not", "no", "never", "without", "neither", "nor", "n't"}
# Exclude only grammatical glue. In particular, "not", "only", and "must"
# remain in the comparison vocabulary.
_GLUE = {
    "a", "an", "the", "and", "or", "but", "if", "then", "than", "as",
    "at", "by", "for", "from", "in", "into", "of", "on", "onto", "to",
    "with", "about", "after", "before", "between", "during", "through",
    "over", "under", "is", "are", "was", "were", "be", "been", "being",
    "am", "it", "its", "this", "that", "these", "those", "i", "you", "he",
    "she", "we", "they", "them", "their", "his", "her", "our", "your",
    "which", "who", "what", "when", "where", "how", "do", "does", "did",
    "has", "have", "had", "can", "could", "would", "should", "will",
}


def split_claims(answer: str) -> list[str]:
    """Split an answer into non-empty sentence-like claims."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|[\r\n]+", answer.strip()) if part.strip()]


def _tokens(text: str) -> set[str]:
    return {token.casefold() for token in _WORD_RE.findall(text)}


def _content(text: str) -> set[str]:
    return _tokens(text) - _GLUE


def _numbers(text: str) -> set[str]:
    return {n.replace(",", "") for n in _NUMBER_RE.findall(text)}


def _negated(text: str) -> bool:
    tokens = _tokens(text)
    return bool(tokens & _NEGATION) or any(t.endswith("n't") for t in tokens)


def _compare(claim: str, sentence: str) -> tuple[str, str, float]:
    claim_terms = _content(claim)
    evidence_terms = _content(sentence)
    overlap = claim_terms & evidence_terms
    score = len(overlap) / len(claim_terms) if claim_terms else 0.0

    claim_numbers, evidence_numbers = _numbers(claim), _numbers(sentence)
    if claim_numbers and evidence_numbers and claim_numbers != evidence_numbers and score >= 0.35:
        return "mismatch", "The claim's number(s) do not match the relevant reference sentence.", score
    if score >= 0.35 and _negated(claim) != _negated(sentence):
        return "mismatch", "The claim and reference sentence differ in negation.", score

    # A supported verdict requires every non-glue claim term to appear in the
    # evidence, plus a minimum amount of content; overlap alone is insufficient.
    if claim_terms and claim_terms <= evidence_terms and len(claim_terms) >= 2:
        return "supported", "All key claim terms appear in the evidence, with no detected number or negation conflict.", score
    if score >= 0.35:
        return "partial", "Some key terms appear in the evidence, but the full claim is not established.", score
    return "unsupported", "No sufficiently relevant evidence was found in the reference.", score


def check_answer(reference: str, answer: str) -> list[ClaimResult]:
    """Classify each sentence-like claim against reference sentences."""
    evidence_sentences = split_claims(reference)
    results = []
    for claim in split_claims(answer):
        ranked = [(sentence, *_compare(claim, sentence)) for sentence in evidence_sentences]
        if not ranked:
            results.append(ClaimResult(claim, "Unsupported", "", "The reference contains no evidence sentences."))
            continue
        best = max(ranked, key=lambda item: item[3])
        evidence, kind, explanation, _ = best
        # A mismatch is decisive only when the sentence is lexically relevant.
        if kind == "mismatch":
            verdict = "Unsupported"
        elif kind == "supported":
            verdict = "Supported"
        elif kind == "partial":
            verdict = "Partially Supported"
        else:
            verdict = "Unsupported"
        results.append(ClaimResult(claim, verdict, evidence if kind != "unsupported" else "", explanation))
    return results
