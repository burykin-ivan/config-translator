"""Проверки грамматики"""

import unittest

from lark.exceptions import UnexpectedInput

from src.translator import parse_config


class GrammarTests(unittest.TestCase):
    """Проверки основных конструкций конфигурации."""

    def test_nested_dictionary_and_comments(self):
        """Разобрать вложенный словарь с обоими видами комментариев."""
        source = r"""
        \ Настройки полива
        [
            interval => 12.5,
            { Комментарий
              на двух строках }
            garden => [
                name => q(Теплица),
                moisture => .5,
            ],
        ]
        """

        tree = parse_config(source)
        numbers = [str(node.children[0]) for node in tree.find_data("number")]
        strings = [str(node.children[0]) for node in tree.find_data("string")]

        self.assertEqual(len(list(tree.find_data("dictionary"))), 2)
        self.assertCountEqual(numbers, ["12.5", ".5"])
        self.assertEqual(strings, ["q(Теплица)"])

    def test_empty_dictionary(self):
        """Разобрать словарь без записей."""
        tree = parse_config("[]")
        self.assertEqual(list(tree.find_data("entry")), [])

    def test_invalid_syntax(self):
        """Отвергнуть неверные имена, значения и разделители."""
        invalid_sources = (
            "[ Name => 1.0 ]",
            "[ name => 1 ]",
            "[ first => 1.0 second => 2.0 ]",
            "[ name => q(Теплица ]",
            "{ Комментарий без закрывающей скобки",
        )

        for source in invalid_sources:
            with self.subTest(source=source):
                with self.assertRaises(UnexpectedInput):
                    parse_config(source)
