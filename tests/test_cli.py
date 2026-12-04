"""Проверки запуска транслятора через командную строку."""

import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
EXIT_SUCCESS = 0
EXIT_ERROR = 1


def run_translator(input_path):
    """Запустить транслятор и сохранить вывод обоих потоков."""
    return subprocess.run(
        ["bash", "run.sh", "--input", str(input_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


class CliTests(unittest.TestCase):
    """Проверить YAML и обработку синтаксической ошибки."""

    def assert_yaml(self, filename, expected):
        """Сравнить полученный YAML с ожидаемой конфигурацией."""
        result = run_translator(EXAMPLES / filename)
        self.assertEqual(result.returncode, EXIT_SUCCESS, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(yaml.safe_load(result.stdout), expected)

    def test_greenhouse(self):
        """Проверить конфигурацию полива теплицы."""
        self.assert_yaml(
            "greenhouse.conf",
            {
                "greenhouse": {
                    "name": "Северная теплица",
                    "interval": 12.5,
                    "moisture": 0.5,
                },
            },
        )

    def test_delivery(self):
        """Проверить расчёт стоимости доставки."""
        self.assert_yaml(
            "delivery.conf",
            {
                "delivery": {
                    "service": "Курьерская доставка",
                    "surcharge": 75.0,
                    "total": 200.0,
                },
            },
        )

    def test_syntax_error(self):
        """Проверить код завершения и вывод при ошибке."""
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "invalid config.conf"
            input_path.write_text("[ name => ]", encoding="utf-8")
            result = run_translator(input_path)

        self.assertEqual(result.returncode, EXIT_ERROR)
        self.assertEqual(result.stdout, "")
        self.assertIn("строка 1, столбец 11", result.stderr)
