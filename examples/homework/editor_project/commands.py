from examples.homework.editor_project.base import Command


class BoldCommand(Command):
    """Make selected text bold"""
    def execute(self):
        selected_text = self.receiver.get_selected_text()
        if selected_text:
            print(f"Bold {selected_text}")


class ItalicCommand(Command):
    """Make selected text italic"""
    def execute(self):
        selected_text = self.receiver.get_selected_text()
        if selected_text:
            print(f"Italic {selected_text}")


class CopyCommand(Command):
    """Copy selected text to clipboard"""

    def execute(self):
        selected_text = self.receiver.get_selected_text()
        if selected_text:
            self.receiver.set_clipboard(selected_text)
            print(f"Copied: '{selected_text}'")


class CutCommand(Command):
    """Cut selected text to clipboard"""

    def execute(self):
        selected_text = self.receiver.get_selected_text()
        if selected_text:
            self.save_backup()
            self.receiver.set_clipboard(selected_text)
            self.receiver.delete_selected_text()
            print(f"Cut: '{selected_text}'")


class PasteCommand(Command):
    """Paste text from clipboard"""

    def execute(self):
        clipboard_text = self.receiver.get_clipboard()
        if clipboard_text:
            self.save_backup()
            self.receiver.insert_text(clipboard_text)
            print(f"Pasted: '{clipboard_text}'")


class UndoCommand(Command):
    """Undo last command"""

    def __init__(self, command_history):
        self.command_history = command_history
        super().__init__(None)

    def execute(self):
        if not self.command_history.is_empty():
            command = self.command_history.pop()
            command.undo()
            print("Undo executed")


class InsertTextCommand(Command):
    """Insert specific text at cursor position"""

    def __init__(self, receiver, text):
        super().__init__(receiver)
        self.text_to_insert = text

    def execute(self):
        self.save_backup()
        self.receiver.insert_text(self.text_to_insert)
        print(f"Inserted text: '{self.text_to_insert}'")
