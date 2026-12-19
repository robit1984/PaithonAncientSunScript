# PythonSanskrit — подсветка синтаксиса для VS Code и Cursor

Подсветка файлов `.pai`: ключевые слова на санскрите (Деванагари), строки, числа, комментарии `#`, операторы, автозакрытие скобок и кавычек.

## Установка за 10 секунд

Скопируйте папку `editors/vscode` в каталог расширений и перезапустите редактор:

```bash
# VS Code (Linux / macOS)
cp -r editors/vscode ~/.vscode/extensions/sined-ecosystem.python-sanskrit-3.1.0
# Cursor (Linux / macOS)
cp -r editors/vscode ~/.cursor/extensions/sined-ecosystem.python-sanskrit-3.1.0
```

```powershell
# Windows PowerShell
Copy-Item -Recurse editors\vscode "$env:USERPROFILE\.vscode\extensions\sined-ecosystem.python-sanskrit-3.1.0"
Copy-Item -Recurse editors\vscode "$env:USERPROFILE\.cursor\extensions\sined-ecosystem.python-sanskrit-3.1.0"
```

Откройте любой файл `.pai` (например, `examples/telegram_bot.pai`) — язык PythonSanskrit определится автоматически.

## English

Copy `editors/vscode` into `~/.vscode/extensions/` (VS Code) or `~/.cursor/extensions/` (Cursor) as `sined-ecosystem.python-sanskrit-3.1.0` and restart the editor. Files with the `.pai` extension get Sanskrit keyword highlighting.

License: MIT.
