from abc import ABC, abstractmethod


class Editor:
    def __init__(self):
        self.text: str = ""
        self.selection_start: int = 0
        self.selection_end: int = 0

    def get_selection(self) -> str:
        return self.text[self.selection_start:self.selection_end]

    def delete_selection(self) -> str:
        text_to_delete = self.get_selection()
        self.text = self.text[:self.selection_start] + self.text[self.selection_end:]
        self.selection_end = self.selection_start
        return text_to_delete

    def replace_selection(self, text: str) -> None:
        self.text = self.text[:self.selection_start] + text + self.text[self.selection_end:]
        self.selection_start = self.selection_start + len(text)
        self.selection_end = self.selection_start


class Application:
    def __init__(self):
        self.editors: list[Editor] = []
        self.active_editor: Editor | None = None
        self.clipboard: str = ""
        self.history: CommandHistory = CommandHistory()

    def create_ui(self) -> None:
        print("Creating UI...")

    def execute_command(self, command: "Command") -> None:
        command.execute()
        self.history.push(command)

    def undo(self) -> None:
        if not self.history.is_empty():
            command = self.history.pop()
            command.undo()


class CommandHistory:
    def __init__(self):
        self.history: list[Command] = []

    def push(self, command: "Command") -> None:
        self.history.append(command)

    def pop(self) -> "Command":
        return self.history.pop()

    def is_empty(self) -> bool:
        return len(self.history) == 0


class Command(ABC):
    def __init__(self, app: Application, editor: Editor):
        self.app: Application = app
        self.editor: Editor = editor
        self.backup: str = ""

    def save_backup(self) -> None:
        self.backup = self.editor.text

    def undo(self) -> None:
        self.editor.text = self.backup

    @abstractmethod
    def execute(self) -> None:
        pass


class CopyCommand(Command):
    def execute(self) -> None:
        if self.editor.get_selection():
            self.app.clipboard = self.editor.get_selection()
            print(f"Copied: {self.app.clipboard}")


class CutCommand(Command):
    def execute(self) -> None:
        if self.editor.get_selection():
            self.save_backup()
            self.app.clipboard = self.editor.get_selection()
            print(f"Cut: {self.app.clipboard}")


class PasteCommand(Command):
    def execute(self) -> None:
        if self.app.clipboard:
            self.save_backup()
            self.editor.replace_selection(self.app.clipboard)
            print(f"Pasted: {self.app.clipboard}")


class CopyPasteCommand(Command):
    def execute(self) -> None:
        copy = CopyCommand(self.app, self.editor)
        paste = PasteCommand(self.app, self.editor)
        if self.app.clipboard:
            copy.execute()
            paste.execute()
            print(f"Copied, pasted: {self.app.clipboard}")


class UndoCommand(Command):
    def execute(self) -> None:
        self.app.undo()
        print("Undone")


class InsertTextCommand(Command):
    def __init__(self, app: Application, editor: Editor, text: str):
        super().__init__(app, editor)
        self.text_to_insert: str = text

    def execute(self) -> None:
        self.save_backup()
        self.editor.replace_selection(self.text_to_insert)
        print(f"Inserted: {self.text_to_insert}")


def main():
    app = Application()
    editor = Editor()
    app.active_editor = editor
    app.create_ui()

    editor.text = "Hello World"
    editor.selection_start = 0
    editor.selection_end = 5

    print(f"Original text: {editor.text}")
    print(f"Selected text: {editor.get_selection()}")

    copy_cmd = CopyCommand(app, editor)
    app.execute_command(copy_cmd)

    undo_cmd = UndoCommand(app, editor)
    app.execute_command(undo_cmd)

if __name__ == "__main__":
    main()
