"""Standalone CLI contracts for Typst markup, captured before the parser change."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.support.paths import SKILLS_ROOT

NESTED = "#emph[" * 1024 + "We propose." + "]" * 1024
TITLE_ONLY = "#set document(title: [Paper])\n"


@pytest.fixture(scope="module")
def scripts(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    """Install each skill separately, with no sibling skills or cached bytecode."""
    result = {}
    for skill in ("typst-paper", "latex-paper-en", "paper-audit", "cover-letter"):
        root = tmp_path_factory.mktemp("install") / skill
        result[skill] = shutil.copytree(
            SKILLS_ROOT / skill / "scripts",
            root / "scripts",
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        if skill == "cover-letter":
            shutil.copytree(SKILLS_ROOT / skill / "templates", root / "templates")
    return result


def run_cli(script: Path, paper: Path, *args: str, code: int = 0) -> tuple[str, str]:
    """Run both modes from the manuscript directory and verify each is read-only."""
    original = paper.read_bytes()
    outputs = []
    for flags in ([], ["--json"]):
        # Ignore PYTHONPATH and site hooks while keeping the installed script directory.
        proc = subprocess.run(
            [sys.executable, "-E", "-S", "-B", "-X", "utf8", script, *args, paper.name, *flags],
            cwd=paper.parent,
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )
        assert paper.read_bytes() == original
        assert proc.returncode == code, (proc.stdout, proc.stderr)
        if code == 2:
            assert proc.stdout == ""
            outputs.append(proc.stderr)
        else:
            assert proc.stderr == ""
            outputs.append(proc.stdout)
    return outputs[0], outputs[1]


@pytest.mark.parametrize("skill", ["typst-paper", "latex-paper-en"])
def test_short_abstract_is_analyzed(scripts: dict[str, Path], tmp_path: Path, skill: str) -> None:
    paper = tmp_path / "paper.typ"
    paper.write_text(f"#abstract[{NESTED}]\n", encoding="utf-8")
    text, raw = run_cli(scripts[skill] / "analyze_abstract.py", paper)
    assert "Language: en\nStatus: FAIL" in text
    assert "Words: 2 (limit: 150–250) [WARNING]" in text
    assert text.count('Evidence: "We propose."') == 2
    report = json.loads(raw)
    assert Path(report["file"]) == paper.resolve()
    assert report["language"] == "en"
    assert report["status"] == "FAIL"
    assert report["count"] == {
        "type": "words",
        "count": 2,
        "limit": {"min": 150, "max": 250},
        "status": "WARNING",
    }
    assert {
        name: (item["status"], item["evidence"]) for name, item in report["elements"].items()
    } == {
        "background": ("MISSING", ""),
        "objective": ("PRESENT", "We propose."),
        "methods": ("PRESENT", "We propose."),
        "results": ("MISSING", ""),
        "conclusion": ("MISSING", ""),
    }


@pytest.mark.parametrize("skill", ["typst-paper", "latex-paper-en"])
def test_absent_abstract_is_an_error(scripts: dict[str, Path], tmp_path: Path, skill: str) -> None:
    paper = tmp_path / "paper.typ"
    paper.write_text(TITLE_ONLY, encoding="utf-8")
    text, raw = run_cli(scripts[skill] / "analyze_abstract.py", paper, code=1)
    message = "No abstract found in document."
    assert f"Status: ERROR\nError: {message}" in text
    assert json.loads(raw) == {"status": "ERROR", "message": message, "elements": {}}


# Complete diagnostics on the same input. Only A1 is shared between the two
# equivalent abstracts. The paragraph check uses a different view of the source.
A0 = {
    "module": "PRESUBMISSION",
    "line": None,
    "severity": "Major",
    "priority": "P1",
    "message": "[A0] Abstract was not detected; submission packages need a visible abstract.",
    "code": "A0",
}
A1 = {
    "module": "PRESUBMISSION",
    "line": None,
    "severity": "Major",
    "priority": "P1",
    "message": (
        "[A1] Abstract five-element check is incomplete; "
        "missing background, method, results, conclusion."
    ),
    "code": "A1",
}
G2 = {
    "module": "PRESUBMISSION",
    "line": 1,
    "severity": "Minor",
    "priority": "P2",
    "message": (
        "[G2] Long paragraph detected (1027 words, 1 sentences); "
        "split or add a clearer topic sentence."
    ),
    "code": "G2",
}


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param(TITLE_ONLY, [A0], id="missing"),
        pytest.param("#abstract[We propose.]\n", [A1], id="plain"),
        pytest.param(f"#abstract[{NESTED}]\n", [A1, G2], id="nested"),
    ],
)
def test_presubmission_diagnostics(
    scripts: dict[str, Path], tmp_path: Path, source: str, expected: list[dict]
) -> None:
    paper = tmp_path / "paper.typ"
    paper.write_text(source, encoding="utf-8")
    text, raw = run_cli(scripts["paper-audit"] / "pre_submission_check.py", paper)
    assert json.loads(raw) == expected
    lines = text.splitlines()
    assert len(lines) == len(expected)
    assert lines[0] == f"% PRESUBMISSION [Severity: Major] [Priority: P1]: {expected[0]['message']}"
    if G2 in expected:
        assert (
            lines[1]
            == f"% PRESUBMISSION (Line 1) [Severity: Minor] [Priority: P2]: {G2['message']}"
        )


GENERATE = ("--mode", "generate", "--manuscript")
TEMPLATE = f"#show: ieee.with(title: [#emph[#strong[Résumé Study]]], abstract: [{NESTED}])\n"
NATIVE_TITLE = "\\title{Native Paper}\n"
NATIVE_ABSTRACT = "\\begin{abstract}Native abstract.\\end{abstract}\n"


@pytest.mark.parametrize(
    ("source", "title", "abstract"),
    [
        pytest.param(TEMPLATE, "Résumé Study", "We propose.", id="template"),
        pytest.param(
            NATIVE_TITLE + f"#abstract[{NESTED}]\n",
            "Native Paper",
            "We propose.",
            id="abstract-fallback",
        ),
        pytest.param(
            NATIVE_TITLE + NATIVE_ABSTRACT + TEMPLATE,
            "Native Paper",
            "Native abstract.",
            id="native-precedence",
        ),
    ],
)
def test_cover_letter_facts_and_draft(
    scripts: dict[str, Path], tmp_path: Path, source: str, title: str, abstract: str
) -> None:
    paper = tmp_path / "paper.tex"
    paper.write_text(source, encoding="utf-8")
    text, raw = run_cli(scripts["cover-letter"] / "cover_letter.py", paper, *GENERATE)
    result = json.loads(raw)
    assert result["mode"] == "generate"
    assert result["journal"] == "generic"
    assert Path(result["manuscript"]) == paper.resolve()
    assert result["findings"] == []
    assert result["facts"]["title"] == title
    assert result["facts"]["abstract"] == abstract
    assert result["facts"]["contributions"] == []
    assert text == result["draft"] + "\n"
    assert text.startswith(f'Dear Editor,\n\nWe submit "{title}" for consideration at Generic.')
    assert "- [Key contribution to be confirmed from manuscript]" in text
    assert text.endswith("Sincerely,\n[Corresponding author]\n\n")


def test_cover_letter_missing_fields(scripts: dict[str, Path], tmp_path: Path) -> None:
    paper = tmp_path / "paper.tex"
    paper.write_text("Body text.", encoding="utf-8")
    text, raw = run_cli(scripts["cover-letter"] / "cover_letter.py", paper, *GENERATE, code=1)
    result = json.loads(raw)
    assert result["facts"]["title"] == result["facts"]["abstract"] == ""
    assert "[Manuscript title to be confirmed]" in result["draft"]
    assert text.startswith(result["draft"])
    missing = [
        "Manuscript fact `title` could not be extracted",
        "Manuscript fact `abstract` could not be extracted",
    ]
    assert [item["title"] for item in result["findings"]] == missing
    assert all(message in text for message in missing)


def test_cover_letter_rejects_typst(scripts: dict[str, Path], tmp_path: Path) -> None:
    paper = tmp_path / "paper.typ"
    paper.write_text(TEMPLATE, encoding="utf-8")
    errors = run_cli(scripts["cover-letter"] / "cover_letter.py", paper, *GENERATE, code=2)
    assert errors == ("Unsupported manuscript format: .typ; expected .tex\n",) * 2
