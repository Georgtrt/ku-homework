"""Синтаксический анализ с использованием Lark (LALR)."""

from pathlib import Path

from lark import Lark, UnexpectedInput


class ConfigError(ValueError):
    """Ошибка исходного конфигурационного текста."""


GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark(GRAMMAR.read_text(encoding="utf-8"), parser="lalr")


def parse(text):
    """Построить дерево разбора или сообщить позицию ошибки."""
    try:
        return PARSER.parse(text)
    except UnexpectedInput as exc:
        context = exc.get_context(text).rstrip()
        message = f"Синтаксическая ошибка: строка {exc.line}, "
        message += f"столбец {exc.column}\n{context}"
        raise ConfigError(message) from exc
