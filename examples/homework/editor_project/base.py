from abc import ABC, abstractmethod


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


class CommandHistory:
    """Manages command history for undo functionality"""

    def __init__(self):
        self.history: list[Command] = []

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


class CommandInvoker:
    """Invokes commands and manages command history"""

    def __init__(self, command_history: CommandHistory):
        self.command_history = command_history

    def execute_command(self, command: Command):
        """Execute command and add to history"""
        from examples.homework.editor_project.commands import UndoCommand
        command.execute()
        # Don't add undo commands to history
        if not isinstance(command, UndoCommand):
            self.command_history.push(command)
