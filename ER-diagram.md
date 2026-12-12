# ER-диаграмма БД «АвтоЗаказ»

Схема: три таблицы, две связи «один ко многим».

```
users (1) ──── (N) applications (N) ──── (1) cars
```

| Таблица | Поле | Тип | Ограничения |
|---|---|---|---|
| users | id | INTEGER | PK, AUTOINCREMENT |
| users | login | TEXT | NOT NULL, UNIQUE |
| users | password_hash | TEXT | NOT NULL, хеш werkzeug |
| users | fio | TEXT | NOT NULL |
| users | phone | TEXT | NOT NULL |
| users | email | TEXT | NOT NULL, UNIQUE |
| users | is_admin | INTEGER | NOT NULL, DEFAULT 0 |
| users | created_at | TEXT | NOT NULL |

| Таблица | Поле | Тип | Ограничения |
|---|---|---|---|
| cars | id | INTEGER | PK, AUTOINCREMENT |
| cars | name | TEXT | NOT NULL |
| cars | car_class | TEXT | эконом / комфорт / бизнес |
| cars | body_type | TEXT | седан / хэтчбек / кроссовер / минивэн |
| cars | price | INTEGER | цена за сутки, ₽ |
| cars | image | TEXT | имя файла в static/img/cars |
| cars | specs | TEXT | двигатель, КПП, число мест |
| cars | description | TEXT | описание для карточки |

| Таблица | Поле | Тип | Ограничения |
|---|---|---|---|
| applications | id | INTEGER | PK, AUTOINCREMENT |
| applications | user_id | INTEGER | FK → users.id, NOT NULL |
| applications | car_id | INTEGER | FK → cars.id, NOT NULL |
| applications | start_at | TEXT | дата и время начала аренды |
| applications | pickup | TEXT | «Самовывоз из пункта выдачи» / «Доставка по адресу» |
| applications | address | TEXT | NULL, заполняется для доставки |
| applications | payment | TEXT | способ оплаты |
| applications | status | TEXT | DEFAULT 'Новая' |
| applications | created_at | TEXT | NOT NULL |

Статусы заявки: «Новая», «Подтверждена», «Выполнена», «Отклонена».
