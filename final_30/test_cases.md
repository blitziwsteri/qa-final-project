# Матрица требований и тест-кейсов

Область проверки включает 16 сценариев. В повторном прогоне 13.12.2026 успешно выполнены все 16. Для авторизации использована публичная демонстрационная учётная запись из документации DummyJSON. Для проверок без токена и с неверным токеном создавался отдельный HTTP-клиент без cookies.

| ID | Проверка | Шаги / вход | Ожидаемый результат | Результат повторного прогона |
|---|---|---|---|---|
| TC01 | Страница Auth | GET /docs/auth | 200, HTML, Auth | Пройден |
| TC02 | Страница Users | GET /docs/users | 200, HTML, Users | Пройден |
| TC03 | Страница Products | GET /docs/products | 200, HTML, Products | Пройден |
| TC04 | Вход | POST /auth/login, демо-логин | 200, accessToken, refreshToken, username | Пройден |
| TC05 | Неверный пароль | POST /auth/login, неверный пароль | 400/401, без accessToken | Пройден |
| TC06 | Профиль | GET /auth/me, Bearer токен | 200, username emilys | Пройден |
| TC07 | Без токена | GET /auth/me, чистый клиент | 401 | Пройден |
| TC08 | Неверный токен | GET /auth/me, Bearer invalid | 401 | Пройден |
| TC09 | Обновление токена | POST /auth/refresh, refreshToken | 200, оба токена | Пройден |
| TC10 | Карточка пользователя | GET /users/1 | 200, id=1, firstName заполнено | Пройден |
| TC11 | Добавление пользователя | POST /users/add, QA Demo, age=21 | 200/201, id, firstName QA | Пройден |
| TC12 | Редактирование | PUT /users/1, lastName=QA-Demo | 200, новое значение | Пройден |
| TC13 | Карточка товара | GET /products/1 | 200, id=1, price>0 | Пройден |
| TC14 | Категории | GET /products/categories | 200, список с beauty | Пройден |
| TC15 | Фильтр | GET /products/category/beauty | 200, непустой список, все category=beauty | Пройден |
| TC16 | Список товаров | GET /products | 200, массив, total ≥ число элементов >0 | Пройден |

В первом прогоне TC08 прервался до HTTP-ответа из-за сброса TLS-соединения. При повторе получен ожидаемый HTTP 401.
