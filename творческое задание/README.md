# Лабораторная работа: блокчейн-клиент на ООП

Студент: **Петин Станислав**, группа ОКБП-401ИТМП.

Клиент блокчейн-сети: создаёт блок с фамилией и группой, майнит его
(Proof-of-Work) и отправляет преподавательскому серверу.

## Файлы

```
творческое задание/
├── student_client_Petin_Stanislav.py  # решение
├── zadanie_blockchain_oop.docx        # задание
└── README.md
```

## Что реализовано

* `Block.calc_hash()` — SHA-256 заголовка блока (`self.header()`), кодировка UTF-8.
* `Block.mine()` — подбор nonce, пока хэш не начнётся с четырёх нулей.
* `Block.to_dict()` — словарь полей блока для отправки на сервер.
* `StudentClient.create_block()` — создание `Block`: позиционные аргументы
  (`index`, `surname`, `group`, `prev_hash`) и именованный `message`.
* `StudentClient.submit()` — POST `/add_block`, возврат `(status_code, json)`.

Готовые методы (`data`, `header`, `get_last_block`, `show_chain`, `run`,
поиск сервера) не изменялись; формат заголовка блока сохранён.

## Запуск

```bash
pip install requests
python student_client_Petin_Stanislav.py
```

Сервер преподавателя (`teacher_server.py`, порт 5000) должен быть запущен;
адрес ищется автоматически, при необходимости его можно передать вручную.
