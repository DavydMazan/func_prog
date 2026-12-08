# Лабораторна робота № 8 — варіант 6

**Тема:** алгебраїчні типи даних «по-Python’івськи»  
**Предметна область:** життєвий цикл замовлення інтернет-магазину.

## Модель

Стан замовлення моделюється об’єднанням `Created | Paid | Shipped | Delivered | Cancelled`. Кожен вузол — незмінний `@dataclass(frozen=True, slots=True)`. Події обмежені типом `Literal`: `pay`, `ship`, `deliver`, `cancel`.

`transition(state, event)` є чистою функцією: вона повертає новий стан і не змінює аргумент. Неприпустимий перехід завершується `InvalidTransition`. Функція `apply_events` послідовно застосовує події. `render_state` використовує `match/case`, а `HasOrderId` демонструє структурний контракт через `Protocol`.

Дозволені переходи:

| Поточний стан | Подія | Новий стан |
|---|---|---|
| Created | pay | Paid |
| Created | cancel | Cancelled |
| Paid | ship | Shipped |
| Paid | cancel | Cancelled |
| Shipped | deliver | Delivered |

Стан Delivered і Cancelled є кінцевим. Будь-яка неописана пара «стан–подія» відхиляється.

## Запуск

```powershell
python -m pip install -r requirements.txt
python main.py
pytest -q
mypy --strict model.py transitions.py pretty.py main.py
```

## Структура

- `model.py` — незмінні вузли ADT, `Literal`, `Protocol` і `TypeAlias`.
- `transitions.py` — переходи станів та обробка послідовності подій.
- `pretty.py` — текстове представлення станів.
- `main.py` — приклад замовлення від створення до доставки.
- `tests/test_order_states.py` — тести коректних, помилкових і граничних випадків.
- `report/` — редагований звіт DOCX та PDF.
