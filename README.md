# Grounded or Not

A small Python 3.11 command-line checker that compares sentence-like claims in an answer with sentences in a reference document. It uses only the Python standard library.

## Run it

Pass reference and answer text directly, or give paths to UTF-8 text files (a value is treated as a file path when it names an existing file):

```powershell
python main.py --reference "The service supports offline access." --answer "The service supports offline access."
```

The output shows each original claim, its verdict, the most relevant evidence sentence when available, and an explanation.

To run your own cases, add objects with `reference` and `answer` string fields to `examples.json` (the supplied file is an empty list):

```json
[
  {"reference": "The plan costs $20 per month.", "answer": "The plan costs $20 per month."},
  {"reference": "The service is available in Canada.", "answer": "The service is available in Mexico."},
  {"reference": "Users must enable two-factor authentication.", "answer": "Users do not need two-factor authentication."}
]
```

Run those cases with one command:

```powershell
python main.py --examples examples.json
```

## Run tests

```powershell
python -m unittest
```

## How the heuristic works

The checker splits text into sentence-like units, compares meaningful word sets, and chooses the most relevant reference sentence. It requires every non-glue claim word to appear in the evidence before returning **Supported**; keyword overlap by itself can produce at most **Partially Supported**. It checks number differences and negation conflicts first. Words such as `not`, `only`, and `must` are retained during matching. A detected number or negation conflict yields **Unsupported**.

## Limitations

This is a transparent lexical heuristic, not a language model or a proof system. It may miss paraphrases and synonyms, mishandle abbreviations or complex sentence boundaries, and mistake unrelated numbers or negation for a conflict when sentences share words. It does not reliably resolve pronouns, context across multiple sentences, modality, scope, or multi-part claims. “Supported” means the simple token checks passed; it is not a guarantee of entailment. Review results for high-stakes use.
