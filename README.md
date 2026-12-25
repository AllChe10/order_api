# Order API

Учебный API заказов на FastAPI и PostgreSQL. Читает заказы и создаёт новые.

## Эндпоинты

| Метод | Путь | Что делает |
|---|---|---|
| `GET` | `/` | Проверка сервиса: возвращает `{"service": "order-api", "status": "ok"}` |
| `GET` | `/orders/{order_id}` | Возвращает заказ по `id`. Для несуществующего — `404`, для нечислового `id` — `422` |
| `POST` | `/orders` | Создаёт заказ и возвращает его с кодом `201` |

Тело `POST /orders`:

```json
{
  "title": "Кружка",
  "price": "499.00"
}
```

`title` — строка, `price` — число или строка с числом больше нуля. При невалидном теле FastAPI возвращает `422`. Новый заказ получает `status: "new"`, `id` и `created_at` от базы.

Ответ `POST /orders`:

```json
{
  "id": 2,
  "title": "Кружка",
  "price": 499.0,
  "status": "new",
  "created_at": "2026-12-25T12:00:00+07:00"
}
```

## Стек

- Python 3.14
- FastAPI
- PostgreSQL
- psycopg 3 (`psycopg[binary,pool]`)
- Pydantic
- python-dotenv
- pytest и httpx

## Установка

Из корня проекта в PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## База данных

Нужен запущенный PostgreSQL с двумя базами: рабочей `order_api` и тестовой `order_api_test`. Код таблицу не создаёт. В обеих базах должна быть таблица `public.orders`:

```sql
CREATE TABLE orders (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title text NOT NULL UNIQUE,
    price numeric NOT NULL CHECK (price >= 0),
    status text NOT NULL DEFAULT 'new'
        CHECK (status IN ('new', 'paid', 'cancelled')),
    created_at timestamptz NOT NULL DEFAULT now()
);
```

## Настройка

Параметры подключения хранятся в переменной `DATABASE` в файлах `.env` и `.env.test`. Оба файла исключены из Git.

`.env` — рабочая база:

```dotenv
DATABASE=postgresql://order_app:ПАРОЛЬ@localhost:5432/order_api
```

`.env.test` — тестовая база:

```dotenv
DATABASE=postgresql://order_app:ПАРОЛЬ@localhost:5432/order_api_test
```

Тесты загружают `.env.test` с `override=True`, поэтому переменная `DATABASE` из окружения не уводит их в рабочую базу.

## Запуск

PostgreSQL должен быть запущен. Затем:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --env-file .env
```

Сервис доступен на `http://127.0.0.1:8000`. Документация FastAPI — на `http://127.0.0.1:8000/docs`.

## Тесты

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

`conftest.py` поднимает приложение через `TestClient` и подключает его к `order_api_test`. На Windows клиент получает `asyncio.SelectorEventLoop`, потому что асинхронный psycopg не работает с `ProactorEventLoop`. Фикстуры создают заказ через API и удаляют его после теста, чтобы повторные запуски не упирались в `UNIQUE(title)`.

Текущий результат: `6 passed`.

## Структура

```text
main.py           FastAPI-приложение, пул соединений, эндпоинты
model.py          Pydantic-модель Order
conftest.py       загрузка .env.test, клиент и фикстуры для тестов
test_main.py      тесты API
requirements.txt  зависимости
```
