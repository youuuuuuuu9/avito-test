# README — Avito QA Internship — Task 2.1

## Требования
- Python 3.11+
- Интернет‑доступ к https://qa-internship.avito.com

## Установка
python -m venv .venv  
#Linux: . .venv/bin/activate 
#Windows: .venv\Scripts\activate  
pip install -r requirements.txt

## Переменные окружения
- HOST — базовый URL сервиса; по умолчанию https://qa-internship.avito.com

## Запуск тестов
pytest -q

## Что проверяют тесты

- POST /api/1/item (TC-API-001):  
  - Отправка валидного объявления с полями `sellerID`, `name`, `price`, `statistics`.  
  - Проверка кода ответа 200 и наличия поля `status` со строкой вида "Сохранили объявление - \<uuid\>", из которой можно извлечь идентификатор объявления.

- Создание объявления и получение по id (TC-API-002):  
  - Создание объявления через POST /api/1/item, извлечение `id` из поля `status`.  
  - Вызов GET /api/1/item/{id}, проверка 200, сопоставление `id` и базовых полей (`sellerId`, `name`, `price`, `statistics`), нормализация ответа (массив или объект).

- Получение всех объявлений по sellerID (TC-API-003):  
  - Создание нескольких объявлений с одинаковым `sellerID`.  
  - Вызов GET /api/1/{sellerID}/item, проверка 200 и того, что все элементы ответа относятся к указанному продавцу (`sellerId == sellerID`).

- Получение статистики по item id (TC-API-004):  
  - Создание объявления, извлечение `id` из `status`.  
  - Вызов GET /api/1/statistic/{id}, допуск кодов 200 или 404; при 200 проверка, что приходит массив объектов с полями `likes`, `viewCount`, `contacts` целочисленного типа.

- Негативные сценарии:  
  - TC-API-101: POST /api/1/item без обязательного поля `name` → ожидается 400.  
  - TC-API-102: POST /api/1/item с нечисловым `price` → ожидается 400.  
  - TC-API-103: POST /api/1/item с отрицательным значением одного из полей `statistics` → ожидается 400(по смыслу данных; фактически сервис возвращает 200, см. BUGS.md)  
  - TC-API-104: GET /api/1/item/{случайный-id} → ожидается 404 или 200 с пустым массивом.  
  - TC-API-105: GET /api/1/abc/item (некорректный sellerID) → ожидается 400.