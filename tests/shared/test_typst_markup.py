"""Public title/abstract extraction in each standalone Typst-capable parser."""

import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType

import pytest

from tests.support.paths import SKILLS_ROOT


@pytest.fixture(
    scope="module", params=["latex-paper-en", "typst-paper", "paper-audit", "cover-letter"]
)
def parser(request: pytest.FixtureRequest) -> ModuleType:
    path = SKILLS_ROOT / request.param / "scripts" / "parsers.py"
    name = "_markup_" + request.param.replace("-", "_")
    saved_path, saved_modules = sys.path[:], sys.modules.copy()
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        sys.path.insert(0, str(path.parent))
        spec.loader.exec_module(module)
        assert module.__file__ and Path(module.__file__).resolve() == path
        assert hasattr(module, "LatexParser") == (request.param != "typst-paper")
        for extract in (module.extract_title, module.extract_abstract):
            assert Path(extract.__code__.co_filename).resolve() == path
        return module
    finally:
        sys.path[:] = saved_path
        for key in sys.modules.keys() - saved_modules.keys():
            del sys.modules[key]
        sys.modules.update(saved_modules)


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ("  A\u2003B\t C\n日本語", "A B C 日本語"),
        ("#强调_2[Résumé]与#_3[ABC]!", "Résumé与ABC!"),
        ("#e\u0301[X] #²[字]", "#e\u0301 X 字"),
        ("#emph[]", ""),
        ("#emph[#strong[Paper]]", "Paper"),
        ("#a[alpha]#b[beta] @cite <label> $a + b$", "alphabeta @cite <label> $a + b$"),
        ("#emph[Text [note]]", "#emph Text note"),
        ("#a[#b[Science][Study]]", "#a Science Study"),
        ("#foo(a#bar(b)c) #foo(X)Z", "c) Z"),
        ("#foo(#bar(poem", "#foo(#bar(poem"),
        ("#a[x#b[](q)]", "x(q)"),
        ("#emph[#strong][Paper]", "Paper"),
        ("#a[#b][#c][Paper]", "Paper"),
        ("#a[#b][#c[hello]][world]", "hello world"),
        ("#u#x[]v[Paper]", "Paper"),
        ("##x[name][Paper]", "Paper"),
        ("##a[#b[]]Y[Text]", "Text"),
        ("##a[x[y]][z]", "##a x y z"),
    ],
)
def test_field_text(parser: ModuleType, body: str, expected: str) -> None:
    template = f"#show: ieee.with(title: [{body}], abstract: [{body}])"
    assert parser.extract_title(template) == expected
    assert parser.extract_abstract(template) == expected
    assert parser.extract_title(f"#set document(title: [{body}])") == expected
    assert parser.extract_abstract(f"#abstract[{body}]") == expected
    assert parser.extract_abstract(f"= 摘要\n{body}\n= Next\nignored") == expected


def test_unclosed_block_vs_incomplete_heading_text(parser: ModuleType) -> None:
    assert parser.extract_title("#set document(title: [#emph[Paper])") == ""
    assert parser.extract_abstract("#abstract[#emph[Paper]") == ""
    assert parser.extract_abstract("= Abstract\n#emph[Paper") == "#emph Paper"
    assert parser.extract_abstract("= Abstract\n#a[#b[X]") == "#a X"
    assert parser.extract_abstract("= Abstract\n#a[X]]tail") == "X tail"


@pytest.mark.parametrize("depth", [2, 1024])
def test_preserve_text_across_layers(parser: ModuleType, depth: int) -> None:
    nested = "#emph[" * depth + "x" + "]" * depth
    plain = "x" * len(nested)
    for body, expected in (
        (nested, "x"),
        (plain, plain),
        ("#a[L" * depth + "core" + "R]" * depth, "L" * depth + "core" + "R" * depth),
        ("#a[X]#b[Y]" * depth, "XY" * depth),
        ("#a[#b]" + "[#b]" * depth + "[core]", "core"),
        ("#a[" * depth + "[note]" + "]" * depth, "#a " * depth + "note"),
    ):
        assert parser.extract_title(f"#set document(title: [{body}])") == expected
        assert parser.extract_abstract(f"#abstract[{body}]") == expected

    # Only a heading passes an incomplete field through to markup cleanup.
    incomplete = "#a[L" * depth + "#b[core]"
    assert parser.extract_abstract(f"= Abstract\n{incomplete}") == "#a L" * depth + "core"


def test_nested_title_substitution_work(
    parser: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Count regex input, independent of machine speed. Other costs need scaling tests."""
    depth = 128
    body = "#emph[x" * depth + "core" + "]" * depth
    original = re.sub
    scanned = 0

    def measure(pattern, repl, string, *args, **kwargs):
        nonlocal scanned
        scanned += len(string)
        return original(pattern, repl, string, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(re, "sub", measure)
        title = parser.extract_title(f"#set document(title: [{body}])")
    assert title == "x" * depth + "core"
    assert scanned <= 8 * len(body)
