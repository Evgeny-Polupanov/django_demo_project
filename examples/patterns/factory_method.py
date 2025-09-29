from abc import ABC, abstractmethod

# --- Абстрактный Продукт ---
class Document(ABC):
    @abstractmethod
    def render(self): pass

# --- Конкретные Продукты ---
class PdfDocument(Document):
    def render(self): print("Рендеринг PDF документа")

class WordDocument(Document):
    def render(self): print("Рендеринг Word документа")

# --- Абстрактный Создатель с Фабричным Методом ---
class DocumentConverter(ABC):
    # Это и есть Фабричный Метод!
    @abstractmethod
    def create_document(self) -> Document:
        pass

    def convert(self):
        doc = self.create_document()
        doc.render()

# --- Конкретные Создатели ---
class PdfConverter(DocumentConverter):
    def create_document(self) -> Document:
        return PdfDocument()

class WordConverter(DocumentConverter):
    def create_document(self) -> Document:
        return WordDocument()

# --- Использование ---
# Мы не знаем, какой конкретно документ создается, мы просто используем конвертер
pdf_converter = PdfConverter()
pdf_converter.convert() # Выведет: Рендеринг PDF документа

word_converter = WordConverter()
word_converter.convert() # Выведет: Рендеринг Word документа