# flask_app_izhevskyi

Навчальний Flask-проєкт для виконання лабораторних робіт.

## Створення та активація віртуального середовища (Windows)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

## Встановлення залежностей

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Запуск

```powershell
flask run
```

Після запуску відкрийте http://127.0.0.1:8080/

## Структура

- `app.py` — основний Flask-додаток.
- `.flaskenv` — налаштування Flask для локального запуску.
- `requirements.txt` — залежності проєкту.
- `.gitignore` — файли, які Git не повинен відстежувати.

Під час наступних лабораторних робіт цей самий проєкт буде доповнюватися та змінюватися.
