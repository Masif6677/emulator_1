"""Модульные тесты для эмулятора оболочки ОС (Вариант 18)."""

import unittest

from src.commands import build_commands
from src.vfs import VirtualFileSystem, VFSNode


class TestVFSEmulator(unittest.TestCase):
    """Проверяет работу VFS и команд эмулятора."""

    def setUp(self) -> None:
        """Создает тестовую VFS в памяти."""
        self.vfs = VirtualFileSystem("test_vfs")
        self.vfs.root.children["a.txt"] = VFSNode(
            name="a.txt",
            is_dir=False,
            content=b"hello\nworld\n",
        )
        sub = VFSNode(name="sub", is_dir=True)
        self.vfs.root.children["sub"] = sub
        self.cmds = build_commands(self.vfs)

    def test_ls_and_cd(self) -> None:
        """Проверяет команды ls и cd."""
        self.assertEqual(self.cmds["ls"]([]), "a.txt  sub")
        self.cmds["cd"](["sub"])
        self.assertEqual(self.vfs.cwd, "/sub")

    def test_head_and_rev(self) -> None:
        """Проверяет команды head и rev."""
        self.assertEqual(self.cmds["head"](["-n", "1", "a.txt"]), "hello")
        self.assertEqual(self.cmds["rev"](["a.txt"]), "olleh\ndlrow")

    def test_cp_and_rm(self) -> None:
        """Проверяет команды cp и rm в памяти."""
        self.cmds["cp"](["a.txt", "b.txt"])
        self.assertIn("b.txt", self.vfs.root.children)
        self.cmds["rm"](["b.txt"])
        self.assertNotIn("b.txt", self.vfs.root.children)


if __name__ == "__main__":
    unittest.main()
