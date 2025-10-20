class Editor:
    """Плохая реализация - все операции напрямую в редакторе"""
    def __init__(self):
        self.text: str = ""
        self.selection_start: int = 0
        self.selection_end: int = 0
        self.clipboard: str = ""
        self.history: list = []  # Простой список для истории
    
    def get_selection(self) -> str:
        return self.text[self.selection_start:self.selection_end]
    
    def copy(self) -> None:
        """Копирование напрямую в редакторе"""
        if self.get_selection():
            self.clipboard = self.get_selection()
            print(f"Скопировано: '{self.clipboard}'")
    
    def cut(self) -> None:
        """Вырезание напрямую в редакторе"""
        if self.get_selection():
            # Сохраняем состояние для отмены
            self.history.append(self.text)
            self.clipboard = self.get_selection()
            self.text = self.text[:self.selection_start] + self.text[self.selection_end:]
            self.selection_end = self.selection_start
            print(f"Вырезано: '{self.clipboard}'")
    
    def paste(self) -> None:
        """Вставка напрямую в редакторе"""
        if self.clipboard:
            # Сохраняем состояние для отмены
            self.history.append(self.text)
            self.text = self.text[:self.selection_start] + self.clipboard + self.text[self.selection_end:]
            self.selection_start = self.selection_start + len(self.clipboard)
            self.selection_end = self.selection_start
            print(f"Вставлено: '{self.clipboard}'")
    
    def undo(self) -> None:
        """Простая отмена - только для последней операции"""
        if self.history:
            self.text = self.history.pop()
            print("Операция отменена")
        else:
            print("Нечего отменять")
    
    def insert_text(self, text: str) -> None:
        """Вставка произвольного текста"""
        self.history.append(self.text)
        self.text = self.text[:self.selection_start] + text + self.text[self.selection_end:]
        self.selection_start = self.selection_start + len(text)
        self.selection_end = self.selection_start
        print(f"Вставлен текст: '{text}'")


class Application:
    """Приложение с жестко связанными операциями"""
    def __init__(self):
        self.editor = Editor()
    
    def create_ui(self) -> None:
        print("Создание UI...")
    
    def handle_button_click(self, button_type: str) -> None:
        """Обработка нажатий кнопок - много if'ов"""
        if button_type == "copy":
            self.editor.copy()
        elif button_type == "cut":
            self.editor.cut()
        elif button_type == "paste":
            self.editor.paste()
        elif button_type == "undo":
            self.editor.undo()
        else:
            print(f"Неизвестная кнопка: {button_type}")
    
    def handle_shortcut(self, shortcut: str) -> None:
        """Обработка горячих клавиш - дублирование логики"""
        if shortcut == "ctrl+c":
            self.editor.copy()
        elif shortcut == "ctrl+x":
            self.editor.cut()
        elif shortcut == "ctrl+v":
            self.editor.paste()
        elif shortcut == "ctrl+z":
            self.editor.undo()
        else:
            print(f"Неизвестное сочетание: {shortcut}")


# Демонстрация использования
def main():
    app = Application()
    app.create_ui()
    
    # Добавляем текст в редактор
    app.editor.text = "Привет, мир!"
    app.editor.selection_start = 0
    app.editor.selection_end = 6  # Выделяем "Привет"
    
    print(f"Исходный текст: '{app.editor.text}'")
    print(f"Выделенный текст: '{app.editor.get_selection()}'")
    print()
    
    # Используем кнопки
    app.handle_button_click("copy")
    
    # Перемещаем курсор и вставляем
    app.editor.selection_start = 6
    app.editor.selection_end = 6
    app.handle_button_click("paste")
    
    print(f"Текст после вставки: '{app.editor.text}'")
    
    # Отменяем
    app.handle_button_click("undo")
    print(f"Текст после отмены: '{app.editor.text}'")
    
    # Используем горячие клавиши
    app.editor.selection_start = 0
    app.editor.selection_end = 6
    app.handle_shortcut("ctrl+x")
    
    print(f"Текст после вырезания: '{app.editor.text}'")
    print(f"Буфер обмена: '{app.editor.clipboard}'")


if __name__ == "__main__":
    main()


"""
Чем плох этот код:

1. Нарушение принципа единственной ответственности:
   - Editor отвечает и за редактирование, и за буфер обмена, и за историю
   - Application содержит логику обработки UI событий

2. Жесткая связанность:
   - Кнопки и горячие клавиши жестко привязаны к конкретным операциям
   - Сложно добавить новые операции без изменения существующего кода

3. Дублирование кода:
   - Логика обработки кнопок и горячих клавиш дублируется
   - Каждая операция должна самостоятельно управлять историей

4. Слабая расширяемость:
   - Добавление новой операции требует изменения множества мест
   - Невозможно легко добавить макросы или сложные команды

5. Нарушение принципа открытости/закрытости:
   - Код закрыт для расширения, но открыт для модификации

6. Проблемы с тестированием:
   - Сложно тестировать отдельные операции изолированно
   - Много побочных эффектов в каждом методе

7. Ограниченная функциональность:
   - Простая история только для одной операции
   - Невозможно реализовать макросы или пакетные операции
   - Сложно логировать операции или передавать их по сети
"""


