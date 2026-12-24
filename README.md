# БОРСИН.

Персональный сайт Александра Борсина на Django и SQLite.

## Локальный запуск

Нужен Python 3.11 или новее. Выполните команды из корня проекта.

### Windows PowerShell

```powershell
python -m venv .venv
$projectPython = ".venv/Scripts/python.exe"
& $projectPython -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = & $projectPython -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
$env:DJANGO_DEBUG = "1"
& $projectPython manage.py migrate
& $projectPython manage.py createsuperuser
& $projectPython manage.py runserver
```

### macOS и Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(.venv/bin/python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
export DJANGO_DEBUG=1
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

Главная доступна по адресу [127.0.0.1:8000](http://127.0.0.1:8000/). Для входа в [Django Admin](http://127.0.0.1:8000/admin/) используйте созданную учётную запись.

Переменные окружения действуют в текущем терминале. В новом терминале повторите их настройку перед запуском. Смена секретного ключа завершит прежние сеансы.

## Публикации

1. Создайте заметку или проект в Django Admin. Вставьте готовый Markdown из Obsidian и сохраните черновик.
2. Откройте черновик и загрузите обложку в разделе «Изображения». Снимите отметку «Сделать обложкой» для вставки изображения в текст.
3. Проверьте оформление через «Предпросмотр». Укажите теги, размер карточки и при необходимости ссылку на видео.
4. Выберите статус «Опубликовано» и сохраните. Опубликованному проекту можно назначить отметку «Избранный проект».

Для просмотра демонстрационной ленты до первой публикации запустите сервер с `DJANGO_DEMO_CONTENT=1`.

## Развёртывание

[Инструкция для Docker Compose, CI и резервного копирования](docs/DEPLOYMENT.md). [Ход работ](docs/ROADMAP.md).

## Проверки

Остановите сервер и выполните в том же терминале.

```powershell
& $projectPython manage.py check
& $projectPython manage.py test
```

На macOS и Linux используйте `.venv/bin/python` вместо `& $projectPython`.
