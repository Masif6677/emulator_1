"""Реализация команд эмулятора оболочки."""

from typing import Callable, Dict, List

from src.vfs import VFSError, VirtualFileSystem

NO_ARGS = 0
ONE_ARG = 1


def _cmd_ls(vfs: VirtualFileSystem, args: List[str]) -> str:
    """Заглушка команды ls (будет реализована на Этапе 4)."""
    return f"ls {' '.join(args)}".strip()


def _cmd_cd(vfs: VirtualFileSystem, args: List[str]) -> str:
    """Заглушка команды cd (будет реализована на Этапе 4)."""
    return f"cd {' '.join(args)}".strip()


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
        "vfs-save": lambda args: _cmd_vfs_save(vfs, args),
    }
