"""
Memento example: implementation with even stricter encapsulation.

Both the originator and the memento have interfaces. The memento
holds a link to the originator that produced it and restores the
state itself, so the caretaker stays independent of the originator
and can never reach the stored state.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime


# Dive into Design Patterns (pages 328, 329)

class OriginatorInterface(ABC):
    """Originator interface: only knows how to save a snapshot."""

    @abstractmethod
    def save(self) -> "MementoInterface":
        pass


class MementoInterface(ABC):
    """Memento interface: only knows how to restore its originator."""

    @abstractmethod
    def restore(self) -> None:
        pass


class ConcreteMemento(MementoInterface):
    """
    Snapshot linked to the originator that produced it.

    Keeps private copies of the originator and its state; restoring
    is its own job, so it calls the originator's setter directly.
    """

    def __init__(self, originator: "Editor", text: str, cursor: int) -> None:
        self._originator = originator
        self._text = text
        self._cursor = cursor
        self._date = str(datetime.now())[:19]

    def restore(self) -> None:
        self._originator.set_state(self._text, self._cursor)

    def get_name(self) -> str:
        return f"{self._date} / ({self._text[:9]}...)"


class Editor(OriginatorInterface):
    """
    Concrete originator: owns the state behind private fields and
    exposes only save() and set_state() to its own memento.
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
        # Pass `self` along: the memento stays linked to this editor.
        return ConcreteMemento(self, self._text, self._cursor)

    def set_state(self, text: str, cursor: int) -> None:
        # The setter only the memento is meant to call on restore.
        self._text = text
        self._cursor = cursor


class Caretaker:
    """
    Keeps the history through the Memento interface only.

    It never sees the editor: backup asks the originator for a
    memento, and undo/redo simply call restore() on one.
    """

    def __init__(self) -> None:
        self._history: list[MementoInterface] = []
        self._index = -1

    def backup(self, originator: OriginatorInterface) -> None:
        # Drop any redo branch, then save the current state.
        del self._history[self._index + 1:]
        self._history.append(originator.save())
        self._index += 1

    def undo(self) -> None:
        if self._index <= 0:
            print("Nothing to undo.")
            return
        self._index -= 1
        memento = self._history[self._index]
        print(f"Restoring: {memento.get_name()}")
        memento.restore()

    def redo(self) -> None:
        if self._index >= len(self._history) - 1:
            print("Nothing to redo.")
            return
        self._index += 1
        memento = self._history[self._index]
        print(f"Restoring: {memento.get_name()}")
        memento.restore()


if __name__ == "__main__":
    editor = Editor()
    caretaker = Caretaker()

    editor.write("Hello")
    caretaker.backup(editor)
    editor.write(", Ehsan")
    caretaker.backup(editor)
    editor.write("!")
    caretaker.backup(editor)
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
    caretaker.backup(editor)
    print(editor.text)  # Hello world

    caretaker.redo()  # Nothing to redo.
