# НикФайндер — Telegram-бот поиска юзернеймов

Проверяет доступность ника на площадках: Telegram, Instagram, TikTok, X, YouTube, Reddit, ВКонтакте.

## Команды
- `/check ник` — проверка (можно несколько: `/check mira wave`)
- `/free база` — подобрать варианты, свободные везде
- просто отправь ник текстом

## Как запустить локально
```
pip install -r requirements.txt
export BOT_TOKEN=123456:AA...
python username_bot.py
```

## Как задеплоить (GitHub Actions)
Токен хранится в секрете репозитория `BOT_TOKEN` (Settings -> Secrets and variables -> Actions).
Workflow запускается вручную (workflow_dispatch) и по расписанию каждые 5 часов.
Один запуск Actions живёт до 6 часов — для постоянной работы запусти его вручную.

## Ограничения
Проверка идёт по публичным страницам без авторизации. Instagram/TikTok/X могут
отдавать «не удалось проверить» — это защита от блокировок, не поломка.
