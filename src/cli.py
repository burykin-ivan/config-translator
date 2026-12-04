"""Командная строка транслятора конфигураций."""

import argparse
import sys
from pathlib import Path

import yaml
from lark.exceptions import UnexpectedInput

from .evaluator import EvaluationError, evaluate_config


EXIT_ERROR = 1


def report_syntax_error(source, error):
    """Показать строку и столбец синтаксической ошибки."""
    line = error.line
    column = error.column

    if line is None or line < 1:
        line = source.count("\n") + 1
        column = len(source.rpartition("\n")[2]) + 1

    print(
        f"Синтаксическая ошибка: строка {line}, столбец {column}.",
        file=sys.stderr,
    )


def main() -> int:
    """Прочитать файл конфигурации и вывести результат в YAML."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка. Вариант 6."
    )
    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="путь к исходному файлу конфигурации",
    )
    args = parser.parse_args()

    try:
        source = args.input.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"Не удалось прочитать файл: {error}", file=sys.stderr)
        return EXIT_ERROR

    try:
        config = evaluate_config(source)
    except UnexpectedInput as error:
        report_syntax_error(source, error)
        return EXIT_ERROR
    except EvaluationError as error:
        print(f"Ошибка вычисления: {error}", file=sys.stderr)
        return EXIT_ERROR

    yaml.safe_dump(config, sys.stdout, allow_unicode=True, sort_keys=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
