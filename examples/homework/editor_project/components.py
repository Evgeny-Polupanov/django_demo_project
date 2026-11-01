from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QPushButton, QShortcut, QVBoxLayout, QWidget

from examples.homework.editor_project.base import CommandHistory, CommandInvoker
from examples.homework.editor_project.commands import (
    BoldCommand,
    CopyCommand,
    CutCommand,
    ItalicCommand,
    PasteCommand,
    UndoCommand,
)
from examples.homework.editor_project.editor import TextEditor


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
        self.bold_btn = QPushButton("Make bold (Ctrl+B)")
        self.italic_btn = QPushButton("Make italic (Ctrl+I)")
        self.copy_btn = QPushButton("Copy (Ctrl+C)")
        self.cut_btn = QPushButton("Cut (Ctrl+X)")
        self.paste_btn = QPushButton("Paste (Ctrl+V)")
        self.undo_btn = QPushButton("Undo (Ctrl+Z)")
        self.clear_btn = QPushButton("Clear History")

        # Connect button signals
        self.bold_btn.clicked.connect(self.bold_text)
        self.italic_btn.clicked.connect(self.italicize_text)
        self.copy_btn.clicked.connect(self.copy_text)
        self.cut_btn.clicked.connect(self.cut_text)
        self.paste_btn.clicked.connect(self.paste_text)
        self.undo_btn.clicked.connect(self.undo_last)
        self.clear_btn.clicked.connect(self.clear_history)

        # Add buttons to layout
        button_layout.addWidget(self.bold_btn)
        button_layout.addWidget(self.italic_btn)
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
        # Bold shortcut
        bold_shortcut = QShortcut(QKeySequence.Bold, self)
        bold_shortcut.activated.connect(self.bold_text)

        # Italic shortcut
        italic_shortcut = QShortcut(QKeySequence.Italic, self)
        italic_shortcut.activated.connect(self.italicize_text)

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

    def bold_text(self):
        """Execute bold command"""
        command = BoldCommand(self.text_editor)
        self.command_invoker.execute_command(command)
        self.update_status("Text made bold")

    def italicize_text(self):
        """Execute bold command"""
        command = ItalicCommand(self.text_editor)
        self.command_invoker.execute_command(command)
        self.update_status("Text made italic")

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
