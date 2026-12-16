"""Проверки грамматики варианта 8."""

import unittest

from src.parser import ConfigError, parse


class ParserTests(unittest.TestCase):
    """Проверки допустимого и недопустимого синтаксиса."""

    def test_valid(self):
        """Грамматика поддерживает все конструкции."""
        samples = [
            '0', '+0', '-0', '42', '-42', '+42', '@"строка"',
            '@""', 'begin end', 'begin x := begin y := 2; end; end',
            'A1 := 9; #{A1}', '% comment\n1',
            'begin end := 1; begin := 2; end', 'beginning := 1; #{beginning}',
        ]
        for source in samples:
            with self.subTest(source=source):
                self.assertEqual(parse(source).data, 'start')

    def test_invalid(self):
        """Ошибочные конструкции не принимаются."""
        samples = [
            '', '01', '-01', '+01', '1.2', '1e2', '0xFF', '"x"',
            '@"x', 'begin x := 1 end', 'begin x := 1;', 'beginning',
            'begin _x := 1; end', 'begin 1x := 1; end', 'a_b := 1; 0',
            'begin x = 1; end', '#{x', '#{x + 1}', '[]', '1 2',
            'begin x := 1; end garbage', '1;', 'a := 1;', 'begin endx',
        ]
        for source in samples:
            with self.subTest(source=source):
                with self.assertRaises(ConfigError):
                    parse(source)

    def test_error_position(self):
        """Сообщение содержит строку, столбец и контекст."""
        with self.assertRaisesRegex(ConfigError, 'строка 2, столбец'):
            parse('begin\nx = 1;\nend')
