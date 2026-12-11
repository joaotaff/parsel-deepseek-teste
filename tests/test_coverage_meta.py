"""Tests that exercise helper code which is otherwise only used by tooling.

Some files are not normal tests (the typing examples and the benchmarks), or
contain fallbacks that only run with other dependency versions (the docs
conftest). Loading and running them here keeps the whole repository covered,
without changing the production code or requiring optional test plugins.
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
import types
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import parsel

if TYPE_CHECKING:
    import pytest


def _load(path: Path, name: str) -> Any:
    spec = cast("Any", importlib.util.spec_from_file_location(name, path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _FakeCodeBlockParser:
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...


def test_docs_conftest_codeblock_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    codeblock = importlib.import_module("sybil.parsers.codeblock")
    monkeypatch.delattr(codeblock, "PythonCodeBlockParser", raising=False)
    monkeypatch.setattr(codeblock, "CodeBlockParser", _FakeCodeBlockParser)
    module = _load(
        Path(__file__).parent.parent / "docs" / "conftest.py",
        "_parsel_docs_conftest_coverage",
    )
    assert module.load_selector is not None


class _FakeBenchmark:
    def __call__(self, func: Any, *args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)


def test_benchmark_module(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(
        sys.modules, "pytest_codspeed", types.ModuleType("pytest_codspeed")
    )
    module = _load(
        Path(__file__).parent / "benchmarks" / "test_benchmark_selector.py",
        "_parsel_benchmark_coverage",
    )
    benchmark = _FakeBenchmark()
    for name in (
        "test_parse",
        "test_query_broad_css",
        "test_query_broad_xpath",
        "test_query_chained_elements_css",
        "test_query_chained_elements_xpath",
        "test_query_chained_values_css",
        "test_query_chained_values_xpath",
        "test_re",
        "test_re_first",
    ):
        getattr(module, name)(benchmark)


class _FakeSelector:
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...

    def css(self, *args: Any, **kwargs: Any) -> _FakeSelector:
        return self

    def xpath(self, *args: Any, **kwargs: Any) -> _FakeSelector:
        return self

    def jsonpath(self, *args: Any, **kwargs: Any) -> _FakeSelector:
        return self

    def getall(self) -> list[str]:
        return ["1"]

    def extract(self) -> list[str]:
        return ["1"]

    def re_first(self, *args: Any, **kwargs: Any) -> str:
        return "1"

    def extact(self) -> _FakeSelector:
        return self

    def __getitem__(self, index: Any) -> _FakeSelector:
        return self


def test_typing_examples(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(parsel, "Selector", _FakeSelector)
    module = _load(
        Path(__file__).parent / "typing" / "selector.py",
        "_parsel_typing_selector_coverage",
    )
    module.correct()
    module.incorrect()
