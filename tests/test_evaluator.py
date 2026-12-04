"""Проверки констант и вычислений варианта 6."""

import unittest

from src.evaluator import EvaluationError, evaluate_config


class EvaluatorTests(unittest.TestCase):
    """Проверить вычисления и обработку ошибок."""

    def test_arithmetic(self):
        """Проверить все операции, включая порядок операндов."""
        source = """
        let weight = 2.5;
        let total = $+ weight 1$;
        [
            sum => $+ total 2$,
            difference => $- 10 3$,
            product => $* 2 3$,
            quotient => $/ 9 2$,
            smallest => $min 8 3 5$,
        ]
        """

        self.assertEqual(
            evaluate_config(source),
            {
                "sum": 5.5,
                "difference": 7,
                "product": 6,
                "quotient": 4.5,
                "smallest": 3,
            },
        )

    def test_nested_values(self):
        """Вычислить вложенное выражение внутри словаря."""
        source = "[ garden => [ name => q(Теплица), value => $+ 1 $* 2 3$$ ] ]"
        self.assertEqual(
            evaluate_config(source),
            {"garden": {"name": "Теплица", "value": 7}},
        )

    def test_evaluation_errors(self):
        """Проверить сообщения об ошибках вычисления."""
        cases = (
            ("[ value => $+ missing 1$ ]", "неизвестная константа"),
            ("[ value => $/ 4 0$ ]", "деление на ноль"),
            ("let x = 1.0; let x = 2.0; []", "константа уже объявлена"),
            ("let x = q(текст); [ value => $+ x 1$ ]", "должны быть числами"),
        )

        for source, message in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(EvaluationError, message):
                    evaluate_config(source)
