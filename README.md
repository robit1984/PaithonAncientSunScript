# PythonSanskrit

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-2AABEE.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ea043.svg)](LICENSE)
[![Python Tests](https://github.com/robit1984/PythonSanskrit/actions/workflows/tests.yml/badge.svg)](https://github.com/robit1984/PythonSanskrit/actions/workflows/tests.yml)

**Русский** | [English](#english)

---

**PythonSanskrit** — открытая деловая Python-библиотека и транспайлер-DSL от экосистемы [SINED](https://ai-startup.pro) (в духе подхода Нексуса: строгая структура, понятная грамматика на основе санскрита, безопасная песочница и готовый пример Telegram-бота).

Архитектурный конвейер: **лексер (Unicode / Devanagari) → парсер (AST) → транспайлер в Python 3 → выполнение / изолированная песочница**.  
Библиотека работает исключительно на стандартной библиотеке Python 3.10+ и не требует внешних runtime-зависимостей.

---

## Ключевые возможности (v3.1)

- **Строгий компиляторный пайплайн:** предсказуемая грамматика, явные сообщения об ошибках с номерами строк и колонок (`LexerError`, `ParserError`), полная обратная совместимость с синтаксисом v1 и v2.
- **Полный набор языковых конструкций:** присваивание (`भवतु`, `अस्मि`), вывод (`अस्ति`), ветвления (`यदि` / `अन्यथायदि` / `अन्यथा`), циклы (`पुनः`, `पुनःपर्यन्तम्`, `प्रत्येकम् ... अन्तः`), функции (`कार्यम्`, `प्रत्यावर्तय`), импорты Python-модулей (`आनय`, `ततः ... आनय`), коллекции, методы, арифметика и логика (`च`, `वा`, `न`).
- **Безопасная песочница (`sandbox.py`):** изолированное выполнение пользовательских сниппетов с запретом импортов, доступа к dunder-атрибутам и операций с файловой системой.
- **Готовый Telegram-бот на санскрите:** [`examples/telegram_bot.pai`](examples/telegram_bot.pai) — рабочий long-polling бот на чистом Telegram Bot API, который принимает санскритский код через команду `/run` и безопасно исполняет его в песочнице.
- **Python API и CLI:** библиотеку можно встраивать в собственные Python-сервисы (`transpile`, `run_safe`) или запускать из командной строки через `python-sanskrit`.

---

## Таблица ключевых слов санскрита

| Конструкция | Санскрит (Деванагари) | Транслитерация | Python |
|---|---|---|---|
| Вывод | `अस्ति <выражение>` | *asti* | `print(...)` |
| Присваивание | `भवतु x = ...` (или `अस्मि`) | *bhavatu* / *asmi* | `x = ...` |
| Если / иначе если / иначе | `यदि` / `अन्यथायदि` / `अन्यथा` | *yadi / anyathāyadi / anyathā* | `if / elif / else` |
| Цикл `while` | `पुनः (усл.) { ... }` | *punaḥ* | `while ...:` |
| Цикл по диапазону | `पुनःपर्यन्तम् (i = 1, 5) { ... }` | *punaḥparyantam* | `for i in range(1, 5):` |
| Цикл по коллекции | `प्रत्येकम् x अन्तः xs { ... }` | *pratyekam ... antaḥ* | `for x in xs:` |
| Функция / возврат | `कार्यम् f(a) { प्रत्यावर्तय a }` | *kāryam / pratyāvartaya* | `def f(a): return a` |
| Импорт модуля | `आनय math यथा m` | *ānaya / yathā* | `import math as m` |
| Импорт из модуля | `ततः mod आनय fn` | *tataḥ ... ānaya* | `from mod import fn` |
| Управление циклом | `विरामः` / `अनुवर्तय` | *virāmaḥ / anuvartaya* | `break / continue` |
| Логические операторы | `च` / `वा` / `न` | *ca / vā / na* | `and / or / not` |
| Константы | `सत्यम्` / `असत्यम्` / `शून्यम्` | *satyam / asatyam / śūnyam* | `True / False / None` |
| Сравнения | `समम्`, `असमम्`, `अधिकम्`, `न्यूनम्`, `अधिकसमम्`, `न्यूनसमम्` | *samam, asamam, ...* | `==, !=, >, <, >=, <=` |

Полная спецификация грамматики: [`docs/grammar.md`](docs/grammar.md).

---

## Быстрый старт

### 1. Установка

```bash
git clone https://github.com/robit1984/PythonSanskrit.git
cd PythonSanskrit
pip install -e .
```

Для разработки и запуска тестов:

```bash
pip install -e ".[dev]"
```

### 2. Запуск скрипта и транспайлинг

```bash
# Выполнить скрипт на санскрите
python-sanskrit run examples/hello.pai
python-sanskrit run examples/fibonacci.pai

# Посмотреть сгенерированный Python 3 код
python-sanskrit transpile examples/basics_v2.pai

# Вывести справочник ключевых слов
python-sanskrit keywords
```

Использование как Python-библиотеки:

```python
from python_sanskrit import transpile, run_safe

code = "भवतु total = 6 * 7\nअस्ति total"
py_code = transpile(code)
result = run_safe(code)
print(result.stdout.strip())  # 42
```

### 3. Запуск Telegram-бота (`examples/telegram_bot.pai`)

1. Создайте бота через `@BotFather` в Telegram и получите токен.
2. Скопируйте файл конфигурации окружения и укажите токен:
   ```bash
   cp .env.example .env
   # Укажите внутри .env: TELEGRAM_BOT_TOKEN=your_real_token
   ```
3. Запустите бота:
   ```bash
   python-sanskrit bot examples/telegram_bot.pai
   ```

Доступные команды бота: `/start`, `/help`, `/keywords`, `/about`, `/run <код на санскрите>`.

### 4. Запуск тестов

```bash
pytest -v
```

---

## Дружелюбные ошибки (v3.1)

Ошибки лексера и парсера показывают строку и столбец, саму строку кода с указателем `^` и подсказку, если в ключевом слове опечатка (по Деванагари и по латинской транслитерации). CLI печатает ошибку без Python traceback и завершается с кодом `1`.

```text
$ python-sanskrit run bad.pai
ParserError: Неожиданный токен PRINT ('अस्ति')
  --> bad.pai, line 3, col 5
   |
 3 |     अस्ति "da"
   |     ^
Hint (line 2): did you mean 'यदि' (yadi)?
```

Классы `LexerError` и `ParserError` остаются прежними и наследуют общий `SanskritSyntaxError` (подкласс `SyntaxError`). Подсказку можно получить и из Python: `suggest_keyword("yady")` → `"यदि"`.

## Подсветка синтаксиса в VS Code и Cursor

В папке [`editors/vscode/`](editors/vscode/) лежит готовое расширение: подсветка всех ключевых слов санскрита, строк, чисел, комментариев `#` и автозакрытие скобок. Чтобы подключить его, скопируйте папку в `~/.vscode/extensions/` или `~/.cursor/extensions/` и перезапустите редактор (подробно в [`editors/vscode/README.md`](editors/vscode/README.md)).

---

## Структура проекта

```text
PythonSanskrit/
├── .github/workflows/tests.yml     # CI-проверка на Python 3.10–3.13
├── docs/grammar.md                 # Спецификация грамматики DSL
├── examples/
│   ├── hello.pai                   # Базовый пример (совместимость v1)
│   ├── basics_v2.pai               # Условия, циклы, функции
│   ├── fibonacci.pai               # Рекурсивный расчёт Фибоначчи
│   └── telegram_bot.pai            # Рабочий Telegram-бот на санскрите
├── src/python_sanskrit/
│   ├── __init__.py                 # Публичный API библиотеки
│   ├── tokens.py                   # Токены и словарь ключевых слов
│   ├── lexer.py                    # Unicode/Devanagari-лексер
│   ├── ast_nodes.py                # Узлы абстрактного синтаксического дерева
│   ├── parser.py                   # Рекурсивный парсер
│   ├── transpiler.py               # Генератор кода Python 3
│   ├── diagnostics.py              # Дружелюбные ошибки и подсказки опечаток
│   ├── sandbox.py                  # Изолированная песочница выполнения
│   ├── telegram_runtime.py         # Zero-dependency рантайм Telegram Bot API
│   └── cli.py                      # Интерфейс командной строки
├── editors/vscode/                # Подсветка .pai для VS Code и Cursor
├── tests/                          # Модульные и интеграционные тесты (pytest)
├── .env.example                    # Шаблон переменных окружения
├── LICENSE                         # Лицензия MIT
├── THIRD_PARTY_LICENSES.txt        # Сводка лицензий зависимостей
└── pyproject.toml                  # Метаданные пакета
```

---

## Лицензия и экосистема

Проект `PythonSanskrit` распространяется под открытой лицензией **MIT** (см. [`LICENSE`](LICENSE) и [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt)).

Библиотека развивается в рамках экосистемы **[SINED](https://ai-startup.pro)** как самостоятельный открытый проект.

---

<a id="english"></a>

## English

**PythonSanskrit** is an open-source business-grade Python library and Sanskrit-based transpiler DSL from the [SINED](https://ai-startup.pro) ecosystem (built in the spirit of the Nexus approach: strict structure, clear Sanskrit-derived grammar, an isolated execution sandbox, and a working Telegram bot example).

Pipeline: **Lexer (Unicode / Devanagari) → Parser (AST) → Python 3 Transpiler → Execution / Safe Sandbox**.  
Zero external runtime dependencies — runs purely on the Python 3.10+ standard library.

### Highlights (v3.1)

- **Strict compiler pipeline:** clean AST, line/column diagnostics (`LexerError`, `ParserError`), backward-compatible with v1/v2 `.pai` scripts.
- **Full language surface:** variables (`भवतु`, `अस्मि`), output (`अस्ति`), conditionals (`यदि` / `अन्यथायदि` / `अन्यथा`), loops (`पुनः`, `पुनःपर्यन्तम्`, `प्रत्येकम् ... अन्तः`), functions (`कार्यम्`, `प्रत्यावर्तय`), Python imports (`आनय`, `ततः ... आनय`), collections, arithmetic, and boolean logic (`च`, `वा`, `न`).
- **Safe execution sandbox (`sandbox.py`):** restricts imports, dunder attribute access, and filesystem operations when evaluating untrusted user code.
- **Telegram bot in Sanskrit:** [`examples/telegram_bot.pai`](examples/telegram_bot.pai) implements a zero-dependency long-polling Telegram bot with `/run` sandbox execution.

### Quick Start

```bash
git clone https://github.com/robit1984/PythonSanskrit.git
cd PythonSanskrit
pip install -e ".[dev]"

# Run a .pai script
python-sanskrit run examples/fibonacci.pai

# Inspect transpiled Python 3 code
python-sanskrit transpile examples/basics_v2.pai

# Run tests
pytest -v
```

### Running the Telegram Bot

```bash
cp .env.example .env
# Set TELEGRAM_BOT_TOKEN=<your_bot_token> in .env
python-sanskrit bot examples/telegram_bot.pai
```

### Friendly diagnostics (v3.1)

Lexer and parser errors show the line and column, the offending source line with a `^` caret, and a `Hint: did you mean ...?` for misspelled keywords (Devanagari or Latin transliteration). The CLI prints them without a Python traceback and exits with code `1`.

```text
ParserError: Неожиданный токен EOF (None)
  --> bad.pai, line 3, col 1
Hint (line 2): did you mean 'यदि' (yadi)?
```

### VS Code / Cursor syntax highlighting

Copy [`editors/vscode/`](editors/vscode/) into `~/.vscode/extensions/` or `~/.cursor/extensions/` and restart the editor to get `.pai` highlighting.

### License & Ecosystem

`PythonSanskrit` is released as an independent open-source project under the **MIT License** (see [`LICENSE`](LICENSE) and [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt)), developed within the **[SINED](https://ai-startup.pro)** ecosystem.
