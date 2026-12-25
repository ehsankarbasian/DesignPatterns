from __future__ import annotations
from abc import ABC, abstractmethod


# Receiver: owns the real text and selection state.
class Editor:

    def __init__(self, text=""):
        self.text = text
        self._selection_start = 0
        self._selection_end = 0

    @property
    def selection(self):
        return self._selection_start, self._selection_end

    def select(self, start, end):
        self._selection_start = max(0, min(start, len(self.text)))
        self._selection_end = max(self._selection_start, min(end, len(self.text)))

    def get_selection(self):
        return self.text[self._selection_start:self._selection_end]

    def delete_selection(self):
        deleted = self.get_selection()
        self.text = self.text[:self._selection_start] + self.text[self._selection_end:]
        self._selection_end = self._selection_start
        return deleted

    def replace_selection(self, text):
        self.text = self.text[:self._selection_start] + text + self.text[self._selection_end:]
        cursor = self._selection_start + len(text)
        self._selection_start = self._selection_end = cursor


# Command: execute() returns True only when the change is undoable.
class CommandInterface(ABC):

    def __init__(self, app, editor):
        self._app = app
        self._editor = editor
        self._backup = editor.text
        self._backup_selection = editor.selection

    def save_backup(self):
        self._backup = self._editor.text
        self._backup_selection = self._editor.selection

    def undo(self):
        self._editor.text = self._backup
        self._editor.select(*self._backup_selection)

    @abstractmethod
    def execute(self):
        pass


class CopyCommand(CommandInterface):

    def execute(self):
        # Copy does not change the editor, so it must not enter history.
        self._app.clipboard = self._editor.get_selection()
        return False


class CutCommand(CommandInterface):

    def execute(self):
        self.save_backup()
        self._app.clipboard = self._editor.delete_selection()
        return True


class PasteCommand(CommandInterface):

    def execute(self):
        self.save_backup()
        self._editor.replace_selection(self._app.clipboard)
        return True


class UndoCommand(CommandInterface):

    def execute(self):
        self._app.undo()
        return False


class RedoCommand(CommandInterface):

    def execute(self):
        self._app.redo()
        return False


class CommandHistory:

    def __init__(self):
        self._history = []

    def push(self, command):
        self._history.append(command)

    def pop(self):
        return self._history.pop() if self._history else None

    def clear(self):
        self._history.clear()


# Invoker: runs commands, records undoable ones, clears redo on any new command.
class Application:

    def __init__(self):
        self.clipboard = ""
        self.editors = []
        self.active_editor = None
        self.history = CommandHistory()
        self._redo_history = CommandHistory()

    def execute_command(self, command):
        result = command.execute()
        if result:
            self.history.push(command)
            self._redo_history.clear()
        return result

    def undo(self):
        command = self.history.pop()
        if command is not None:
            command.undo()
            self._redo_history.push(command)

    def redo(self):
        command = self._redo_history.pop()
        if command is not None:
            command.execute()
            self.history.push(command)


if __name__ == "__main__":
    app = Application()
    editor = Editor("Hello Command Pattern")
    app.editors.append(editor)
    app.active_editor = editor

    def show(label):
        print(f"{label:<22} text={editor.text!r} clipboard={app.clipboard!r}")

    show("initial")

    editor.select(6, 13)  # "Command"
    app.execute_command(CopyCommand(app, editor))
    show("after copy")

    app.execute_command(CutCommand(app, editor))
    show("after cut")

    editor.select(6, 6)  # empty selection: cursor after "Hello "
    app.execute_command(PasteCommand(app, editor))
    show("after paste")

    app.execute_command(UndoCommand(app, editor))
    show("after undo paste")

    app.execute_command(RedoCommand(app, editor))
    show("after redo paste")

    app.execute_command(UndoCommand(app, editor))
    app.execute_command(UndoCommand(app, editor))
    show("after undo x2")
