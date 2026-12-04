"""Вычисление значений учебной конфигурации."""

from operator import add, mul, sub, truediv

from lark import Transformer
from lark.exceptions import VisitError

from .translator import parse_config


OPERATIONS = {
    "+": add,
    "-": sub,
    "*": mul,
    "/": truediv,
}


class EvaluationError(ValueError):
    """Ошибка при вычислении значения конфигурации."""


class ConfigEvaluator(Transformer):
    """Преобразовать дерево Lark в словарь Python."""

    def __init__(self):
        """Создать таблицу констант для одной конфигурации."""
        super().__init__()
        self.constants = {}

    def start(self, children):
        """Вернуть корневой словарь после обработки объявлений."""
        return children[-1]

    def declaration(self, children):
        """Сохранить вычисленное значение константы."""
        name, value = children
        if name in self.constants:
            raise EvaluationError(f"константа уже объявлена: {name}")
        self.constants[name] = value

    def dictionary(self, children):
        """Собрать словарь из пар имени и значения."""
        return dict(children)

    def entry(self, children):
        """Вернуть имя и значение одной записи."""
        name, value = children
        return str(name), value

    def number(self, children):
        """Преобразовать числовой литерал в число Python."""
        literal = str(children[0])
        return float(literal) if "." in literal else int(literal)

    def string(self, children):
        """Извлечь текст из записи q(...)."""
        return str(children[0]).removeprefix("q(").removesuffix(")")

    def expression(self, children):
        """Вернуть результат вычисления внутри знаков доллара."""
        return children[0]

    def reference(self, children):
        """Получить значение ранее объявленной константы."""
        name = children[0]
        if name not in self.constants:
            raise EvaluationError(f"неизвестная константа: {name}")
        return self.constants[name]

    def binary(self, children):
        """Выполнить арифметическую операцию над двумя числами."""
        operator, left, right = children
        ensure_numbers((left, right))
        try:
            return OPERATIONS[operator](left, right)
        except ZeroDivisionError as error:
            raise EvaluationError("деление на ноль") from error

    def minimum(self, children):
        """Найти наименьшее из числовых значений."""
        ensure_numbers(children)
        return min(children)


def ensure_numbers(values):
    """Проверить, что операнды являются числами."""
    if any(not isinstance(value, (int, float)) for value in values):
        raise EvaluationError("операнды выражения должны быть числами")


def evaluate_config(source: str) -> dict:
    """Разобрать конфигурацию и вычислить все её значения."""
    tree = parse_config(source)
    try:
        return ConfigEvaluator().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, EvaluationError):
            raise error.orig_exc from error
        raise
