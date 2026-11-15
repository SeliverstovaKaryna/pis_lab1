# API contract update

## Інформаційна система контролю спортивної активності людини

| Поле | Значення |
|---|---|
| Автор | user12345 |
| Дата | 2026-11-03 |
| Базова SRS | `spec/srs.md` v1.1 |
| Артефакт | `spec/api.md` |
| Статус | Draft |

---

## 1. Причина зміни

Під час підготовки документації до реалізації виявлено, що SRS описує функціональну поведінку системи, але не містить REST API contract.

Для виконання поточного документаційного завдання потрібно було явно зафіксувати:

1. Які функціональні вимоги SRS доступні через REST API.
2. Основні ресурси предметної області.
3. URI ресурсів і HTTP-методи.
4. Query parameters, request body, response body і HTTP status codes для кожної API operation.

---

## 2. Виконана зміна

Додано `spec/api.md`, який описує:

1. Загальні правила API, base path `/api/v1`, JSON-формат і Bearer authentication.
2. Єдиний формат помилок API.
3. Покриття функціональних вимог SRS через API operations.
4. Основні ресурси: Auth Session, Current User, Exercise, Activity Entry, Activity Summary.
5. Data schemas для User, AuthToken, Exercise, ActivityEntry, create/update requests і ActivitySummary.
6. Повний перелік URI та HTTP-методів.
7. Деталі кожної API operation: parameters, request body, response і status codes.
8. Out-of-scope operations, які не повинні з'являтися в поточній версії.

Оновлено `spec/traceability_matrix.md`, щоб `spec/api.md` був зазначений серед артефактів простежуваності.

---

## 3. Межі зміни

Код не змінювався. Зміна стосується лише документації та не розширює обсяг SRS.
