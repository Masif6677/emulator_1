"""Реализация команд эмулятора оболочки."""

import os
from typing import Callable, Dict, List

from src.vfs import ROOT_PATH, VFSError, VirtualFileSystem

NO_ARGS = 0
ONE_ARG = 1
DEFAULT_HEAD_LINES = 10
FIRST_INDEX = 0
SECOND_INDEX = 1
TWO_ARGS = 2


def _read_text_file(vfs: VirtualFileSystem, path: str) -> str:
    """Читает текстовое содержимое файла из VFS."""
    node = vfs.get_node(path)
    if node is None:
        raise VFSError(f"Файл не найден: '{path}'")
    if node.is_dir:
        raise VFSError(f"'{path}' является директорией")
    return node.content.decode("utf-8", errors="replace")


def _cmd_ls(vfs: VirtualFileSystem, args: List[str]) -> str:
    """Выводит содержимое текущей или указанной директории."""
    target = args[FIRST_INDEX] if args else vfs.cwd
    node = vfs.get_node(target)
    if node is None:
        return f"ls: путь не найден: '{target}'"
    if not node.is_dir:
        return node.name
    return "  ".join(sorted(node.children.keys()))


def _cmd_cd(vfs: VirtualFileSystem, args: List[str]) -> str:
    """Изменяет текущую рабочую директорию в VFS."""
    target = args[FIRST_INDEX] if args else ROOT_PATH
    normalized = vfs.normalize_path(target)
    node = vfs.get_node(normalized)
    if node is None:
        return f"cd: директория не найдена: '{target}'"
    if not node.is_dir:
        return f"cd: не является директорией: '{target}'"
    vfs.cwd = normalized
    return ""


def _cmd_rev(vfs: VirtualFileSystem, args: List[str]) -> str:
    """Выводит строки файла в обратном порядке символов."""
    if not args:
        return "rev: укажите путь к файлу"
    try:
        text = _read_text_file(vfs, args[FIRST_INDEX])
    except VFSError as err:
        return f"rev: {err}"
    return "\n".join(line[::-1] for line in text.splitlines())


def _cmd_clear(_vfs: VirtualFileSystem, _args: List[str]) -> str:
    """Очищает экран терминала."""
    os.system("cls" if os.name == "nt" else "clear")
    return ""


def _parse_head_args(args: List[str]) -> tuple[int, str]:
    """Разбирает аргументы команды head (-n <число> <файл>)."""
    if len(args) >= 3 and args[FIRST_INDEX] == "-n":
        return int(args[SECOND_INDEX]), args[TWO_ARGS]
    return DEFAULT_HEAD_LINES, args[FIRST_INDEX]


def _cmd_head(vfs: VirtualFileSystem, args: List[str]) -> str:
    """Выводит первые N строк файла (по умолчанию 10)."""
    if not args:
        return "head: укажите путь к файлу"
    try:
        count, path = _parse_head_args(args)
        text = _read_text_file(vfs, path)
    except (ValueError, VFSError) as err:
        return f"head: {err}"
    return "\n".join(text.splitlines()[:count])


def _cmd_vfs_save(vfs: VirtualFileSystem, args: List[str]) -> str:
    """Сохраняет текущую VFS в указанную директорию на диске."""
    if len(args) != ONE_ARG:
        return "Ошибка: использование: vfs-save <путь>"
    target = args[NO_ARGS]
    try:
        vfs.save_to_directory(target)
    except VFSError as err:
        return f"Ошибка: {err}"
    return f"VFS сохранена в '{target}'"


def build_commands(
    vfs: VirtualFileSystem,
) -> Dict[str, Callable[[List[str]], str]]:
    """Возвращает словарь обработчиков команд, привязанных к VFS."""
    return {
        "ls": lambda args: _cmd_ls(vfs, args),
        "cd": lambda args: _cmd_cd(vfs, args),
        "rev": lambda args: _cmd_rev(vfs, args),
        "clear": lambda args: _cmd_clear(vfs, args),
        "head": lambda args: _cmd_head(vfs, args),
        "vfs-save": lambda args: _cmd_vfs_save(vfs, args),
    }
