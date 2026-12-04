"""Command-line interface for Grounded or Not."""

import argparse
import json
from pathlib import Path

from checker import check_answer


def _read(value: str) -> str:
    path = Path(value)
    return path.read_text(encoding="utf-8") if path.is_file() else value


def main() -> int:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference document.")
    parser.add_argument("--reference", help="Reference text or path to a UTF-8 text file")
    parser.add_argument("--answer", help="Answer text or path to a UTF-8 text file")
    parser.add_argument("--examples", help="Optional JSON file containing cases [{reference, answer}]")
    args = parser.parse_args()

    if args.examples:
        cases = json.loads(Path(args.examples).read_text(encoding="utf-8"))
        if not isinstance(cases, list):
            parser.error("examples JSON must be a list of {reference, answer} objects")
        for index, case in enumerate(cases, 1):
            if not isinstance(case, dict) or not isinstance(case.get("reference"), str) or not isinstance(case.get("answer"), str):
                parser.error(f"example {index} must contain string fields 'reference' and 'answer'")
            print(f"Example {index}:")
            _print_results(check_answer(case["reference"], case["answer"]))
        return 0

    if args.reference is None or args.answer is None:
        parser.error("provide --reference and --answer, or use --examples")
    _print_results(check_answer(_read(args.reference), _read(args.answer)))
    return 0


def _print_results(results) -> None:
    if not results:
        print("No claims found.")
    for result in results:
        print(f"Claim: {result.claim}\nVerdict: {result.verdict}\nEvidence: {result.evidence or '(none)'}\nExplanation: {result.explanation}\n")


if __name__ == "__main__":
    raise SystemExit(main())
