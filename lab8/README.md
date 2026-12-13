# Практическая работа №8: файловая почта на классах

Учебный обмен файлами между командами. В этом варианте код разложен на
классы `FileScanner`, `FilePackage` и `PackageReceiver`, а функции из
каркаса остались тонкими обёртками — так их по-прежнему видят тесты.

## Файлы

```
lab8/
├── file_exchange_starter.py   # решение (все TODO закрыты)
├── tamper_demo.py             # порча копии пакета для проверки отказа
├── test_selfcheck.py          # тесты каркаса
├── zadanie_prakticheskaya_08.docx
└── README.md
```

## Быстрый старт

```bash
python file_exchange_starter.py prepare
python file_exchange_starter.py scan --pattern "*.txt"
python file_exchange_starter.py pack --file notes.txt --sender team_C --recipient team_D
python file_exchange_starter.py receive --package workspace/outbox/team_C__team_D__notes.zip --recipient team_D
python file_exchange_starter.py report
python -m unittest test_selfcheck.py -v
```

## Как устроено

* `FileScanner.collect()` — один проход `rglob`, фильтры по `fnmatch` и
  `st_size`, сортировка через `operator.itemgetter("name", "relative_path")`.
* `sha256_file()` — чтение потоком через `iter(lambda: stream.read(4096), b"")`,
  файл не загружается в память целиком.
* `FilePackage` собирает манифест (включая `sha256`), имя архива
  `<отправитель>__<получатель>__<файл>.zip` и пишет ZIP с `manifest.json`
  и `files/<имя>`.
* `PackageReceiver.accept()` сначала распаковывает и проверяет пакет,
  и только потом пишет файл:
  * `_plain_name` отсекает `..`, `/`, `\` и пустые имена;
  * `_check_recipient` сверяет адресата;
  * `_check_size` — длину;
  * `_check_hash` — SHA-256 через `hmac.compare_digest`;
  * `_store` открывает файл в режиме `xb`.
* `save_report()` отдаёт CSV с заголовком и кодировкой `utf-8-sig`.

## Проверка защиты от подмены

```bash
python tamper_demo.py workspace/outbox/team_C__team_D__notes.zip
python file_exchange_starter.py receive --package workspace/outbox/corrupted_team_C__team_D__notes.zip --recipient team_D
```

Вторая команда должна получить `ValueError: SHA-256 не совпадает`,
а `workspace/inbox` — остаться без нового файла.

## Тесты

```
Ran 5 tests ... OK
```

Дополнительно проверено вручную: `prepare`, `scan` с `--min-size`,
`pack`, `receive`, `report`, отказ при повреждённом пакете и при
повторном приёме (файл уже существует).
