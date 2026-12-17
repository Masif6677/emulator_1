"""Консольный эмулятор оболочки ОС (Вариант 18)."""

import argparse
import os
import sys
from typing import Callable, Dict, List, Optional

from src.commands import build_commands
from src.vfs import VFSError, VirtualFileSystem

COMMENT_PREFIX = "#"
EXIT_SUCCESS = 0
EXIT_ERROR = 1


def parse_input(raw_line: str) -> List[str]:
    """Разделяет введенную строку на команду и аргументы по пробелам."""
    stripped = raw_line.strip()
    if not stripped or stripped.startswith(COMMENT_PREFIX):
        return []
    return stripped.split()


def execute_line(
    raw_line: str,
    commands: Dict[str, Callable[[List[str]], str]],
) -> bool:
    """Выполняет одну строку ввода. Возвращает False для выхода."""
    tokens = parse_input(raw_line)
    if not tokens:
        return True
    command, args = tokens[0], tokens[1:]
    if command == "exit":
        return False
    handler = commands.get(command)
    if handler is None:
        print(f"Ошибка: неизвестная команда '{command}'")
        return True
    output = handler(args)
    if output is not None and output != "":
        print(output)
    return True


def run_script(
    script_path: str,
    vfs_name: str,
    commands: Dict[str, Callable[[List[str]], str]],
) -> bool:
    """Выполняет команды из стартового скрипта. Возвращает False при exit."""
    if not os.path.isfile(script_path):
        print(f"Ошибка: стартовый скрипт не найден: '{script_path}'")
        return True
    prompt = f"{vfs_name}$ "
    with open(script_path, "r", encoding="utf-8") as file_obj:
        for line in file_obj:
            clean = line.rstrip("\n")
            if not clean.strip() or clean.strip().startswith(COMMENT_PREFIX):
                continue
            print(f"{prompt}{clean}")
            if not execute_line(clean, commands):
                return False
    return True


def run_repl(
    vfs_name: str,
    commands: Dict[str, Callable[[List[str]], str]],
) -> None:
    """Запускает интерактивный цикл REPL."""
    prompt = f"{vfs_name}$ "
    while True:
        try:
            line = input(prompt)
        except EOFError:
            print()
            break
        except KeyboardInterrupt:
            print()
            continue
        if not execute_line(line, commands):
            break


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Эмулятор оболочки ОС.")
    parser.add_argument("--vfs", default=None, help="Путь к директории VFS.")
    parser.add_argument(
        "--script",
        default=None,
        help="Путь к стартовому скрипту.",
    )
    return parser.parse_args(argv)


def print_config(vfs_path: Optional[str], script_path: Optional[str]) -> None:
    """Выводит отладочную информацию о параметрах запуска."""
    print(f"[CONFIG] vfs_path={vfs_path}")
    print(f"[CONFIG] script_path={script_path}")


def main(argv: Optional[List[str]] = None) -> int:
    """Точка входа в приложение."""
    args = parse_args(argv)
    print_config(args.vfs, args.script)
    vfs = VirtualFileSystem()
    if args.vfs:
        try:
            vfs.load_from_directory(args.vfs)
        except VFSError as err:
            print(f"Ошибка загрузки VFS: {err}")
            return EXIT_ERROR
    commands = build_commands(vfs)
    if args.script:
        if not run_script(args.script, vfs.name, commands):
            return EXIT_SUCCESS
    run_repl(vfs.name, commands)
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
