from __future__ import annotations

"""
Command pattern — trade-offs (extends the book example, pp. 278-283)

Pros:
    - Decouples the sender (Invoker/UI) from the receiver: actions become
      standalone objects that can be queued, logged, scheduled, or replayed.
    - Undo/redo, macros, and transactional execution come almost for free
      once every action is a Command with execute()/undo().

Cons:
    - Memory (RAM):
        Every undoable command in this example keeps a full EditorState
        backup (text + selection), so retained memory grows with
        history size x document size. A production editor needs a bounded
        history or inverse-operation (diff) commands instead of snapshots.
    - Sensitive data:
        History, clipboard, and backups retain edited or deleted text in
        plaintext in RAM. Queuing, logging, or persisting commands can leak
        that text, so real systems need encryption at rest, redaction in
        logs, and history expiry/clearing on demand.

Command vs. Memento (undo + sensitive data):
    - Memento also stores full snapshots, so it is not cheaper in RAM by
      default; but a memento is opaque to its caretaker and can be stored
      encrypted, which makes sensitive data easier to protect.
    - Command encodes the operation itself, which enables queuing,
      macros, and redo branching; it only beats Memento on memory when
      it stores inverse operations instead of full state backups.
"""


from abc import ABC, abstractmethod
from dataclasses import dataclass, replace

# Example from: Dive into Design Patterns, Command pattern, pp. 278-283.
# Extensions beyond the book: CutCommand, Redo support, and a real Editor
# state (text + selection) instead of print-only operations.

# Data model: the mutable state held by the Receiver (not the State pattern).
# Keeping it as a dataclass makes the Receiver's data contract explicit:
# what it stores (text and selection) is separated from what it does.
@dataclass
class EditorState:
    text: str = ""
    selection_start: int = 0
    selection_end: int = 0


# Receiver: owns the real editing operations and their state.
# All commands delegate their actual work to this class.
class Editor:

    def __init__(self, text: str = "") -> None:
        self._state = EditorState(text=text)

    @property
    def text(self) -> str:
        return self._state.text

    @text.setter
    def text(self, value: str) -> None:
        self._state.text = value

    @property
    def selection(self) -> tuple[int, int]:
        return self._state.selection_start, self._state.selection_end

    @property
    def state(self) -> EditorState:
        return self._state

    def restore_state(self, state: EditorState) -> None:
        self._state = replace(state)

    def select(self, start: int, end: int) -> None:
        # Clamp into valid bounds; an empty range means a collapsed cursor.
        self._state.selection_start = max(0, min(start, len(self._state.text)))
        self._state.selection_end = max(
            self._state.selection_start, min(end, len(self._state.text))
        )

    def get_selection(self) -> str:
        return self._state.text[self._state.selection_start:self._state.selection_end]

    def delete_selection(self) -> str:
        deleted = self.get_selection()
        start = self._state.selection_start
        end = self._state.selection_end
        self._state.text = self._state.text[:start] + self._state.text[end:]
        self._state.selection_end = start
        return deleted

    def replace_selection(self, text: str) -> None:
        start = self._state.selection_start
        end = self._state.selection_end
        self._state.text = self._state.text[:start] + text + self._state.text[end:]
        # Collapse the selection to just after the inserted text.
        cursor = start + len(text)
        self._state.selection_start = cursor
        self._state.selection_end = cursor


# Command Interface: every concrete command must be executable.
# archived in history for undo; False means nothing to archive
# (read-only commands such as Copy, Undo, and Redo).
class CommandInterface(ABC):

    def __init__(self, app: "Application", editor: "Editor") -> None:
        self._app = app
        self._editor = editor
        # Backup the full state (text + selection) so undo restores both.
        self._backup: EditorState = replace(editor.state)

    def save_backup(self) -> None:
        self._backup = replace(self._editor.state)

    def undo(self) -> None:
        self._editor.restore_state(self._backup)

    @abstractmethod
    def execute(self) -> bool:
        # returns True when the command changed state and must be
        ...


# Concrete Command: copies the selection, changes nothing, never enters history.
class CopyCommand(CommandInterface):

    def execute(self) -> bool:
        self._app.clipboard = self._editor.get_selection()
        return False


# Concrete Command: backs up, moves the selection to the clipboard, deletes it.
class CutCommand(CommandInterface):

    def execute(self) -> bool:
        self.save_backup()
        self._app.clipboard = self._editor.delete_selection()
        return True


# Concrete Command: backs up, then inserts the clipboard at the selection.
class PasteCommand(CommandInterface):

    def execute(self) -> bool:
        self.save_backup()
        self._editor.replace_selection(self._app.clipboard)
        return True


# Concrete Command: delegates to the Invoker's undo, which pops history.
class UndoCommand(CommandInterface):

    def execute(self) -> bool:
        self._app.undo()
        return False


# Concrete Command: delegates to the Invoker's redo, which replays the
# most recently undone command. (Extension beyond the book.)
class RedoCommand(CommandInterface):

    def execute(self) -> bool:
        self._app.redo()
        return False


# History: a stack of executed commands. pop() returns None when empty
# instead of raising, so undo/redo on an empty history is a safe no-op.
class CommandHistory:

    def __init__(self) -> None:
        self._history: list[CommandInterface] = []

    def push(self, command: CommandInterface) -> None:
        self._history.append(command)

    def pop(self) -> CommandInterface | None:
        return self._history.pop() if self._history else None

    def clear(self) -> None:
        self._history.clear()


# Invoker: owns the clipboard, editors, and both history stacks.
# It knows only the Command interface, never the concrete classes.
# Any new undoable command clears the redo stack, because the undone
# branch of edits is no longer reachable (standard editor behavior).
class Application:

    def __init__(self) -> None:
        self.clipboard: str = ""
        self.editors: list[Editor] = []
        self.active_editor: Editor | None = None
        self.history: CommandHistory = CommandHistory()
        self._redo_history: CommandHistory = CommandHistory()

    def execute_command(self, command: CommandInterface) -> bool:

        need_to_save = command.execute()
        if need_to_save:
            self.history.push(command)
            self._redo_history.clear()

        return need_to_save

    def undo(self) -> None:
        command = self.history.pop()
        if command is not None:
            command.undo()
            self._redo_history.push(command)

    def redo(self) -> None:
        command = self._redo_history.pop()
        if command is not None:
            # Re-executing re-saves the current (undone) state as its new
            # backup, so a later undo returns to exactly this point.
            command.execute()
            self.history.push(command)


# Client: wires everything together and drives a full editing session
# through the Invoker, without touching concrete receivers directly.
# TODO: bind this logic to a real GUI (window, buttons, Ctrl+C/X/V/Z/Y
# shortcuts) later; the demo below only drives it from the console.
if __name__ == "__main__":
    
    app = Application()
    editor = Editor("Hello Command Pattern")
    app.editors.append(editor)
    app.active_editor = editor

    def show(label: str) -> None:
        print(f"{label:<22} text={editor.text!r} clipboard={app.clipboard!r}")

    show("initial")

    editor.select(6, 13)  # "Command"
    app.execute_command(CopyCommand(app, editor))
    show("after copy")

    app.execute_command(CutCommand(app, editor))
    show("after cut")

    editor.select(6, 6)  # collapsed cursor after "Hello "
    app.execute_command(PasteCommand(app, editor))
    show("after paste")

    app.execute_command(UndoCommand(app, editor))
    show("after undo paste")

    app.execute_command(RedoCommand(app, editor))
    show("after redo paste")

    app.execute_command(UndoCommand(app, editor))
    app.execute_command(UndoCommand(app, editor))
    show("after undo x2")
