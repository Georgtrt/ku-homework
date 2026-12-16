"""Проверки вычисления и сериализации."""

import unittest

import yaml

from src.parser import ConfigError
from src.translator import evaluate, translate


class TranslatorTests(unittest.TestCase):
    """Проверки значений, вложенности, констант и ошибок."""

    def test_numbers(self):
        """Числа со знаками и нули."""
        for source, expected in [('0', 0), ('-0', 0), ('+0', 0),
                                 ('+19', 19), ('-19', -19), ('19', 19)]:
            with self.subTest(source=source):
                self.assertEqual(evaluate(source), expected)

    def test_string(self):
        """Строка сохраняет пробелы, проценты и кириллицу."""
        self.assertEqual(evaluate('@"  Привет % #{x}  "'),
                         '  Привет % #{x}  ')

    def test_empty_string(self):
        """Пустая строка сохраняется."""
        self.assertEqual(evaluate('@""'), '')

    def test_comment(self):
        """Комментарий не влияет на результат."""
        self.assertEqual(evaluate('% first\n42 % last'), 42)

    def test_empty_dictionary(self):
        """Пустой словарь разрешён."""
        self.assertEqual(evaluate('begin end'), {})

    def test_nested_dictionary(self):
        """Словари допускают произвольную вложенность."""
        source = 'begin a := begin b := begin c := -3; end; end; end'
        self.assertEqual(evaluate(source), {'a': {'b': {'c': -3}}})

    def test_names(self):
        """Имена могут содержать цифры после буквы и регистр."""
        self.assertEqual(evaluate('begin A1 := 1; a1 := 2; end'),
                         {'A1': 1, 'a1': 2})

    def test_keyword_names(self):
        """Слова begin и end допустимы на месте имени."""
        self.assertEqual(evaluate('begin end := 1; begin := 2; end'),
                         {'end': 1, 'begin': 2})

    def test_constant_number(self):
        """Числовая константа подставляется в словарь."""
        self.assertEqual(evaluate('N := 9; begin x := #{N}; end'),
                         {'x': 9})

    def test_constant_string(self):
        """Строковая константа подставляется как строка."""
        self.assertEqual(evaluate('s := @"on"; #{s}'), 'on')

    def test_constant_dictionary(self):
        """Словарная константа копируется без YAML-алиасов."""
        source = 'D := begin x := 1; end; begin a := #{D}; b := #{D}; end'
        result = evaluate(source)
        self.assertEqual(result, {'a': {'x': 1}, 'b': {'x': 1}})
        self.assertIsNot(result['a'], result['b'])
        self.assertNotIn('&id', translate(source))

    def test_constant_chain(self):
        """Константы могут ссылаться на ранее объявленные."""
        self.assertEqual(evaluate('A := 3; B := #{A}; #{B}'), 3)

    def test_nested_reference(self):
        """Ссылка разрешается внутри вложенного словаря константы."""
        source = 'A := 5; B := begin x := #{A}; end; #{B}'
        self.assertEqual(evaluate(source), {'x': 5})

    def test_undefined(self):
        """Необъявленная константа вызывает ошибку."""
        with self.assertRaisesRegex(ConfigError, 'Неизвестная константа'):
            evaluate('#{X}')

    def test_forward_reference(self):
        """Ссылка вперёд не разрешается."""
        with self.assertRaises(ConfigError):
            evaluate('a := #{b}; b := 1; #{a}')

    def test_duplicate_constant(self):
        """Повторное объявление константы запрещено."""
        with self.assertRaisesRegex(ConfigError, 'Повторное имя'):
            evaluate('a := 1; a := 2; #{a}')

    def test_duplicate_key(self):
        """Дублирование ключа запрещено."""
        with self.assertRaisesRegex(ConfigError, 'Повторное имя'):
            evaluate('begin a := 1; a := 2; end')

    def test_independent_calls(self):
        """Константы не переходят между файлами."""
        evaluate('x := 1; #{x}')
        with self.assertRaises(ConfigError):
            evaluate('#{x}')

    def test_yaml_round_trip(self):
        """YAML сохраняет типы, Unicode и неоднозначные строки."""
        source = 'begin yes := @"true"; n := -4; s := @"текст: %"; end'
        self.assertEqual(yaml.safe_load(translate(source)), evaluate(source))

    def test_scalar_yaml(self):
        """Корень может быть строкой или числом."""
        self.assertEqual(yaml.safe_load(translate('@"123"')), '123')
        self.assertEqual(yaml.safe_load(translate('-1')), -1)
