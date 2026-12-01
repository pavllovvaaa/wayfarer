# Wayfarer - Travel Planning API

**Wayfarer** - REST API для планирования путешествий и совместного управления поездками. Проект разработан на Python с использованием FastAPI и PostgreSQL.

API позволяет создавать поездки, планировать маршруты и расписание, управлять бюджетом, приглашать участников и получать дополнительную информацию о погоде.

## Технологии

- **Python 3.14**, FastAPI
- **PostgreSQL 17** - база данных
- **SQLAlchemy 2.x** - ORM
- **Alembic** - миграции базы данных
- **Pydantic** - валидация данных
- **JWT, PyJWT** - аутентификация и авторизация
- **pwdlib, Argon2** - хеширование паролей
- **HTTPX** - асинхронные HTTP-запросы
- **Pytest** - автоматизированное тестирование
- **Docker, Docker Compose** - контейнеризация

## Основной функционал

- **Пользователи:** регистрация, авторизация, JWT-токены и управление профилем.
- **Поездки:** CRUD-операции, поиск, фильтрация и сортировка.
- **Совместная работа:** приглашение участников, управление ролями и проверка прав доступа.
- **Маршруты и расписание:** создание маршрутов и планирование активностей по датам.
- **Бюджет:** учёт расходов, статистика и конвертация валют (EUR, USD, RUB).
- **Комментарии и избранное:** взаимодействие пользователей с поездками.
- **Погода:** получение текущей погоды по городу через Open-Meteo.

## Архитектура

Проект разделён на отдельные модули по функциональным областям:

```text
app/
├── budget/          # Расходы, статистика, валюты
├── comments/        # Комментарии
├── core/            # Общие настройки и база данных
├── favorites/       # Избранное
├── itinerary/       # Расписание поездок
├── trips/           # Поездки и маршруты
├── trip_members/    # Участники и приглашения
├── users/           # Пользователи и аутентификация
├── weather/         # Интеграция с Open-Meteo
└── main.py          # Точка входа приложения

migrations/          # Миграции Alembic
tests/               # Автоматизированные тесты
```

## API

Основные группы эндпоинтов:

| Группа | Основные маршруты |
|---|---|
| Аутентификация | `/auth/register`, `/auth/login`, `/auth/me` |
| Поездки | `/trips/` |
| Маршруты | `/trips/{trip_id}/routes/` |
| Расписание | `/trips/{trip_id}/itinerary/` |
| Расходы и бюджет | `/trips/{trip_id}/expenses/` |
| Участники | `/trips/{trip_id}/members/` |
| Приглашения | `/trips/{trip_id}/invitations/`, `/invitations/`, `/invitations/{invitation_id}/accept`, `/invitations/{invitation_id}/decline` |
| Комментарии | `/comments/{trip_id}`, `/comments/{comment_id}` |
| Избранное | `/favorites/` |
| Погода | `/weather/{city}` |

Интерактивная документация API доступна через Swagger UI по адресу `/docs`.

## Запуск через Docker

### 1. Клонировать репозиторий

```bash
git clone <repository-url>
cd wayfarer
```

### 2. Создать файл `.env`

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=wayfarer
SECRET_KEY=your_secret_key
```

### 3. Запустить базу данных

```bash
docker compose up -d db
```

### 4. Применить миграции

```bash
docker compose run --rm app python -m alembic upgrade head
```

### 5. Запустить приложение

```bash
docker compose up -d app
```

После запуска:
- API: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`

## Тестирование

Запуск всех автоматизированных тестов:

```bash
pytest
```

Запуск с отчётом о покрытии:

```bash
pytest --cov=app
```

Для тестирования используется отдельная конфигурация базы данных.

---

**Wayfarer** - учебный backend-проект для портфолио Junior Python Backend Developer, демонстрирующий работу с REST API, реляционной базой данных, аутентификацией, миграциями, внешними сервисами, Docker и автоматизированными тестами.