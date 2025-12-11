# Стартовый шаблон Telegram-бот на aiogram

## Возможности

- Регистрация пользователей через номер телефона
- Экспорт базы данных в CSV
- Административная панель

## Технологии

- **aiogram** - асинхронный фреймворк для Telegram Bot API
- **SQLAlchemy** - ORM для работы с базой данных
- **PostgreSQL** - база данных
- **Alembic** - миграции базы данных
- **APScheduler** - планировщик задач для автоматических рассылок
- **pytz** - работа с часовыми поясами

## Настройка

### 1. Установите зависимости

#### Устатовить пакетный менеджер `poetry`
```bash
curl -sSL https://install.python-poetry.org | python3 -
# ИЛИ
pip install poetry

# Проверка версии
poetry --version
```

#### Установка зависимостей
```bash
poetry install
```

### 2. Настройте переменные окружения

Скопируйте `./env/.env.template` в `./env/.env` и заполните данные:

```bash
cp ./env/.env.template ./env/.env
```

Отредактируйте `../env/env`:

```env
BOT_TOKEN_TELEGRAM="ваш_токен_бота_от_BotFather"
DATABASE_URL_POSTGRESQL="postgresql+asyncpg://user:password@localhost:5432/advent_bot"
ADMIN_IDS_TELEGRAM="ваш_telegram_id,другой_admin_id"
TIMEZONE="по-умолчанию Europe/Moscow"
SCHEDULER_CHECK_INTERVAL="частота запуска задач(в секундах) по-умолчанию 60"
```

### 3. Миграции
#### Если еще нет миграций, то выполнить
_миграции хранятся в `./alembic/version/`_
```bash
alembic revision --autogenerate -m "Initial migration"
```
#### Применить миграции
```bash
alembic upgrade head
```

### 8. Запустите бота

```bash
python main.py
```

