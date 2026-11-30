# REST API Specification

## Інформаційна система контролю спортивної активності людини

| Поле | Значення |
|---|---|
| Автор | user12345 |
| Дата | 2026-11-03 |
| Версія документа | 0.1 |
| Базова SRS | `spec/srs.md` v1.1 |
| OpenAPI specification | `spec/openapi.yaml` |
| Статус | Draft — API contract for documentation review |

---

## 1. Аналіз прогалин у поточній структурі документації

Після перегляду `spec/srs.md`, `spec/concept.md`, `spec/traceability_matrix.md`, `src/src.md`, `docs/exercise-catalog.md` і SDD-документів виявлено, що SRS описує поведінку системи, але не фіксує REST API як контракт між клієнтом і сервером.

Для переходу до реалізації бракувало таких пунктів:

1. Переліку функціональних вимог SRS, які повинні бути доступні через REST API.
2. Списку основних ресурсів предметної області в термінах API.
3. URI ресурсів і HTTP-методів для кожної операції.
4. Опису параметрів запиту, request body, response body і HTTP status codes для кожної API operation.
5. Схем даних для основних ресурсів.
6. Єдиного формату помилок API, щоб валідаційні та access-control помилки були однаково перевірювані тестами.
7. Зв'язку між суттєвими API operations і REQ-ID.
8. OpenAPI specification у форматі YAML.
9. Явного відображення out-of-scope вимог, для яких API operation не створюється.

Цей документ закриває ці прогалини на рівні специфікації. Він не додає вимог поза межами `spec/srs.md`.

---

## 2. Загальні правила API

| Пункт | Значення |
|---|---|
| Base path | `/api/v1` |
| Формат даних | JSON |
| Автентифікація | `Authorization: Bearer <access_token>` для всіх приватних endpoints |
| Дати | `YYYY-MM-DD` |
| Date range | `date_from` і `date_to` включні |
| Сортування activity entries | `performed_date desc`, потім `created_at desc` |
| Мова повідомлень API | English, відповідно до `REQ-NF-008` |
| Машинно читана специфікація | `spec/openapi.yaml` |

### 2.1 Browser UI для локального MVP

Локальна реалізація має браузерний HTML-інтерфейс поверх REST API. Якщо `GET`-запит до `/api/v1`, `/api/v1/exercises`, `/api/v1/activity-entries`, `/api/v1/activity-summary`, `/api/v1/auth/register` або `/api/v1/auth/login` надходить із заголовком `Accept: text/html`, сервер повертає HTML-сторінку веб-інтерфейсу.

Це не змінює REST API contract для JSON-клієнтів: приватні API operations надалі потребують `Authorization: Bearer <access_token>` і без валідного token повертають `401`.

### 2.2 Формат успішних відповідей

Успішні відповіді повертають JSON-об'єкт або JSON-масив без додаткової обгортки, якщо інше не зазначено в операції.

