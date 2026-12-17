"""Виртуальная файловая система (VFS) в оперативной памяти."""

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

ROOT_PATH = "/"
MIN_PATH_PARTS = 1


@dataclass
class VFSNode:
    """Узел виртуальной файловой системы (файл или директория)."""

    name: str
    is_dir: bool
    content: bytes = b""
    children: Dict[str, "VFSNode"] = field(default_factory=dict)


class VFSError(Exception):
    """Исключение для ошибок работы с VFS."""


class VirtualFileSystem:
    """Хранит дерево файлов и директорий в памяти."""

    def __init__(self, name: str = "default_vfs") -> None:
        """Инициализирует пустую VFS с корневой директорией."""
        self.name = name
        self.root = VFSNode(name=ROOT_PATH, is_dir=True)
        self.cwd = ROOT_PATH

    def load_from_directory(self, path: str) -> None:
        """Загружает дерево файлов с диска в память."""
        if not os.path.exists(path):
            raise VFSError(f"Путь VFS не найден: '{path}'")
        if not os.path.isdir(path):
            raise VFSError(f"Указанный путь не является директорией: '{path}'")
        self.name = os.path.basename(os.path.normpath(path))
        self.root = VFSNode(name=ROOT_PATH, is_dir=True)
        self.cwd = ROOT_PATH
        self._load_recursive(path, self.root)

    def _load_recursive(self, fs_path: str, parent: VFSNode) -> None:
        """Рекурсивно считывает содержимое директории в память."""
        for entry in sorted(os.listdir(fs_path)):
            full_path = os.path.join(fs_path, entry)
            if os.path.isdir(full_path):
                node = VFSNode(name=entry, is_dir=True)
                parent.children[entry] = node
                self._load_recursive(full_path, node)
            elif os.path.isfile(full_path):
                with open(full_path, "rb") as file_obj:
                    data = file_obj.read()
                parent.children[entry] = VFSNode(
                    name=entry,
                    is_dir=False,
                    content=data,
                )

    def save_to_directory(self, target_path: str) -> None:
        """Сохраняет текущее состояние VFS из памяти в директорию на диске."""
        if os.path.exists(target_path) and not os.path.isdir(target_path):
            raise VFSError(f"Цель не является директорией: '{target_path}'")
        os.makedirs(target_path, exist_ok=True)
        self._save_recursive(self.root, target_path)

    def _save_recursive(self, node: VFSNode, fs_path: str) -> None:
        """Рекурсивно записывает узлы VFS на диск."""
        for name, child in node.children.items():
            child_path = os.path.join(fs_path, name)
            if child.is_dir:
                os.makedirs(child_path, exist_ok=True)
                self._save_recursive(child, child_path)
            else:
                with open(child_path, "wb") as file_obj:
                    file_obj.write(child.content)

    def normalize_path(self, path: str) -> str:
        """Преобразует относительный или абсолютный путь в нормализованный."""
        combined = (
            path if path.startswith(ROOT_PATH) else f"{self.cwd}/{path}"
        )
        parts: List[str] = []
        for part in combined.split(ROOT_PATH):
            if not part or part == ".":
                continue
            if part == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        return ROOT_PATH + ROOT_PATH.join(parts)

    def get_node(self, path: str) -> Optional[VFSNode]:
        """Возвращает узел по пути или None, если узел не найден."""
        normalized = self.normalize_path(path)
        if normalized == ROOT_PATH:
            return self.root
        current = self.root
        for part in normalized.strip(ROOT_PATH).split(ROOT_PATH):
            if not current.is_dir or part not in current.children:
                return None
            current = current.children[part]
        return current

    def split_parent(self, path: str) -> tuple[Optional[VFSNode], str]:
        """Возвращает родительский узел и имя конечного элемента."""
        normalized = self.normalize_path(path)
        if normalized == ROOT_PATH:
            return None, ROOT_PATH
        parts = normalized.strip(ROOT_PATH).split(ROOT_PATH)
        name = parts[-MIN_PATH_PARTS]
        parent_path = ROOT_PATH + ROOT_PATH.join(parts[:-MIN_PATH_PARTS])
        parent = self.get_node(parent_path)
        return parent, name
