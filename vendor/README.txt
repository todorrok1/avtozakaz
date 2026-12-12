# Установка без интернета

В папке vendor лежат установочные файлы Flask и его зависимостей. Устанавливать так:

```
python -m venv venv
venv\Scripts\activate
pip install --no-index --find-links vendor Flask
```

Или из файла со списком:

```
pip install --no-index --find-links vendor -r requirements.txt
```

Второй вариант сработает, только если pip сам подберёт версии из папки. Если появится сообщение о том, что пакет не найден, используйте первую команду.

Состав vendor: Flask 3.1.3, Werkzeug 3.1.3, Jinja2 3.1.6, click 8.5.1, itsdangerous 2.2.0, blinker 1.9.0, MarkupSafe 3.0.4 для Python 3.9–3.13 (Windows 64-bit).
