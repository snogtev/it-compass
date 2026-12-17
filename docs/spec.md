# IT Compass — Спецификация

## Общая информация

* **Автор документа:** Степан Ногтев
* **Тип разработки:** Greenfield
* **Состояние проекта:** Частичная реализация
* **Архитектура:** Клиент-серверный монолит
* **Технологический стек:**
  * **Backend:** Python, FastAPI, SQLAlchemy, Alembic
  * **База данных:** PostgreSQL
  * **Frontend:** HTML, CSS, JavaScript, D3.js
  * **Инфраструктура:** Docker
* **Связанные документы:**
  * [`GLOSSARY.md`](./GLOSSARY.md) — глоссарий
  * [`scoring-methodology.md`](./scoring-methodology.md) — методология скоринга

## Краткое описание

Веб-приложение для расчёта рейтинга российских регионов для ИТ-специалистов с учётом их грейда на основе объективных метрик. Помогает ИТ-специалистам выбрать регион для жизни и работы.

## Анализ предметной области

### Проблематика

* **Основной пользователь:** Российские ИТ-специалисты, выбирающие регион для работы и жизни.
* **Ключевая проблема:** Большинство ИТ-вакансий в России (около 65%) приходится на офисный формат работы[^1], что делает выбор региона проживания фактором, напрямую влияющим на карьерные перспективы.

### Цели проекта

* **Ценностное предложение:** Прозрачный рейтинг регионов на основе измеримых метрик, персонализированный по грейду.
* **Бизнес-цель:** Отсутствует — учебный проект.

### Целевая аудитория

Целевая аудитория проекта сегментирована по грейду:

| Сегмент | Цель релокации | Сложности релокации |
| :------ | :------------- | :------------------ |
| **Абитуриент** | Поступить в ведущее образовательное учреждение и попасть в IT-среду | Высокая конкуренция среди поступающих, дорогое жильё, оторванность от семьи |
| **Стажёр** | Пройти стажировку и получить первый коммерческий опыт | Стажировка ограничена по длительности, отсутствие гарантии трудоустройства, низкий уровень оплаты труда |
| **Junior** | Закрепиться в профессии и выйти на стабильный доход | Небольшой опыт и отсутствие финансовой подушки — сложно пережить резкую потерю работы |
| **Middle** | Повысить доход и улучшить условия жизни | Есть что терять: текущая работа и быт, в то время как рост дохода на новом месте не гарантирован |
| **Senior** | Обеспечить семью и выйти на высокий уровень жизни | Переезд затрагивает партнёра и детей: партнёру искать работу заново, детям — менять детский сад или школу |

### Ограниченные контексты

| Подсистема | За что отвечает | Ключевые понятия |
| :--------- | :-------------- | :--------------- |
| Источники данных | Сбор и проверка метрик | `regions`, `grades`, `raw_metric_records`, `metrics` |
| Рейтинг регионов | Нормализация сырых записей метрик, расчёт рейтинга регионов и отображение на сайте | `regions`, `metrics`, `grades`, `weights`, `normalized_metric_records`, `region_ratings` |

### Ключевые рабочие процессы

Обновление данных в системе построено по паттерну **ELT (Extract, Load, Transform)**: сырые записи метрик сначала загружаются в БД без изменений (Этап 1), а затем валидируются (Этап 2) и трансформируются в рейтинг регионов (Этап 3):

