"""AutoClassification: sort the failures of a run into categories, with the action each needs.

    python AutoClassification/auto_classify.py                       # reads reports/junit.xml
    python AutoClassification/auto_classify.py reports/flaky/run_*.xml --csv reports/classification.csv

It reads JUnit XML (every pytest run writes reports/junit.xml), takes every failed, errored, skipped
and xfailed test, and gives it the category of the first matching rule of AutoClassification/rules.json
(known defect, set-up, login, browser/environment, element not found, timeout, product defect). It
prints a summary per category and per test (with the failed step, from the "failed in Step N" note),
and writes a CSV for a spreadsheet or an e-mail. Passed tests are counted, not listed.

Day 8 failure analysis: the rules turn routine B1 ("classify") into one command.
"""
import argparse
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass
from operator import attrgetter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_FILE = Path(__file__).resolve().parent / "rules.json"


@dataclass
class Classification:
    test: str
    outcome: str  # failed, error, skipped, xfailed
    category: str
    action: str
    message: str  # the first line of the failure message
    failed_step: str


class AutoClassifier:
    def __init__(self, rules_file: Path = RULES_FILE):
        config = json.loads(Path(rules_file).read_text(encoding="utf-8"))
        self.rules = [{**rule, "regex": re.compile(rule["pattern"])} for rule in config["rules"]]
        self.fallback = config["fallback"]
        self.passed = 0
        self.results: list[Classification] = []

    ############################################################################
    # Read methods
    # Scope: JUnit XML > outcome, message, details per test
    ############################################################################
    def read_junit_file(self, path: Path):
        """Classify every test case of one JUnit file that did not simply pass."""
        for case in ET.parse(path).iter("testcase"):
            outcome, element = self._outcome(case)
            if outcome == "passed":
                self.passed += 1
                continue
            message = (element.get("message") or "").strip()
            details = element.text or ""
            test = f"{case.get('classname')}::{case.get('name')}"
            self.results.append(self.classify(test, outcome, message, details))

    @staticmethod
    def _outcome(case):
        for tag, outcome in (("failure", "failed"), ("error", "error")):
            element = case.find(tag)
            if element is not None:
                return outcome, element
        skipped = case.find("skipped")
        if skipped is not None:
            return ("xfailed" if skipped.get("type") == "pytest.xfail" else "skipped"), skipped
        return "passed", None

    ############################################################################
    # Classify methods
    # Scope: One test > the first matching rule
    ############################################################################
    def classify(self, test: str, outcome: str, message: str, details: str) -> Classification:
        """The category and action of one test: the first rule matching its outcome and text."""
        text = f"{message}\n{details}"
        step = re.search(r"failed in (Step \d+: [^\n]+)", text)
        first_line = message.splitlines()[0][:200] if message else ""
        for rule in self.rules:
            if outcome in rule["outcomes"] and rule["regex"].search(text):
                return Classification(test, outcome, rule["category"], rule["action"], first_line,
                                      step.group(1) if step else "")
        return Classification(test, outcome, self.fallback["category"], self.fallback["action"], first_line,
                              step.group(1) if step else "")

    ############################################################################
    # Report methods
    # Scope: Console summary, CSV
    ############################################################################
    def print_summary(self):
        """Counts per category, then every classified test with its failed step and action."""
        counts = Counter(result.category for result in self.results)
        print(f"\nAutoClassification: {self.passed} passed, {len(self.results)} to look at")
        for category, count in counts.most_common():
            print(f"  {count:3}  {category}")
        for result in sorted(self.results, key=attrgetter("category", "test")):
            print(f"\n[{result.category}] {result.test} ({result.outcome})")
            if result.failed_step:
                print(f"  step   : {result.failed_step}")
            print(f"  error  : {result.message}")
            print(f"  action : {result.action}")

    def write_csv(self, path: Path):
        """One row per classified test: test, outcome, category, failed step, message, action."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["test", "outcome", "category", "failed_step", "message", "action"])
            for result in self.results:
                writer.writerow([result.test, result.outcome, result.category, result.failed_step,
                                 result.message, result.action])
        print(f"\nCSV: {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sort the failures of a run into categories.")
    parser.add_argument("junit_files", nargs="*", type=Path, default=[ROOT / "reports" / "junit.xml"])
    parser.add_argument("--csv", type=Path, default=ROOT / "reports" / "auto_classification.csv")
    args = parser.parse_args()
    classifier = AutoClassifier()
    for path in args.junit_files:
        classifier.read_junit_file(path)
    classifier.print_summary()
    classifier.write_csv(args.csv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
