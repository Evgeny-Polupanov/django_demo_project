"""
Qt Command Pattern Example
==========================

This example demonstrates the Command pattern using PyQt5/PySide2.
It shows how to implement a text editor with undo/redo functionality
using the Command pattern.

The example includes:
- Abstract Command interface
- Concrete command implementations (Copy, Cut, Paste, Undo)
- Command history management
- Qt GUI with buttons and text area
- Keyboard shortcuts support

Requirements:
- PyQt5 or PySide2
- Python 3.6+

Usage:
    python qt_command_example.py
"""

import sys
from abc import ABC, abstractmethod
from typing import List, Optional
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTextEdit, QPushButton, QLabel, 
                             QMessageBox, QShortcut)
from PyQt5.QtCore import Qt, QObject, pyqtSignal
from PyQt5.QtGui import QKeySequence


class Command(ABC):
    """Abstract Command interface"""
    
    def __init__(self, receiver):
        self.receiver = receiver
        self.backup = ""
    
    def save_backup(self):
        """Save current state for undo functionality"""
        self.backup = self.receiver.get_text()
    
    def undo(self):
        """Restore state from backup"""
        self.receiver.set_text(self.backup)
    
    @abstractmethod
    def execute(self):
        """Execute the command"""
        pass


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


class CommandHistory:
    """Manages command history for undo functionality"""
    
    def __init__(self):
        self.history: List[Command] = []
    
    def push(self, command: Command):
        """Add command to history"""
        self.history.append(command)
    
    def pop(self) -> Command:
        """Remove and return last command"""
        return self.history.pop()
    
    def is_empty(self) -> bool:
        """Check if history is empty"""
        return len(self.history) == 0
    
    def clear(self):
        """Clear command history"""
        self.history.clear()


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


class CommandInvoker:
    """Invokes commands and manages command history"""
    
    def __init__(self, command_history: CommandHistory):
        self.command_history = command_history
    
    def execute_command(self, command: Command):
        """Execute command and add to history"""
        command.execute()
        # Don't add undo commands to history
        if not isinstance(command, UndoCommand):
            self.command_history.push(command)


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Qt Command Pattern Example")
        self.setGeometry(100, 100, 600, 400)
        
        # Initialize components
        self.text_editor = TextEditor()
        self.command_history = CommandHistory()
        self.command_invoker = CommandInvoker(self.command_history)
        
        self.setup_ui()
        self.setup_shortcuts()
    
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Title
        title_label = QLabel("Command Pattern Demo - Text Editor")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        main_layout.addWidget(title_label)
        
        # Text editor
        main_layout.addWidget(self.text_editor)
        
        # Button layout
        button_layout = QHBoxLayout()
        
        # Command buttons
        self.copy_btn = QPushButton("Copy (Ctrl+C)")
        self.cut_btn = QPushButton("Cut (Ctrl+X)")
        self.paste_btn = QPushButton("Paste (Ctrl+V)")
        self.undo_btn = QPushButton("Undo (Ctrl+Z)")
        self.clear_btn = QPushButton("Clear History")
        
        # Connect button signals
        self.copy_btn.clicked.connect(self.copy_text)
        self.cut_btn.clicked.connect(self.cut_text)
        self.paste_btn.clicked.connect(self.paste_text)
        self.undo_btn.clicked.connect(self.undo_last)
        self.clear_btn.clicked.connect(self.clear_history)
        
        # Add buttons to layout
        button_layout.addWidget(self.copy_btn)
        button_layout.addWidget(self.cut_btn)
        button_layout.addWidget(self.paste_btn)
        button_layout.addWidget(self.undo_btn)
        button_layout.addWidget(self.clear_btn)
        
        main_layout.addLayout(button_layout)
        
        # Status label
        self.status_label = QLabel("Ready - Select text and use commands")
        self.status_label.setStyleSheet("color: gray; margin: 5px;")
        main_layout.addWidget(self.status_label)
    
    def setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        # Copy shortcut
        copy_shortcut = QShortcut(QKeySequence.Copy, self)
        copy_shortcut.activated.connect(self.copy_text)
        
        # Cut shortcut
        cut_shortcut = QShortcut(QKeySequence.Cut, self)
        cut_shortcut.activated.connect(self.cut_text)
        
        # Paste shortcut
        paste_shortcut = QShortcut(QKeySequence.Paste, self)
        paste_shortcut.activated.connect(self.paste_text)
        
        # Undo shortcut
        undo_shortcut = QShortcut(QKeySequence.Undo, self)
        undo_shortcut.activated.connect(self.undo_last)
    
    def copy_text(self):
        """Execute copy command"""
        command = CopyCommand(self.text_editor)
        self.command_invoker.execute_command(command)
        self.update_status("Text copied to clipboard")
    
    def cut_text(self):
        """Execute cut command"""
        command = CutCommand(self.text_editor)
        self.command_invoker.execute_command(command)
        self.update_status("Text cut to clipboard")
    
    def paste_text(self):
        """Execute paste command"""
        command = PasteCommand(self.text_editor)
        self.command_invoker.execute_command(command)
        self.update_status("Text pasted from clipboard")
    
    def undo_last(self):
        """Execute undo command"""
        command = UndoCommand(self.command_history)
        self.command_invoker.execute_command(command)
        self.update_status("Last operation undone")
    
    def clear_history(self):
        """Clear command history"""
        self.command_history.clear()
        self.update_status("Command history cleared")
    
    def update_status(self, message: str):
        """Update status label"""
        self.status_label.setText(message)
        # Clear status after 2 seconds
        QApplication.processEvents()


def main():
    """Main application entry point"""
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


"""
Key Benefits of this Command Pattern Implementation:

1. **Encapsulation**: Each operation is encapsulated in its own command object
2. **Undo/Redo**: Easy to implement undo functionality by storing command history
3. **Extensibility**: Easy to add new commands without modifying existing code
4. **Consistency**: All commands have the same interface (execute/undo)
5. **Flexibility**: Commands can be queued, logged, or executed remotely
6. **Separation of Concerns**: UI logic is separated from business logic

SOLID Principles Applied:
- Single Responsibility: Each command class has one responsibility
- Open/Closed: Open for extension (new commands), closed for modification
- Dependency Inversion: Depends on Command abstraction, not concrete implementations

Usage Examples:
- GUI applications with undo/redo
- Macro recording and playback
- Remote procedure calls
- Queuing operations for batch processing
- Logging and auditing operations
"""
