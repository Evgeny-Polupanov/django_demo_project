# Техническое задание: Внедрение линтера Ruff

## 1. Описание задачи

Настроить и внедрить линтер [Ruff](https://docs.astral.sh/ruff/) в проект. Исправить все ошибки линтинга в кодовой базе. Настроить автоматический запуск через pre-commit hook.

## 2. Зачем нужен линтер

Линтер — инструмент статического анализа, который находит ошибки **до запуска кода**:
- Неиспользуемые импорты и переменные
- Потенциальные баги (мутабельные аргументы по умолчанию, голые except)
- Проблемы безопасности (hardcoded пароли, SQL-injection)
- Нарушения стиля (именование, порядок импортов)

Ruff — современный линтер на Rust, заменяет flake8 + isort + pyupgrade + десяток плагинов. Работает в 10-100x быстрее.

## 3. Конфигурация

Конфиг уже добавлен в `pyproject.toml`. Перед выполнением задания **изучи каждую группу правил** — открой документацию и прочитай, что проверяет каждая:

| Группа | Название | Что проверяет | Документация |
|--------|----------|---------------|--------------|
| `F` | pyflakes | Неиспользуемые импорты, неопределённые имена | [ссылка](https://docs.astral.sh/ruff/rules/#pyflakes-f) |
| `E`, `W` | pycodestyle | Отступы, пробелы, длина строк | [ссылка](https://docs.astral.sh/ruff/rules/#pycodestyle-e-w) |
| `I` | isort | Порядок и группировка импортов | [ссылка](https://docs.astral.sh/ruff/rules/#isort-i) |
| `N` | pep8-naming | snake_case для функций, CamelCase для классов | [ссылка](https://docs.astral.sh/ruff/rules/#pep8-naming-n) |
| `B` | flake8-bugbear | Частые баги: мутабельные дефолты, assert в except | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-bugbear-b) |
| `SIM` | flake8-simplify | Упрощение кода: тернарники, dict.get | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-simplify-sim) |
| `C4` | flake8-comprehensions | Оптимальные list/dict comprehensions | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-comprehensions-c4) |
| `UP` | pyupgrade | Современный Python-синтаксис | [ссылка](https://docs.astral.sh/ruff/rules/#pyupgrade-up) |
| `RET` | flake8-return | Лишние else после return, переменная перед return | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-return-ret) |
| `PIE` | flake8-pie | Дубли в dict, лишний pass | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-pie-pie) |
| `PERF` | perflint | Производительность: лишние list(), неэффективные циклы | [ссылка](https://docs.astral.sh/ruff/rules/#perflint-perf) |
| `A` | flake8-builtins | Не затеняй встроенные имена (id, type, list) | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-builtins-a) |
| `DJ` | flake8-django | Django-специфичные правила | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-django-dj) |
| `S` | flake8-bandit | Безопасность: пароли, eval, weak crypto | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-bandit-s) |
| `T20` | flake8-print | Забытые print() в коде | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-print-t20) |
| `T10` | flake8-debugger | Забытые breakpoint()/pdb | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-debugger-t10) |
| `ERA` | eradicate | Закомментированный код | [ссылка](https://docs.astral.sh/ruff/rules/#eradicate-era) |
| `ARG` | flake8-unused-arguments | Неиспользуемые аргументы функций | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-unused-arguments-arg) |
| `BLE` | flake8-blind-except | Голый `except:` без типа исключения | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-blind-except-ble) |
| `TRY` | tryceratops | Слишком широкий try, raise без reraise | [ссылка](https://docs.astral.sh/ruff/rules/#tryceratops-try) |
| `DTZ` | flake8-datetimez | `datetime.now()` без timezone | [ссылка](https://docs.astral.sh/ruff/rules/#flake8-datetimez-dtz) |
| `RUF` | ruff-specific | Mutable class vars, unused noqa, unicode | [ссылка](https://docs.astral.sh/ruff/rules/#ruff-specific-rules-ruf) |

## 4. Шаги выполнения

### Шаг 1: Установка (5 мин)

```bash
pip install ruff
```

Убедись, что работает:
```bash
ruff --version
```

### Шаг 2: Первый запуск — оценка масштаба (10 мин)

```bash
# Посмотреть все ошибки
ruff check .

# Посмотреть количество ошибок по типу
ruff check . --statistics
```

Не пугайся количества — часть ошибок ruff может исправить автоматически.

### Шаг 3: Автоисправление безопасных ошибок (10 мин)

```bash
# Посмотреть, что ruff предлагает исправить автоматически (без применения)
ruff check . --fix --diff

# Применить автоисправления
ruff check . --fix
```

Ruff автоматически исправит:
- Порядок импортов (`I`)
- Неиспользуемые импорты (`F401`)
- Устаревший синтаксис (`UP`)
- Некоторые упрощения (`SIM`, `C4`)

**После автоисправления:** проверь `git diff` — убедись, что исправления корректные.

### Шаг 4: Ручное исправление оставшихся ошибок (основная работа)

Запусти ещё раз:
```bash
ruff check .
```

Оставшиеся ошибки нужно исправить вручную. Для каждой ошибки:
1. Прочитай код ошибки (например, `B006`)
2. Открой документацию: `https://docs.astral.sh/ruff/rules/B006`
3. Пойми **почему** это ошибка
4. Исправь

**Типичные ручные исправления:**

```python
# B006: мутабельный аргумент по умолчанию
def foo(items=[]):  # ❌
def foo(items=None):  # ✅
    items = items or []

# BLE001: голый except
except:  # ❌
except Exception:  # ✅

# T201: print в продакшен-коде
print(f"Error: {e}")  # ❌
logger.error(f"Error: {e}")  # ✅

# DTZ005: datetime.now() без timezone
datetime.now()  # ❌
datetime.now(tz=UTC)  # ✅  (from datetime import UTC)

# SIM108: if/else → тернарник
if condition:  # ❌
    x = a
else:
    x = b
x = a if condition else b  # ✅

# RET505: лишний else после return
if condition:  # ❌
    return a
else:
    return b

if condition:  # ✅
    return a
return b
```

### Шаг 5: Финальная проверка (5 мин)

```bash
# Должно быть 0 ошибок
ruff check .

# Убедись, что проект запускается
python manage.py runserver
```

### Шаг 6: Pre-commit hook (15 мин)

Настрой автоматический запуск ruff перед каждым коммитом:

```bash
pip install pre-commit
```

Создай файл `.pre-commit-config.yaml` в корне проекта:
```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.9.7
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```

Установи хук:
```bash
pre-commit install
```

Проверь, что работает:
```bash
pre-commit run --all-files
```

Теперь ruff будет запускаться автоматически при каждом `git commit`. Если есть ошибки — коммит не пройдёт, пока не исправишь.

## 5. Критерии выполнения

- [ ] `ruff check .` выдаёт 0 ошибок
- [ ] Проект запускается (`python manage.py runserver`)
- [ ] Pre-commit hook установлен и работает
- [ ] Для каждой группы правил из таблицы можешь объяснить, что она проверяет (спрошу на уроке)

## 6. Как НЕ надо делать

- **Не добавляй `# noqa` на каждую строку** — это отключение линтера, а не исправление. `# noqa` допустим только когда ты понимаешь правило и осознанно решил его проигнорировать в конкретном месте.
- **Не добавляй правила в `ignore` без причины** — если правило кажется странным, сначала прочитай документацию. Возможно, оно ловит реальный баг.
- **Не исправляй `# noqa` чужих файлов** — если в конфиге уже есть `ignore` или `per-file-ignores`, не трогай их.

---

**Ориентировочное время:** 2-4 часа (включая чтение документации)

**После выполнения:** Запушь изменения, напиши ментору для review.
