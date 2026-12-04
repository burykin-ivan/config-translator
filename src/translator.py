"""Синтаксический разбор учебного конфигурационного языка."""

from pathlib import Path

from lark import Lark, Tree


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")

PARSER = Lark(
    GRAMMAR_PATH.read_text(encoding="utf-8"),
    parser="earley",
    maybe_placeholders=False,
)


def parse_config(source: str) -> Tree:
    """Разбор текста конфигурации и возврат дерева разбора."""
    return PARSER.parse(source)
