"""Интеграционные тесты командной строки и примеров."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    """Запустить CLI как отдельный процесс."""
    command = [sys.executable, '-m', 'src.main', *map(str, args)]
    return subprocess.run(command, cwd=ROOT, capture_output=True,
                          encoding='utf-8', env=cli_environment())


def cli_environment():
    """Зафиксировать UTF-8 для тестового дочернего процесса."""
    return dict(os.environ, PYTHONIOENCODING='utf-8')


class CliTests(unittest.TestCase):
    """Проверки stdout, stderr, кодов завершения и файлов."""

    def test_examples(self):
        """Три предметные области дают ожидаемую конфигурацию."""
        expected = {
            'web': {'server': {'host': 'localhost', 'port': 8080,
                               'limits': {'workers': 4, 'timeout': 30}},
                    'environment': 'development'},
            'climate': {'station': 'Север', 'sensor': {'interval': 60,
                        'calibration': 2, 'minTemp': -15, 'offset': 0},
                        'units': 'Celsius'},
            'library': {'library': 'Центральная библиотека',
                        'reader': {'category': 'student', 'policy': {
                            'days': 21, 'maxBooks': 5}},
                        'notice': 'Скидка 10%', 'extra': {}},
        }
        for name, result in expected.items():
            with self.subTest(name=name):
                proc = run_cli('-i', ROOT / 'examples' / f'{name}.cfg')
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(proc.stderr, '')
                self.assertEqual(yaml.safe_load(proc.stdout), result)

    def test_syntax_error(self):
        """Неверный синтаксис не загрязняет stdout."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'bad.cfg'
            path.write_text('begin x = 1; end', encoding='utf-8')
            proc = run_cli('--input', path)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, '')
        self.assertIn('Синтаксическая ошибка', proc.stderr)

    def test_semantic_error(self):
        """Неизвестная константа диагностируется через stderr."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'bad.cfg'
            path.write_text('#{missing}', encoding='utf-8')
            proc = run_cli('-i', path)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, '')
        self.assertIn('Неизвестная константа', proc.stderr)

    def test_missing_file(self):
        """Отсутствующий файл диагностируется без traceback."""
        with tempfile.TemporaryDirectory() as folder:
            proc = run_cli('-i', Path(folder) / 'missing.cfg')
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, '')
        self.assertIn('Ошибка', proc.stderr)
        self.assertNotIn('Traceback', proc.stderr)

    def test_missing_option(self):
        """Путь к файлу обязателен."""
        proc = run_cli()
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, '')
        self.assertIn('--input', proc.stderr)

    def test_invalid_encoding(self):
        """Невалидный UTF-8 диагностируется."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'bad.cfg'
            path.write_bytes(b'\xff')
            proc = run_cli('-i', path)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, '')
        self.assertIn('Ошибка', proc.stderr)

    def test_bom(self):
        """UTF-8 BOM и путь с пробелами поддерживаются."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'my config.cfg'
            path.write_text('42', encoding='utf-8-sig')
            proc = run_cli('-i', path)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(yaml.safe_load(proc.stdout), 42)

    def test_utf8_output(self):
        """Вывод UTF-8 не зависит от системной кодировки."""
        command = [sys.executable, '-m', 'src.main', '-i',
                   str(ROOT / 'examples' / 'library.cfg')]
        env = dict(os.environ, PYTHONIOENCODING='ascii')
        proc = subprocess.run(command, cwd=ROOT, capture_output=True,
                              env=env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('Центральная', proc.stdout.decode('utf-8'))
