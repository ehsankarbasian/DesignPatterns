"""
Memento example: implementation based on nested classes.

The Memento class is nested inside the Originator, so the snapshot
is opaque to everyone except the Originator itself.
"""

from __future__ import annotations


# Dive into Design Patterns (pages 326, 327)

class Editor:
    """
    Originator: owns the state and knows how to snapshot/restore it.
    """

    class _Memento:
        """Opaque snapshot of the editor state (nested class)."""

        def __init__(self, text: str, cursor: int) -> None:
            self._text = text
            self._cursor = cursor

    def __init__(self) -> None:
        self._text = ""
        self._cursor = 0

    @property
    def text(self) -> str:
        return self._text

    def write(self, words: str) -> None:
        self._text += words
        self._cursor = len(self._text)

    def create_memento(self) -> Editor._Memento:
        # Only the Originator can create a Memento of its own state.
        return Editor._Memento(self._text, self._cursor)

    def restore(self, memento: Editor._Memento) -> None:
        # Only the Originator reads the snapshot back.
        self._text = memento._text
        self._cursor = memento._cursor


class Caretaker:
    """
    Keeps the history of mementos, and decides which one to restore.

    It never inspects a memento's content: it only stores it,
    picks one, and hands it back to the Originator.
    """

    def __init__(self, editor: Editor) -> None:
        self._editor = editor
        self._history: list[Editor._Memento] = []
        self._index = -1

    def backup(self) -> None:
        # Drop any redo branch, then save the current state.
        del self._history[self._index + 1:]
        self._history.append(self._editor.create_memento())
        self._index += 1

    def undo(self) -> None:
        if self._index <= 0:
            print("Nothing to undo.")
            return
        self._index -= 1
        self._editor.restore(self._history[self._index])

    def redo(self) -> None:
        if self._index >= len(self._history) - 1:
            print("Nothing to redo.")
            return
        self._index += 1
        self._editor.restore(self._history[self._index])


if __name__ == "__main__":
    editor = Editor()
    caretaker = Caretaker(editor)

    editor.write("Hello")
    caretaker.backup()
    editor.write(", Ehsan")
    caretaker.backup()
    editor.write("!")
    caretaker.backup()
    print(editor.text)  # Hello, Ehsan!

    caretaker.undo()
    print(editor.text)  # Hello, Ehsan

    caretaker.undo()
    print(editor.text)  # Hello

    caretaker.redo()
    print(editor.text)  # Hello, Ehsan

    # Typing after an undo kills the redo branch.
    caretaker.undo()
    editor.write(" world")
    caretaker.backup()
    print(editor.text)  # Hello world

    caretaker.redo()  # Nothing to redo.
