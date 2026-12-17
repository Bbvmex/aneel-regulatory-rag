import re

from aneel_rag.config.settings import PROJECT_ROOT

README = PROJECT_ROOT / "README.md"
# Percentages and decimals such as 0.83; integers (Art. 679, N=52) are not metrics.
METRIC = re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s*%|(?<![\w.])\d+\.\d+(?![\w.])")
REPORT_LINK = re.compile(r"\]\((eval/reports/[^)\s]+\.md)\)")


def _results_section() -> list[str]:
    lines = README.read_text(encoding="utf-8").splitlines()
    start = lines.index("## Results") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines[start:end]


def check_lines(lines: list[str]) -> list[str]:
    """Return a problem for each metric line without a report link or not backed by it."""
    problems = []
    for line in lines:
        numbers = [m.replace(" ", "") for m in METRIC.findall(line)]
        if not numbers:
            continue
        links = REPORT_LINK.findall(line)
        if not links:
            problems.append(f"no eval/reports/ link: {line}")
            continue
        reports = ""
        for link in links:
            path = PROJECT_ROOT / link
            if not path.exists():
                problems.append(f"missing report {link}: {line}")
            else:
                reports += path.read_text(encoding="utf-8")
        for number in numbers:
            if reports and number not in reports:
                problems.append(f"{number} not found in the linked report: {line}")
    return problems


def test_results_section_exists():
    assert _results_section(), "README needs a non-empty '## Results' section"


def test_results_numbers_come_from_reports():
    assert check_lines(_results_section()) == []


def test_check_flags_unlinked_metric():
    assert check_lines(["Recall is 94.4% on the dataset."])
    assert check_lines(["Faithfulness 0.93"])


def test_check_ignores_plain_numbers():
    assert check_lines(["Art. 679 and N=52 items, 110 questions."]) == []
