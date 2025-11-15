import sys

from PyQt5.QtWidgets import QApplication, QTextEdit


class TextEditor(QTextEdit):
    """Text editor widget that acts as command receiver"""

    def __init__(self):
        super().__init__()
        self.clipboard = ""
        self.setMinimumHeight(200)
        self.setPlaceholderText("Type some text here and select it to test commands...")

    def get_text(self) -> str:
        """Get all text content"""
        return self.toPlainText()

    def set_text(self, text: str):
        """Set all text content"""
        self.setPlainText(text)

    def get_selected_text(self) -> str:
        """Get currently selected text"""
        return self.textCursor().selectedText()

    def set_selected_text(self):
        """Set currently selected text"""

    def delete_selected_text(self):
        """Delete currently selected text"""
        cursor = self.textCursor()
        cursor.removeSelectedText()
        self.setTextCursor(cursor)

    def insert_text(self, text: str):
        """Insert text at cursor position"""
        cursor = self.textCursor()
        cursor.insertText(text)
        self.setTextCursor(cursor)

    def get_clipboard(self) -> str:
        """Get clipboard content"""
        return self.clipboard

    def set_clipboard(self, text: str):
        """Set clipboard content"""
        self.clipboard = text


def main():
    """Main application entry point"""
    from examples.homework.editor_project.components import MainWindow
    app = QApplication(sys.argv)

    # Create and show main window
    window = MainWindow()
    window.show()

    # Add some initial text for demonstration
    window.text_editor.setPlainText(
        "Welcome to the Command Pattern Demo!\n\n"
        "Instructions:\n"
        "1. Select some text\n"
        "2. Use Copy/Cut buttons or Ctrl+C/Ctrl+X\n"
        "3. Click elsewhere and use Paste or Ctrl+V\n"
        "4. Use Undo or Ctrl+Z to reverse operations\n"
        "5. Try the Clear History button\n\n"
        "This demonstrates how the Command pattern allows:\n"
        "- Encapsulating operations as objects\n"
        "- Easy undo/redo functionality\n"
        "- Consistent interface for all operations"
    )

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
