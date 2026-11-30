# Sports Activity Control

Локальна MVP-версія інформаційної системи контролю спортивної активності людини з веб-інтерфейсом і REST API.

Система дозволяє зареєструвати користувача, увійти, переглянути довідник вправ, створювати власні записи активності, фільтрувати їх, редагувати, видаляти й отримувати підсумки за день, тиждень, місяць або рік.

## Що реалізовано

- Реєстрація та вхід користувача.
- Bearer token для приватних endpoints.
- Простий веб-інтерфейс для браузера.
- Хешування паролів перед збереженням у пам'яті застосунку.
- Ізоляція записів між користувачами.
- Фіксований Exercise Catalog з `docs/exercise-catalog.md`.
- CRUD для activity entries.
- Розрахунок витрачених калорій за вправою та тривалістю.
- Валідація вправи, тривалості, дати та нотаток.
- Поточна дата визначається за `APP_TIMEZONE`.
- Фільтрація за датами й назвою вправи.
- Activity summary за `day`, `week`, `month`, `year`.
- Activity summary показує загальні хвилини й калорії.
- Єдиний JSON-формат помилок.

## Межі локальної версії

Дані зберігаються в пам'яті процесу. Після перезапуску локального сервера користувачі, токени й записи активності очищаються.

Docker, PostgreSQL, міграції, зовнішні інтеграції, logout, password recovery і видалення облікового запису не використовуються в цій версії.

## Вимоги

- Python 3.12.
- Додаткові Python-пакети не потрібні.

## Налаштування

Змінні середовища:

- `APP_TIMEZONE` задає часовий пояс для перевірки поточної дати. За замовчуванням використовується `UTC`.
- `APP_SECRET_KEY` задає секрет для підпису bearer tokens. Для локального запуску є стандартне значення.
- `APP_TOKEN_TTL_SECONDS` задає час життя token у секундах. За замовчуванням 86400.

PowerShell приклад:

```powershell
$env:APP_TIMEZONE = "Europe/Kyiv"
$env:APP_SECRET_KEY = "change-me-for-local-run"
```

## Запуск

З кореня проєкту:

```powershell
.\.venv\bin\python.exe -m src.app.main
```
Як альтернатива швидкого запуску (якщо встановлений Python3, працює на будь-якій ОС):

```powershell
python3 main.py  
```

Як альтернатива швидкого запуску + віртуальне середовище (працює на Windows):

```powershell
python -m venv venv

.\venv\Scripts\Activate.ps1
```

Веб-інтерфейс запускається на:

```text
http://127.0.0.1:8000/api/v1
```

Цю адресу можна відкрити в браузері. Через той самий інтерфейс доступні реєстрація, вхід, довідник вправ, записи активності та підсумки.

Ці адреси також відкривають веб-інтерфейс у браузері:

```text
http://127.0.0.1:8000/api/v1/exercises
http://127.0.0.1:8000/api/v1/activity-entries
http://127.0.0.1:8000/api/v1/activity-summary
```

REST API лишається приватним для JSON-запитів. Якщо звертатися до `/api/v1/exercises` або `/api/v1/activity-entries` як API без `Authorization: Bearer <token>`, відповідь буде `401 UNAUTHORIZED`. У браузері відкривається HTML-сторінка, яка після входу сама додає token до API-запитів.

Адреса `http://127.0.0.1:8000/api/v1/auth/register` у браузері відкриває веб-інтерфейс. API-реєстрація працює тільки як `POST`-запит із JSON body, приклад нижче.

## Швидка перевірка через PowerShell

Реєстрація:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/api/v1/auth/register `
  -ContentType "application/json" `
  -Body '{"login":"user12345","password":"secret-password"}'
```

Вхід:

```powershell
$login = Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/api/v1/auth/login `
  -ContentType "application/json" `
  -Body '{"login":"user12345","password":"secret-password"}'

$token = $login.access_token
```

Перегляд вправ:

```powershell
Invoke-RestMethod -Method Get `
  -Uri http://127.0.0.1:8000/api/v1/exercises `
  -Headers @{ Authorization = "Bearer $token" }
```

Створення запису активності:

```powershell
$today = Get-Date -Format "yyyy-MM-dd"

Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/api/v1/activity-entries `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body "{`"exercise_id`":`"EX-001`",`"duration_minutes`":30,`"performed_date`":`"$today`",`"notes`":`"Morning run`"}"
```

Список записів:

```powershell
Invoke-RestMethod -Method Get `
  -Uri "http://127.0.0.1:8000/api/v1/activity-entries?exercise_name=run" `
  -Headers @{ Authorization = "Bearer $token" }
```

Підсумок за день:

```powershell
Invoke-RestMethod -Method Get `
  -Uri "http://127.0.0.1:8000/api/v1/activity-summary?period=day&date=$today" `
  -Headers @{ Authorization = "Bearer $token" }
```

## Endpoints

Браузерні сторінки:

- `GET /api/v1`
- `GET /api/v1/exercises`
- `GET /api/v1/activity-entries`
- `GET /api/v1/activity-summary`
- `GET /api/v1/auth/register`
- `GET /api/v1/auth/login`

REST API:

Публічні:

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`

Приватні, потребують `Authorization: Bearer <access_token>`:

- `GET /api/v1/users/me`
- `GET /api/v1/exercises`
- `GET /api/v1/activity-entries`
- `POST /api/v1/activity-entries`
- `GET /api/v1/activity-entries/{entryId}`
- `PUT /api/v1/activity-entries/{entryId}`
- `DELETE /api/v1/activity-entries/{entryId}`
- `GET /api/v1/activity-summary`

## Тести

```powershell
.\.venv\bin\python.exe -m unittest tests.test_openapi_contract tests.test_rest_api_behavior -v
```

Поточний контрольний запуск:

```text
Ran 13 tests in 0.988s
OK
```

## Документація

- `spec/srs.md` містить вимоги.
- `spec/api.md` описує REST API contract.
- `spec/openapi.yaml` містить OpenAPI specification.
- `spec/traceability_matrix.md` зв'язує вимоги, тести, код і документи.
- `docs/exercise-catalog.md` містить фіксований довідник вправ.

## Запуск Sphinx-документації

З кореня проєкту:

```powershell
.\venv\Scripts\Activate.ps1
cd docs
.\make.bat html
```

Готова HTML-документація буде в `docs/build/html/index.html`.