| Процесс | Что запускает | Основные шаги |
| :------ | :------------ | :------------ |
| **1. Импорт сырых записей метрик** | Консольный скрипт (Этап 1) | **1.** Полностью очистить старые записи в таблице `raw_metric_records`, если таковые имеются → **2.** Скачать CSV-версию Google Таблицы с сырыми данными по ссылке → **3.** Считать строки из файла и сохранить в таблицу `raw_metric_records`. |
| **2. Валидация и нормализация** | Консольный скрипт (Этап 2, автоматически после Этапа 1) | **1.** Считать все сырые записи метрик из `raw_metric_records` → **2.** Проверить названия регионов и метрик по справочникам `regions` и `metrics` → **3.** Конвертировать сырые записи метрик в числа и нормализовать их в баллы от 1.0 до 10.0 (в случае отсутствия данных присвоить балл 0.0) → **4.** Записать результат в таблицу `normalized_metric_records`. |
| **3. Расчёт итогового рейтинга** | Консольный скрипт (Этап 3, автоматически после Этапа 2) | **1.** Считать нормализованные записи метрик из `normalized_metric_records` → **2.** Рассчитать итоговый рейтинг для каждого региона на основе весов из таблицы `weights` (если итоговый рейтинг меньше 1, то округлить до 1) → **3.** Сохранить финальный результат в таблицу `region_ratings`. |
| **4. Просмотр рейтинга с фильтрацией** | Открытие сайта | **1.** Выбрать грейд из `grades` → **2.** Получить из БД рейтинг регионов из `region_ratings` → **3.** Отобразить данные на сайте. |

## Проектирование базы данных (Концептуальный и логический этапы)

> **Примечание:** База данных спроектирована под СУБД **PostgreSQL**.

### Сущности и атрибуты

#### Справочные сущности

##### Округи (districts)

| Поле | Тип данных | Ограничения | Описание |
| :--- | :--------- | :---------- | :--- |
| `id` | integer | PK, IDENTITY | Первичный ключ (автоинкремент) |
| `name` | text | NOT NULL, UNIQUE | Название округа |
| `slug` | text | NOT NULL, UNIQUE | Человекопонятный URL |

##### Регионы (regions)

| Поле | Тип данных | Ограничения | Описание |
| :--- | :--------- | :---------- | :------- |
| `id` | integer | PK, IDENTITY | Первичный ключ, генерируется автоматически |
| `district_id` | integer | FK, NOT NULL | ID округа из сущности `districts` |
| `name` | text | NOT NULL, UNIQUE | Название региона |
| `slug` | text | NOT NULL, UNIQUE | Человекопонятный URL |
| `population` | integer | NOT NULL | Население |
| `median_salary` | integer | NULL | Медианная зарплата ИТ-специалиста |

##### Метрики (metrics)

| Поле | Тип данных | Ограничения | Описание |
| :--- | :--------- | :---------- | :------- |
| `id` | integer | PK, IDENTITY | Первичный ключ, генерируется автоматически |
| `slug` | text | NOT NULL, UNIQUE | Человекопонятный URL |
| `name` | text | NOT NULL, UNIQUE | Название метрики |
| `is_graded` | boolean | NOT NULL | Разделяется ли метрика по грейдам |
| `direction` | direction (ENUM) | NOT NULL | Направление метрики (`forward`, `backward`) |

##### Грейды (grades)

| Поле | Тип данных | Ограничения | Описание |
| :--- | :--------- | :---------- | :------- |
| `id` | integer | PK, IDENTITY | Первичный ключ, генерируется автоматически |
| `name` | text | NOT NULL, UNIQUE | Название грейда |
| `slug` | text | NOT NULL, UNIQUE | Человекопонятный URL |

##### Веса (weights)

| Поле | Тип данных | Ограничения | Описание |
| :--- | :--------- | :---------- | :--- |
| `id` | integer | PK, IDENTITY | Первичный ключ, генерируется автоматически |
| `grade_id` | integer | FK, NOT NULL | ID грейда из сущности `grades` |
| `metric_id` | integer | FK, NOT NULL | ID метрики из сущности `metrics` |
| `weight` | numeric(3,2) | NOT NULL, CHECK (weight >= 0.00 AND weight <= 1.00) | Вес метрики |

* **Ограничение таблицы:** UNIQUE (`grade_id`, `metric_id`).

#### Транзакционные сущности

##### Сырые записи метрик (raw_metric_records)

| Поле | Тип данных | Ограничения | Описание |
| :--- | :--------- | :---------- | :--- |
| `id` | integer | PK, IDENTITY | Первичный ключ, генерируется автоматически |
| `raw_region_name` | text | NOT NULL | Название региона из CSV |
| `raw_metric_name` | text | NOT NULL | Название метрики из CSV |
| `raw_grade_name` | text | NULL | Название грейда из CSV |
| `raw_value` | text | NULL | Значение метрики из CSV |

