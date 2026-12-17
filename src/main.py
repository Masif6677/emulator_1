"""Консольный эмулятор оболочки ОС (Вариант 18)."""

import sys
from typing import Callable, Dict, List

DEFAULT_VFS_NAME = "default_vfs"
EXIT_SUCCESS = 0


def parse_input(raw_line: str) -> List[str]:
    """Разделяет введенную строку на команду и аргументы по пробелам."""
    stripped = raw_line.strip()
    if not stripped:
        return []
    return stripped.split()


def cmd_ls(args: List[str]) -> str:
    """Заглушка команды ls."""
    return f"ls {' '.join(args)}".strip()


def cmd_cd(args: List[str]) -> str:
    """Заглушка команды cd."""
    return f"cd {' '.join(args)}".strip()


def build_commands() -> Dict[str, Callable[[List[str]], str]]:
    """Формирует словарь доступных команд эмулятора."""
    return {
        "ls": cmd_ls,
        "cd": cmd_cd,
    }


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
    print(handler(args))
    return True


def run_repl(vfs_name: str = DEFAULT_VFS_NAME) -> None:
    """Запускает интерактивный цикл REPL."""
    commands = build_commands()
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


def main() -> int:
    """Точка входа в приложение."""
    run_repl()
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
