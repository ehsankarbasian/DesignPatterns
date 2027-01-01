"""
Memento pseudocode from Dive Into Design Patterns (pp. 329-332):
a text editor whose snapshots are taken/restored by Command objects.

The Snapshot class declares no public fields, getters, or setters,
so no object can alter its contents. Each snapshot is linked to
the editor that created it and restores that editor via its setters.
"""

from __future__ import annotations


# Dive into Design Patterns (pages 330, 331)

class Editor:
    """
    The originator: holds the state that may change over time.

    Defines a method for saving its state inside a memento
    (create_snapshot) and setters for restoring the state from it.
    """

    def __init__(self) -> None:
        self._text = ""
        self._cur_x = 0
        self._cur_y = 0
        self._selection_width = 0

    @property
    def text(self) -> str:
        return self._text

    @property
    def cur_x(self) -> int:
        return self._cur_x

    @property
    def cur_y(self) -> int:
        return self._cur_y

    @property
    def selection_width(self) -> int:
        return self._selection_width

    def set_text(self, text: str) -> None:
        self._text = text

    def set_cursor(self, x: int, y: int) -> None:
        self._cur_x = x
        self._cur_y = y

    def set_selection_width(self, width: int) -> None:
        self._selection_width = width

    def create_snapshot(self) -> "Snapshot":
        # Memento is an immutable object; that's why the originator
        # passes its state to the memento's constructor parameters.
        return Snapshot(self, self._text, self._cur_x, self._cur_y,
                        self._selection_width)


class Snapshot:
    """
    The memento class stores the past state of the editor.

    No public fields, getters, or setters are declared here, so
    nothing outside can reach in and change the stored state.
    """

    def __init__(self, editor: Editor, text: str, cur_x: int, cur_y: int,
                 selection_width: int) -> None:
        self._editor = editor
        self._text = text
        self._cur_x = cur_x
        self._cur_y = cur_y
        self._selection_width = selection_width

    def restore(self) -> None:
        # At some point, a previous state of the editor can be
        # restored using a memento object.
        self._editor.set_text(self._text)
        self._editor.set_cursor(self._cur_x, self._cur_y)
        self._editor.set_selection_width(self._selection_width)


class Command:
    """
    A command object can act as a caretaker.

    It gets a memento just before it changes the originator's
    state; when undo is requested, it restores the originator's
    state from the memento.
    """

    def __init__(self, editor: Editor) -> None:
        self._editor = editor
        self._backup: Snapshot | None = None

    def make_backup(self) -> None:
        self._backup = self._editor.create_snapshot()

    def undo(self) -> None:
        if self._backup is not None:
            self._backup.restore()


class TypeTextCommand(Command):
    """Example concrete command: types text, after backing up."""

    def __init__(self, editor: Editor, text: str) -> None:
        super().__init__(editor)
        self._text = text

    def execute(self) -> None:
        # The command fetches the editor's memento before the
        # execution of an operation related to the command.
        self.make_backup()
        self._editor.set_text(self._editor.text + self._text)


if __name__ == "__main__":
    editor = Editor()
    command_history: list[TypeTextCommand] = []

    first = TypeTextCommand(editor, "Hello")
    first.execute()
    command_history.append(first)
    print(editor.text)  # Hello

    second = TypeTextCommand(editor, ", Ehsan!")
    second.execute()
    command_history.append(second)
    print(editor.text)  # Hello, Ehsan!

    # When the user attempts to undo the most recent command, the
    # editor can use the memento stored in that command to revert
    # itself to the previous state.
    command_history[-1].undo()
    print(editor.text)  # Hello

    command_history[-2].undo()
    print(editor.text)  # (empty)
