from __future__ import annotations

from abc import ABC, abstractmethod


class Editor:
    """Получатель команд - текстовый редактор"""
    def __init__(self):
        self.text: str = ""
        self.selection_start: int = 0
        self.selection_end: int = 0

    def get_selection(self) -> str:
        """Возвращает выделенный текст"""
        return self.text[self.selection_start:self.selection_end]

    def delete_selection(self) -> str:
        """Удаляет выделенный текст и возвращает его"""
        deleted_text = self.get_selection()
        self.text = self.text[:self.selection_start] + self.text[self.selection_end:]
        self.selection_end = self.selection_start
        return deleted_text

    def replace_selection(self, text: str) -> None:
        """Заменяет выделенный текст на новый"""
        self.text = self.text[:self.selection_start] + text + self.text[self.selection_end:]
        self.selection_start = self.selection_start + len(text)
        self.selection_end = self.selection_start


class Application:
    """Приложение, управляющее редакторами и историей команд"""
    def __init__(self):
        self.editors: list[Editor] = []
        self.active_editor: Editor | None = None
        self.clipboard: str = ""
        self.history: CommandHistory = CommandHistory()

    def create_ui(self) -> None:
        """Создает пользовательский интерфейс"""
        print("Создание UI...")

    def execute_command(self, command: Command) -> None:
        """Выполняет команду и сохраняет её в истории"""
        command.execute()
        self.history.push(command)

    def undo(self) -> None:
        """Отменяет последнюю команду"""
        if not self.history.is_empty():
            command = self.history.pop()
            command.undo()


class CommandHistory:
    """История команд для реализации отмены операций"""
    def __init__(self):
        self.history: list[Command] = []

    def push(self, command: Command) -> None:
        """Добавляет команду в историю"""
        self.history.append(command)

    def pop(self) -> Command:
        """Извлекает последнюю команду из истории"""
        return self.history.pop()

    def is_empty(self) -> bool:
        """Проверяет, пуста ли история"""
        return len(self.history) == 0


class Command(ABC):
    """Абстрактная команда"""
    def __init__(self, app: Application, editor: Editor):
        self.app = app
        self.editor = editor
        self.backup: str = ""

    def save_backup(self) -> None:
        """Сохраняет текущее состояние редактора"""
        self.backup = self.editor.text

    def undo(self) -> None:
        """Восстанавливает состояние редактора из резервной копии"""
        self.editor.text = self.backup

    @abstractmethod
    def execute(self) -> None:
        """Выполняет команду"""


class CopyCommand(Command):
    """Команда копирования текста"""
    def execute(self) -> None:
        """Копирует выделенный текст в буфер обмена"""
        if self.editor.get_selection():
            self.app.clipboard = self.editor.get_selection()
            print(f"Скопировано: '{self.app.clipboard}'")


class CutCommand(Command):
    """Команда вырезания текста"""
    def execute(self) -> None:
        """Вырезает выделенный текст в буфер обмена"""
        if self.editor.get_selection():
            self.save_backup()
            self.app.clipboard = self.editor.delete_selection()
            print(f"Вырезано: '{self.app.clipboard}'")


class PasteCommand(Command):
    """Команда вставки текста"""
    def execute(self) -> None:
        """Вставляет текст из буфера обмена"""
        if self.app.clipboard:
            self.save_backup()
            self.editor.replace_selection(self.app.clipboard)
            print(f"Вставлено: '{self.app.clipboard}'")


class CopyPasteCommand(Command):
    """Copy/paste functionality."""
    def execute(self) -> None:
        copy = CopyCommand(self.app, self.editor)
        paste = PasteCommand(self.app, self.editor)
        if self.app.clipboard:
            copy.execute()
            paste.execute()
            print(f"Скопировано, вставлено: '{self.app.clipboard}")


class UndoCommand(Command):
    """Команда отмены последней операции"""
    def execute(self) -> None:
        """Отменяет последнюю команду"""
        self.app.undo()
        print("Операция отменена")


class InsertTextCommand(Command):
    """Команда вставки произвольного текста"""
    def __init__(self, app: Application, editor: Editor, text: str):
        super().__init__(app, editor)
        self.text_to_insert = text

    def execute(self) -> None:
        """Вставляет указанный текст"""
        self.save_backup()
        self.editor.replace_selection(self.text_to_insert)
        print(f"Вставлен текст: '{self.text_to_insert}'")


# Демонстрация использования
def main():
    # Создаем приложение и редактор
    app = Application()
    editor = Editor()
    app.active_editor = editor
    app.create_ui()

    # Добавляем текст в редактор
    editor.text = "Привет, мир!"
    editor.selection_start = 0
    editor.selection_end = 6  # Выделяем "Привет"

    print(f"Исходный текст: '{editor.text}'")
    print(f"Выделенный текст: '{editor.get_selection()}'")
    print()

    # Выполняем команды
    copy_cmd = CopyCommand(app, editor)
    app.execute_command(copy_cmd)

    # Перемещаем курсор и вставляем текст
    editor.selection_start = 6
    editor.selection_end = 6
    paste_cmd = PasteCommand(app, editor)
    app.execute_command(paste_cmd)

    print(f"Текст после вставки: '{editor.text}'")

    # Отменяем последнюю операцию
    undo_cmd = UndoCommand(app, editor)
    app.execute_command(undo_cmd)

    print(f"Текст после отмены: '{editor.text}'")

    # Вырезаем текст
    editor.selection_start = 0
    editor.selection_end = 6
    cut_cmd = CutCommand(app, editor)
    app.execute_command(cut_cmd)

    print(f"Текст после вырезания: '{editor.text}'")
    print(f"Буфер обмена: '{app.clipboard}'")

    editor.selection_start = 0
    editor.selection_end = 6
    copy_paste_cmd = CopyPasteCommand(app, editor)
    app.execute_command(copy_paste_cmd)

    print(f"Текст после копирования/вставки: '{editor.text}'")
    print(f"Буфер обмена: '{app.clipboard}'")


if __name__ == "__main__":
    main()


"""
Плюсы реализации:
- Каждая команда инкапсулирует операцию и её параметры
- Легко добавлять новые команды без изменения существующего кода
- Поддержка отмены операций через сохранение состояния
- Команды можно ставить в очередь, логировать, передавать по сети
- Соблюдается принцип единственной ответственности
- Реализуется принцип открытости/закрытости

SOLID принципы:
- Single Responsibility: каждая команда отвечает за одну операцию
- Open/Closed: легко добавлять новые команды без изменения существующего кода
- Dependency Inversion: зависим от абстракции Command, а не от конкретных реализаций
"""
