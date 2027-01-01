"""
Memento example: implementation based on an intermediate interface.

For languages without nested classes: the caretaker only sees
metadata through the interface, while the originator works with
the concrete memento directly.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime


# Dive into Design Patterns (pages 327, 328)

class MementoInterface(ABC):
    """Intermediary interface: exposes only the memento's metadata."""

    @abstractmethod
    def get_name(self) -> str:
        pass

    @abstractmethod
    def get_date(self) -> str:
        pass


class ConcreteMemento(MementoInterface):
    """
    Snapshot of the editor state, with public members.

    Declared public because the originator is not nested inside it
    and must be able to read the snapshot directly.
    """

    def __init__(self, text: str, cursor: int) -> None:
        self.text = text
        self.cursor = cursor
        self._date = str(datetime.now())[:19]

    def get_name(self) -> str:
        return f"{self._date} / ({self.text[:9]}...)"

    def get_date(self) -> str:
        return self._date


class Editor:
    """
    Originator: owns the state and knows how to snapshot/restore it.
    Works with ConcreteMemento directly, through the public members.
    """

    def __init__(self) -> None:
        self._text = ""
        self._cursor = 0

    @property
    def text(self) -> str:
        return self._text

    def write(self, words: str) -> None:
        self._text += words
        self._cursor = len(self._text)

    def save(self) -> MementoInterface:
        # The caretaker will only ever see this returned as the interface.
        return ConcreteMemento(self._text, self._cursor)

    def restore(self, memento: MementoInterface) -> None:
        # Cast back to the concrete class to read the snapshot fields.
        if not isinstance(memento, ConcreteMemento):
            raise TypeError("Expected a ConcreteMemento.")
        self._text = memento.text
        self._cursor = memento.cursor


class Caretaker:
    """
    Keeps the history of mementos through the interface only.

    It never inspects the snapshot content: it only stores a
    memento, picks one by position, and hands it back.
    """

    def __init__(self, editor: Editor) -> None:
        self._editor = editor
        self._history: list[MementoInterface] = []
        self._index = -1

    def backup(self) -> None:
        # Drop any redo branch, then save the current state.
        del self._history[self._index + 1:]
        self._history.append(self._editor.save())
        self._index += 1

    def undo(self) -> None:
        if self._index <= 0:
            print("Nothing to undo.")
            return
        self._index -= 1
        memento = self._history[self._index]
        print(f"Restoring: {memento.get_name()}")
        self._editor.restore(memento)

    def redo(self) -> None:
        if self._index >= len(self._history) - 1:
            print("Nothing to redo.")
            return
        self._index += 1
        memento = self._history[self._index]
        print(f"Restoring: {memento.get_name()}")
        self._editor.restore(memento)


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
