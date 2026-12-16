"""Вычисление констант и преобразование дерева в YAML."""

from copy import deepcopy

import yaml
from lark import Transformer, v_args
from lark.exceptions import VisitError

from src.parser import ConfigError, parse


def insert_unique(mapping, name, value):
    """Записать имя, не допуская повторного объявления."""
    if name in mapping:
        raise ConfigError(f"Повторное имя '{name}', строка {name.line}")
    mapping[str(name)] = value


@v_args(inline=True)
class Evaluator(Transformer):
    """Преобразовать дерево Lark в числа, строки и словари."""

    def __init__(self):
        """Создать независимую таблицу констант."""
        super().__init__()
        self.constants = {}

    def number(self, token):
        """Преобразовать десятичную запись в целое число."""
        return int(token)

    def string(self, token):
        """Удалить префикс и ограничивающие кавычки."""
        return str(token)[2:-1]

    def reference(self, name):
        """Подставить значение ранее объявленной константы."""
        if name not in self.constants:
            raise ConfigError(f"Неизвестная константа '{name}', "
                              f"строка {name.line}")
        return deepcopy(self.constants[name])

    def declaration(self, name, value):
        """Сохранить вычисленную константу."""
        insert_unique(self.constants, name, value)

    def pair(self, name, value):
        """Сформировать пару ключ-значение словаря."""
        return name, value

    def dictionary(self, _begin, *children):
        """Собрать словарь, исключив завершающий токен end."""
        result = {}
        for name, value in children[:-1]:
            insert_unique(result, name, value)
        return result

    def start(self, *children):
        """Вернуть корневое значение, не выводя объявления."""
        return children[-1]


def evaluate(text):
    """Разобрать текст и вычислить все константные ссылки."""
    try:
        return Evaluator().transform(parse(text))
    except VisitError as exc:
        if isinstance(exc.orig_exc, (ConfigError, ValueError)):
            raise ConfigError(str(exc.orig_exc)) from exc
        raise


def translate(text):
    """Сериализовать вычисленную конфигурацию в безопасный YAML."""
    return yaml.safe_dump(evaluate(text), allow_unicode=True, sort_keys=False)
