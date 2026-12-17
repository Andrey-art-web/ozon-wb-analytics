# Ozon/WB Analytics — прототип управленческой аналитики

Прототип внутренней системы управленческой аналитики для товарного бизнеса на маркетплейсах **Ozon** и **Wildberries**.

## 🚀 Стек
- **Backend:** Python 3.13, FastAPI, SQLAlchemy, SQLite.
- **Frontend:** React (Vite), Axios.
- **Тесты:** pytest.

## 📦 Как запустить

### Backend
```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
Swagger: http://127.0.0.1:8000/docs

Frontend
bash
cd frontend
npm install
npm run dev
Открыть: http://localhost:5173

Тесты
bash
pytest backend/tests/test_fifo.py -v
Задание №1. Архитектура и структура данных
Основные сущности
Сущность	Назначение
products	Товар (внутренний SKU)
marketplace_sku	Идентификаторы товара на Ozon/WB
purchases	Поступления
sales	Продажи
expenses	Расходы (комиссия, логистика, реклама)
fifo_layers	Очередь FIFO для расчёта себестоимости
ER-диаграмма (Mermaid)












SQL-структура БД
sql
CREATE TABLE products (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL
);

CREATE TABLE marketplace_sku (
  id INTEGER PRIMARY KEY,
  product_id INTEGER REFERENCES products(id),
  marketplace TEXT CHECK(marketplace IN ('ozon', 'wb')),
  external_sku TEXT NOT NULL,
  UNIQUE(marketplace, external_sku)
);

CREATE TABLE purchases (
  id INTEGER PRIMARY KEY,
  product_id INTEGER REFERENCES products(id),
  date DATE NOT NULL,
  quantity INTEGER NOT NULL,
  unit_cost NUMERIC(10,2) NOT NULL
);

CREATE TABLE sales (
  id INTEGER PRIMARY KEY,
  product_id INTEGER REFERENCES products(id),
  marketplace_sku_id INTEGER REFERENCES marketplace_sku(id),
  marketplace TEXT,
  date DATE NOT NULL,
  quantity INTEGER NOT NULL,
  unit_price NUMERIC(10,2) NOT NULL
);

CREATE TABLE expenses (
  id INTEGER PRIMARY KEY,
  sale_id INTEGER REFERENCES sales(id),
  marketplace TEXT,
  commission NUMERIC(10,2),
  logistics NUMERIC(10,2),
  ads NUMERIC(10,2)
);

CREATE TABLE fifo_layers (
  id INTEGER PRIMARY KEY,
  product_id INTEGER REFERENCES products(id),
  purchase_id INTEGER REFERENCES purchases(id),
  remaining_qty INTEGER NOT NULL,
  unit_cost NUMERIC(10,2) NOT NULL
);
Логика связей
Поступление создаёт слой в fifo_layers.

Продажа списывает слои FIFO.

Расходы привязаны к продаже и площадке.

Отчёт агрегирует выручку, расходы и прибыль.

Интеграция с API Ozon/WB
Ozon: Seller API (Client ID + API Key), методы /v1/product/list, /v2/posting/fbo/list.

Wildberries: API с токеном, методы /api/v3/orders, /api/v3/sales.

Организация: Celery + Redis для периодической загрузки, raw_api_logs для аудита, идемпотентность по operation_id.

Расширяемость
Новые модули — отдельные таблицы и API-эндпоинты.

Паттерн «репозиторий» для доступа к данным.

AI-агенты — отдельный сервис, доступ к данным по API.

Задание №2. Работающий прототип
Что реализовано
Учёт поступлений, продаж, расходов.

Расчёт себестоимости FIFO.

Остатки товаров и их стоимость.

Выручка, расходы, прибыль, количество продаж.

Фильтр по площадке (Ozon / WB).

Добавление товара, поступления, продажи через API и React-интерфейс.

SQL-запрос для отчёта.

2 теста: FIFO и расчёт прибыли.

Эндпоинты
POST /products

POST /purchases

POST /sales

POST /expenses

GET /report?start=&end=&marketplace=

GET /stock

SQL-запрос для отчёта
sql
SELECT 
    s.marketplace,
    SUM(s.quantity * s.unit_price) AS revenue,
    SUM(e.commission + e.logistics + e.ads) AS expenses,
    SUM(s.quantity * s.unit_price) - SUM(e.commission + e.logistics + e.ads) AS profit
FROM sales s
LEFT JOIN expenses e ON e.sale_id = s.id
GROUP BY s.marketplace
ORDER BY profit DESC;
Тесты
test_fifo: проверка списания по FIFO.

test_profit: проверка выручки, расходов и прибыли.

Задание №3. Развитие системы и эксплуатация
1. Интеграции
Автополучение: Celery + Redis, cron, API-клиенты Ozon/WB.

Повторные операции: идемпотентность по operation_id.

Изменения задним числом: версионирование, пересчёт FIFO и финансов.

Полнота данных: сверка raw_api_logs с БД, алерты.

2. Производительность
Проверить план запроса (EXPLAIN), индексы, объём данных.

Индексы на date, product_id, marketplace.

Материализованные представления, кэш Redis, пагинация.

3. Стабильность
Unit + integration тесты (pytest).

CI/CD (GitHub Actions): линтеры, тесты, сборка, деплой.

Миграции (Alembic), бэкапы, health-check, rollback.

Валидация данных, алерты на аномалии.

4. Работа с ИИ
Инструменты: ChatGPT / Ofox, GitHub Copilot.

Организация: постановка задачи, проверка результата, тесты.

Самостоятельные решения: стек, FIFO, структура БД.

Ошибки ИИ: неверные формулы, устаревшие API — исправлял вручную.

5. Самостоятельная постановка задач
Не предусмотрено: налоги, общехозяйственные расходы, возвраты, несколько складов.

Улучшения:

Учёт возвратов и корректировок.
Ролевой доступ.
Алерты на аномалии (резкий рост расходов, падение маржи).