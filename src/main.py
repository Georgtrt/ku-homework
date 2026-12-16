"""Командная строка: входной файл -> YAML в stdout."""

import argparse
import sys
from pathlib import Path

from src.parser import ConfigError
from src.translator import translate

EXIT_OK = 0
EXIT_ERROR = 1


def make_parser():
    """Описать обязательный путь к входному файлу."""
    parser = argparse.ArgumentParser(description="Config language -> YAML")
    parser.add_argument('-i', '--input', required=True, type=Path,
                        help='Input UTF-8 configuration file')
    return parser


def main(argv=None):
    """Прочитать файл, вывести YAML или диагностику в stderr."""
    args = make_parser().parse_args(argv)
    try:
        text = args.input.read_text(encoding='utf-8-sig')
        output = translate(text)
    except (OSError, UnicodeError, ConfigError, RecursionError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    sys.stdout.write(output)
    return EXIT_OK


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    sys.exit(main())