##### Нормализованные записи метрик (normalized_metric_records)

| Поле | Тип данных | Ограничения | Описание |
| :--- | :--------- | :---------- | :--- |
| `id` | integer | PK, IDENTITY | Первичный ключ, генерируется автоматически |
| `region_id` | integer | FK, NOT NULL | ID региона из сущности `regions` |
| `metric_id` | integer | FK, NOT NULL | ID метрики из сущности `metrics` |
| `grade_id` | integer | FK, NULL | ID грейда из сущности `grades` |
| `value` | numeric(10,1) | NULL | Валидированное числовое значение |
| `normalized_score` | numeric(3,1) | NOT NULL, CHECK (normalized_score >= 0.0 AND normalized_score <= 10.0) | Нормализованная запись метрики |

* **Ограничение таблицы:** UNIQUE NULLS NOT DISTINCT (`region_id`, `metric_id`, `grade_id`).

##### Итоговые рейтинги (region_ratings)

| Поле | Тип данных | Ограничения | Описание |
| :--- | :--------- | :---------- | :--- |
| `id` | integer | PK, IDENTITY | Первичный ключ, генерируется автоматически |
| `region_id` | integer | FK, NOT NULL | Связь со справочником `regions` |
| `grade_id` | integer | FK, NOT NULL | Связь со справочником `grades` |
| `total_score` | numeric(3,1) | NOT NULL, CHECK (total_score >= 1.0 AND total_score <= 10.0) | Итоговый рейтинг региона для конкретного грейда |

* **Ограничение таблицы:** UNIQUE (`region_id`, `grade_id`).

### ER-диаграмма

```mermaid
erDiagram
    districts ||--o{ regions : "объединяет"
    regions ||--o{ normalized_metric_records : "имеет"
    metrics ||--o{ normalized_metric_records : "находится в"
    grades |o--o{ normalized_metric_records : "уточняет"
    regions ||--o{ region_ratings : "имеет"
    grades ||--o{ region_ratings : "определяет"
    grades ||--o{ weights : "корректирует"
    metrics ||--o{ weights : "используется в"

    districts {
        integer id PK "IDENTITY"
        text name "NOT NULL, UNIQUE"
        text slug "NOT NULL, UNIQUE"
    }

    regions {
        integer id PK "IDENTITY"
        text name "NOT NULL, UNIQUE"
        integer district_id FK "NOT NULL"
        text slug "NOT NULL, UNIQUE"
        integer population "NOT NULL"
        integer median_salary "NULL"

    }

    metrics {
        integer id PK "IDENTITY"
        text name "NOT NULL, UNIQUE"
        text slug "NOT NULL, UNIQUE"
        boolean is_graded "NOT NULL"
        direction direction "NOT NULL"
    }

    grades {
        integer id PK "IDENTITY"
        text name "NOT NULL, UNIQUE"
        text slug "NOT NULL, UNIQUE"
    }

    raw_metric_records {
        integer id PK "IDENTITY"
        text raw_region_name "NOT NULL"
        text raw_metric_name "NOT NULL"
        text raw_grade_name "NULL"
        text raw_value "NULL"
    }

    normalized_metric_records {
        integer id PK "IDENTITY"
        integer region_id FK "NOT NULL"
        integer metric_id FK "NOT NULL"
        integer grade_id FK "NULL"
        numeric_10_1 value "NULL"
        numeric_3_1 normalized_score "NOT NULL, CHECK 0.0..10.0"
    }

    region_ratings {
        integer id PK "IDENTITY"
        integer region_id FK "NOT NULL"
        integer grade_id FK "NOT NULL"
        numeric_3_1 total_score "NOT NULL, CHECK 1.0..10.0"
    }

    weights {
        integer id PK "IDENTITY"
        integer grade_id FK "NOT NULL"
        integer metric_id FK "NOT NULL"
        numeric_3_2 weight "NOT NULL, CHECK 0.0..1.0"
    }
```

## Примечания

[^1]: [I квартал 2026: вакансий меньше, но работать некому - Исследовательский центр портала SuperJob.ru](https://www.superjob.ru/research/articles/115719/i-kvartal-2026/)
