# Qt Command Pattern Example

This example demonstrates the Command pattern using PyQt5 in a practical text editor application.

## Features

- **Text Editor**: A simple text editor with copy, cut, paste, and undo functionality
- **Command Pattern**: Each operation is encapsulated as a command object
- **Undo/Redo**: Full undo functionality through command history
- **Keyboard Shortcuts**: Standard shortcuts (Ctrl+C, Ctrl+X, Ctrl+V, Ctrl+Z)
- **GUI Interface**: Clean Qt interface with buttons and status updates

## Installation

1. Install PyQt5:
```bash
pip install -r qt_requirements.txt
```

Or install directly:
```bash
pip install PyQt5
```

## Running the Example

```bash
python qt_command_example.py
```

## How It Works

### Command Pattern Structure

1. **Command Interface**: Abstract base class defining `execute()` and `undo()` methods
2. **Concrete Commands**: 
   - `CopyCommand`: Copies selected text to clipboard
   - `CutCommand`: Cuts selected text to clipboard
   - `PasteCommand`: Pastes text from clipboard
   - `UndoCommand`: Undoes the last operation
   - `InsertTextCommand`: Inserts specific text

3. **Command History**: Manages a stack of executed commands for undo functionality
4. **Command Invoker**: Executes commands and manages the history
5. **Receiver**: The text editor that performs the actual operations

### Key Benefits Demonstrated

- **Encapsulation**: Each operation is a self-contained object
- **Undo/Redo**: Easy implementation through command history
- **Extensibility**: New commands can be added without modifying existing code
- **Consistency**: All commands follow the same interface
- **Flexibility**: Commands can be queued, logged, or executed remotely

## Usage Instructions

1. **Select Text**: Click and drag to select text in the editor
2. **Copy**: Use the Copy button or Ctrl+C to copy selected text
3. **Cut**: Use the Cut button or Ctrl+X to cut selected text
4. **Paste**: Use the Paste button or Ctrl+V to paste from clipboard
5. **Undo**: Use the Undo button or Ctrl+Z to reverse the last operation
6. **Clear History**: Use the Clear History button to reset the command history

## Code Structure

```
qt_command_example.py
├── Command (Abstract)
│   ├── CopyCommand
│   ├── CutCommand
│   ├── PasteCommand
│   ├── UndoCommand
│   └── InsertTextCommand
├── CommandHistory
├── CommandInvoker
├── TextEditor (Receiver)
└── MainWindow (GUI)
```

## SOLID Principles Applied

- **Single Responsibility**: Each command class has one responsibility
- **Open/Closed**: Open for extension (new commands), closed for modification
- **Dependency Inversion**: Depends on Command abstraction, not concrete implementations

## Real-World Applications

This pattern is commonly used in:
- Text editors and IDEs
- Graphics applications (Photoshop, GIMP)
- Game engines
- Macro recording systems
- Remote procedure calls
- Undo/Redo systems