### 2.3 Формат помилок

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Duration minutes must be between 1 and 1440.",
    "details": [
      {
        "field": "duration_minutes",
        "reason": "out_of_range"
      }
    ]
  }
}
```

| Поле | Опис |
|---|---|
| `error.code` | Стабільний машинний код помилки |
| `error.message` | Англомовне повідомлення для користувача або клієнта |
| `error.details` | Необов'язковий список уточнень щодо полів або правил |

Типові коди помилок:

| HTTP status | `error.code` | Використання |
|---:|---|---|
| 400 | `BAD_REQUEST` | Некоректна комбінація query parameters |
| 401 | `UNAUTHORIZED` | Немає або недійсний access token |
| 403 | `FORBIDDEN` | Спроба доступу до чужого запису |
| 404 | `NOT_FOUND` | Ресурс не знайдено або не доступний користувачу |
| 405 | `METHOD_NOT_ALLOWED` | Метод не підтримується для цього endpoint |
| 409 | `CONFLICT` | Конфлікт унікальності, наприклад зайнятий login |
| 422 | `VALIDATION_ERROR` | Помилка валідації request body або query parameter |
| 500 | `INTERNAL_ERROR` | Неочікувана помилка сервера |

---

## 3. Функціональні вимоги SRS, доступні через REST API

| SRS ID | REST API покриття | API operation |
|---|---|---|
| `REQ-F-001` | Реєстрація користувача | `POST /auth/register` |
| `REQ-F-002` | Вхід користувача | `POST /auth/login` |
| `REQ-F-003` | Заборона доступу неавторизованим користувачам | Усі приватні endpoints повертають `401` без валідного token |
| `REQ-F-004` | Доступ лише до власних записів | Усі activity endpoints фільтрують дані за поточним користувачем |
| `REQ-F-005` | До входу доступні лише реєстрація та вхід | Публічними є тільки `POST /auth/register` і `POST /auth/login` |
| `REQ-F-006` | Logout, password recovery, account deletion не реалізуються | API operation не створюється |
| `REQ-F-010` | Додавання запису активності | `POST /activity-entries` |
| `REQ-F-011` | Обов'язкова вправа з довідника | `POST /activity-entries`, `PUT /activity-entries/{entryId}` |
| `REQ-F-012` | Обов'язкова кількість хвилин | `POST /activity-entries`, `PUT /activity-entries/{entryId}` |
| `REQ-F-013` | Обов'язкова дата виконання | `POST /activity-entries`, `PUT /activity-entries/{entryId}` |
| `REQ-F-014` | Блокування запису без вправи з довідника | `422` для create/update |
| `REQ-F-015` | Блокування тривалості поза `1..1440` | `422` для create/update |
| `REQ-F-016` | Блокування дати не поточного дня | `422` для create/update |
| `REQ-F-017` | Notes до 1000 символів | `POST /activity-entries`, `PUT /activity-entries/{entryId}` |
| `REQ-F-018` | Розрахунок витрачених калорій | `POST /activity-entries`, `PUT /activity-entries/{entryId}`, `GET /activity-entries`, `GET /activity-summary` |
| `REQ-F-020` | Список усіх власних записів | `GET /activity-entries` |
| `REQ-F-021` | Записи за період | `GET /activity-entries?date_from=&date_to=` |
| `REQ-F-022` | Пошук за назвою вправи без урахування регістру | `GET /activity-entries?exercise_name=` |
| `REQ-F-023` | Activity summary за день/тиждень/місяць/рік | `GET /activity-summary` |
| `REQ-F-024` | Структура відображення запису | Response `ActivityEntry` |
| `REQ-F-025` | Одночасна фільтрація за вправою і датою | `GET /activity-entries`, `GET /activity-summary` |
| `REQ-F-026` | Summary за вправами і загалом | Response `ActivitySummary` |
| `REQ-F-027` | Сортування списку | `GET /activity-entries` |
| `REQ-F-030` | Редагування власного запису | `PUT /activity-entries/{entryId}` |
| `REQ-F-031` | Видалення власного запису | `DELETE /activity-entries/{entryId}` |
| `REQ-F-032` | Блокування редагування/видалення чужого запису | `403` для чужих records |
| `REQ-F-033` | Однакові правила валідації create/update | `POST` і `PUT` activity entries |
| `REQ-F-034` | Остаточне видалення | `DELETE /activity-entries/{entryId}` |

---

## 4. Основні ресурси предметної області

| Resource | URI | Опис | SRS terms |
|---|---|---|---|
| Auth Session | `/auth/*` | Реєстрація і вхід користувача | `Authentication`, `Account` |
| Current User | `/users/me` | Дані поточного користувача | `User` |
| Exercise | `/exercises` | Фіксований довідник вправ | `Exercise`, `Exercise Catalog` |
| Activity Entry | `/activity-entries` | Запис активності користувача | `Activity Entry`, `Duration Minutes`, `Calories Burned`, `Performed Date`, `Notes` |
| Activity Summary | `/activity-summary` | Обчислений підсумок активності | `Activity Summary`, `Summary Period`, `Date Range` |

---

## 5. Data schemas

### 5.1 User

```json
{
  "id": "usr_123",
  "login": "user12345",
  "created_at": "2026-11-03T19:00:00Z",
  "updated_at": "2026-11-03T19:00:00Z"
}
```

### 5.2 AuthToken

```json
{
  "access_token": "jwt-token",
  "token_type": "bearer"
}
```

### 5.3 Exercise

```json
{
  "id": "EX-001",
  "name": "Running",
  "calories_per_minute": 10
}
```

### 5.4 ActivityEntry

```json
{
  "id": "act_123",
  "exercise": {
    "id": "EX-001",
    "name": "Running"
  },
  "duration_minutes": 30,
  "calories_burned": 300,
  "performed_date": "2026-11-03",
  "notes": "Morning run",
  "created_at": "2026-11-03T19:00:00Z",
  "updated_at": "2026-11-03T19:00:00Z"
}
```

`user_id` не повертається у звичайній відповіді, оскільки всі activity entries належать поточному автентифікованому користувачу.

### 5.5 ActivityEntryCreateRequest

```json
{
  "exercise_id": "EX-001",
  "duration_minutes": 30,
  "performed_date": "2026-11-03",
  "notes": "Morning run"
}
```

| Поле | Обов'язкове | Правило |
|---|---|---|
| `exercise_id` | Так | Має існувати в fixed Exercise Catalog |
| `duration_minutes` | Так | Integer від 1 до 1440 включно |
| `performed_date` | Так | Поточна дата в timezone `APP_TIMEZONE` |
| `notes` | Ні | String до 1000 символів; може бути порожнім |

`calories_burned` не передається в request body. Система обчислює значення як `duration_minutes * exercise.calories_per_minute`.

### 5.6 ActivityEntryUpdateRequest

```json
{
  "exercise_id": "EX-002",
  "duration_minutes": 45,
  "performed_date": "2026-11-03",
  "notes": ""
}
```

`PUT` вимагає повний body і застосовує ті самі правила, що й створення запису.

### 5.7 ActivitySummary

```json
{
  "period": "day",
  "date_from": "2026-11-03",
  "date_to": "2026-11-03",
  "exercise_name": "run",
  "total_minutes": 60,
  "total_calories": 600,
  "items": [
    {
      "exercise": {
        "id": "EX-001",
        "name": "Running",
        "calories_per_minute": 10
      },
      "total_minutes": 60,
      "total_calories": 600
    }
  ]
}
```

---

## 6. URI ресурсів і HTTP-методи

| Method | URI | Operation | Auth | SRS IDs |
|---|---|---|---|---|
| `POST` | `/api/v1/auth/register` | Register user | Public | `REQ-F-001`, `REQ-F-005`, `REQ-NF-001` |
| `POST` | `/api/v1/auth/login` | Login user | Public | `REQ-F-002`, `REQ-F-005` |
| `GET` | `/api/v1/users/me` | Get current user | Bearer token | `REQ-F-003`, `REQ-F-004` |
| `GET` | `/api/v1/exercises` | List exercise catalog | Bearer token | `REQ-F-011`, `REQ-F-014`, `REQ-NF-008` |
| `GET` | `/api/v1/activity-entries` | List own activity entries | Bearer token | `REQ-F-004`, `REQ-F-020`..`REQ-F-027` |
| `POST` | `/api/v1/activity-entries` | Create activity entry | Bearer token | `REQ-F-010`..`REQ-F-018` |
| `GET` | `/api/v1/activity-entries/{entryId}` | Get own activity entry | Bearer token | `REQ-F-004`, `REQ-F-024`, `REQ-F-032` |
| `PUT` | `/api/v1/activity-entries/{entryId}` | Update own activity entry | Bearer token | `REQ-F-018`, `REQ-F-030`, `REQ-F-032`, `REQ-F-033` |
| `DELETE` | `/api/v1/activity-entries/{entryId}` | Delete own activity entry | Bearer token | `REQ-F-031`, `REQ-F-032`, `REQ-F-034` |
| `GET` | `/api/v1/activity-summary` | Get own activity summary | Bearer token | `REQ-F-023`, `REQ-F-025`, `REQ-F-026` |

---

## 7. API operations

### 7.1 Register user

| Пункт | Значення |
|---|---|
| Method / URI | `POST /api/v1/auth/register` |
| Auth | Public |
| Query parameters | Немає |
| Request body | `login`, `password` |
| Success response | `201 Created`, body `User` |

Request body:

```json
{
  "login": "user12345",
  "password": "plain-password"
}
```

Status codes:

| Status | Причина |
|---:|---|
| 201 | Користувача створено |
| 409 | Login уже зайнятий |
| 422 | Некоректний request body |

### 7.2 Login user

| Пункт | Значення |
|---|---|
| Method / URI | `POST /api/v1/auth/login` |
| Auth | Public |
| Query parameters | Немає |
| Request body | `login`, `password` |
| Success response | `200 OK`, body `AuthToken` |

Request body:

```json
{
  "login": "user12345",
  "password": "plain-password"
}
```

Status codes:

| Status | Причина |
|---:|---|
| 200 | Вхід успішний |
| 401 | Неправильний login або password |
| 422 | Некоректний request body |

### 7.3 Get current user

| Пункт | Значення |
|---|---|
| Method / URI | `GET /api/v1/users/me` |
| Auth | Bearer token |
| Query parameters | Немає |
| Request body | Немає |
| Success response | `200 OK`, body `User` |

Status codes:

| Status | Причина |
|---:|---|
| 200 | Дані поточного користувача повернуто |
| 401 | Немає або недійсний token |

### 7.4 List exercise catalog

| Пункт | Значення |
|---|---|
| Method / URI | `GET /api/v1/exercises` |
| Auth | Bearer token |
| Query parameters | Немає |
| Request body | Немає |
| Success response | `200 OK`, array of `Exercise` |

Response body:

```json
[
  {
    "id": "EX-001",
    "name": "Running",
    "calories_per_minute": 10
  }
]
```

Status codes:

| Status | Причина |
|---:|---|
| 200 | Довідник вправ повернуто |
| 401 | Немає або недійсний token |

### 7.5 List own activity entries

| Пункт | Значення |
|---|---|
| Method / URI | `GET /api/v1/activity-entries` |
| Auth | Bearer token |
| Request body | Немає |
| Success response | `200 OK`, array of `ActivityEntry` |

Query parameters:

| Parameter | Required | Type | Опис |
|---|---|---|---|
| `date_from` | Ні | date | Початок включного діапазону |
| `date_to` | Ні | date | Кінець включного діапазону |
| `exercise_name` | Ні | string | Пошук входження назви вправи без урахування регістру |

Rules:

1. Якщо задано `date_from` без `date_to`, повертаються записи з `performed_date >= date_from`.
2. Якщо задано `date_to` без `date_from`, повертаються записи з `performed_date <= date_to`.
3. Якщо задано обидва параметри, `date_from` не може бути пізніше `date_to`.
4. Усі результати належать лише поточному користувачу.
5. Результати сортуються за `performed_date desc`, потім `created_at desc`.

Status codes:

| Status | Причина |
|---:|---|
| 200 | Список повернуто; порожній список повертається як `[]` |
| 400 | Некоректна комбінація query parameters |
| 401 | Немає або недійсний token |
| 422 | Некоректний формат query parameter |

### 7.6 Create activity entry

| Пункт | Значення |
|---|---|
| Method / URI | `POST /api/v1/activity-entries` |
| Auth | Bearer token |
| Query parameters | Немає |
| Request body | `ActivityEntryCreateRequest` |
| Success response | `201 Created`, body `ActivityEntry` |

Validation:

| Rule | Error status |
|---|---:|
| `exercise_id` має бути з fixed Exercise Catalog | 422 |
| `duration_minutes` має бути integer `1..1440` | 422 |
| `performed_date` має дорівнювати поточній даті в `APP_TIMEZONE` | 422 |
| `notes` не може перевищувати 1000 символів | 422 |

Status codes:

| Status | Причина |
|---:|---|
| 201 | Запис активності створено |
| 401 | Немає або недійсний token |
| 422 | Помилка валідації |

### 7.7 Get own activity entry

| Пункт | Значення |
|---|---|
| Method / URI | `GET /api/v1/activity-entries/{entryId}` |
| Auth | Bearer token |
| Path parameters | `entryId` |
| Request body | Немає |
| Success response | `200 OK`, body `ActivityEntry` |

Status codes:

| Status | Причина |
|---:|---|
| 200 | Запис повернуто |
| 401 | Немає або недійсний token |
| 403 | Запис існує, але належить іншому користувачу |
| 404 | Запис не знайдено |

### 7.8 Update own activity entry

| Пункт | Значення |
|---|---|
| Method / URI | `PUT /api/v1/activity-entries/{entryId}` |
| Auth | Bearer token |
| Path parameters | `entryId` |
| Query parameters | Немає |
| Request body | `ActivityEntryUpdateRequest` |
| Success response | `200 OK`, body `ActivityEntry` |

Validation:

1. Користувач може змінювати лише власний запис.
2. Request body повний, а не частковий.
3. Застосовуються ті самі правила валідації, що й для `POST /activity-entries`.

Status codes:

| Status | Причина |
|---:|---|
| 200 | Запис оновлено |
| 401 | Немає або недійсний token |
| 403 | Запис існує, але належить іншому користувачу |
| 404 | Запис не знайдено |
| 422 | Помилка валідації |

### 7.9 Delete own activity entry

| Пункт | Значення |
|---|---|
| Method / URI | `DELETE /api/v1/activity-entries/{entryId}` |
| Auth | Bearer token |
| Path parameters | `entryId` |
| Query parameters | Немає |
| Request body | Немає |
| Success response | `204 No Content` |

Validation:

1. Користувач може видаляти лише власний запис.
2. Видалення остаточне.
3. Підтвердження видалення через API не вимагається.
4. Видалений запис більше не повертається у списку та не враховується в summary.

Status codes:

| Status | Причина |
|---:|---|
| 204 | Запис остаточно видалено |
| 401 | Немає або недійсний token |
| 403 | Запис існує, але належить іншому користувачу |
| 404 | Запис не знайдено |

### 7.10 Get own activity summary

| Пункт | Значення |
|---|---|
| Method / URI | `GET /api/v1/activity-summary` |
| Auth | Bearer token |
| Request body | Немає |
| Success response | `200 OK`, body `ActivitySummary` |

Query parameters:

| Parameter | Required | Type | Опис |
|---|---|---|---|
| `period` | Так | enum | `day`, `week`, `month`, `year` |
| `date` | Так | date | Опорна дата для обчислення періоду |
| `exercise_name` | Ні | string | Пошук входження назви вправи без урахування регістру |

Period rules:

| `period` | Як визначається `date_from` / `date_to` |
|---|---|
| `day` | `date` .. `date` |
| `week` | Monday-Sunday календарного тижня, що містить `date` |
| `month` | Перший .. останній день календарного місяця `date` |
| `year` | `YYYY-01-01` .. `YYYY-12-31` для року `date` |

Status codes:

| Status | Причина |
|---:|---|
| 200 | Summary повернуто; якщо записів немає, `total_minutes` дорівнює `0`, `items` дорівнює `[]` |
| 401 | Немає або недійсний token |
| 422 | Некоректний або відсутній query parameter |

---

## 8. Операції, які не створюються в поточній версії

| SRS ID | Не створювати API operation | Причина |
|---|---|---|
| `REQ-F-006` | `POST /auth/logout` | Вихід із системи out of scope |
| `REQ-F-006` | `POST /auth/password-recovery` | Відновлення пароля out of scope |
| `REQ-F-006` | `DELETE /users/me` | Видалення облікового запису out of scope |
| `REQ-NF-003`, `REQ-NF-004` | Performance-specific endpoints або tuning metrics | Вимоги відкладені для наступної ітерації |

---

## 9. Відкриті уточнення для майбутньої ітерації

1. Формат `id` у реалізації може бути UUID, integer або prefixed string, але API має повертати стабільний string-compatible identifier.
2. Мінімальні правила для `login` і `password` у SRS поки не деталізовані; до уточнення API фіксує лише наявність цих полів.
3. Пагінація списку activity entries не описана в SRS і не додається в поточний API contract.
4. Partial update через `PATCH` не описаний у SRS і не додається в поточний API contract.
