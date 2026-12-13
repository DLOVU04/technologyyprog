#!/usr/bin/env python3
"""Практическое занятие №2.

Практикум П.Н. Советова (РТУ МИРЭА). Решения всех заданий практикума,
оформленные как набор небольших классов и функций.

Быстрый старт:
    python practical_2.py             # прогнать все демонстрации
    python practical_2.py 5           # только раздел 5
    python practical_2.py pep8        # найти нарушения PEP 8
    python practical_2.py play        # сыграть в текстовый квест

Проверено на Python 3.12; для раздела 1 желателен пакет pycodestyle.
"""

import argparse
import os
import random
import re
import shutil
import string
import struct
import subprocess
import sys
import tempfile
from collections import Counter
from functools import lru_cache
from itertools import groupby, product
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. PEP 8
# ---------------------------------------------------------------------------

BAD_SNIPPETS = [
    ("E211", 'text = "hi"\nprint (text)\n'),
    ("E225", "result=10//3\n"),
    ("E231", "point = 3,4\n"),
    ("E251", "def area(width = 1):\n    return width\n"),
    ("E302", "def one():\n    return 1\n\ndef two():\n    return 2\n"),
    ("E701", "for x in range(2): print(x)\n"),
    ("E702", "x = 1; y = 2\n"),
    ("E711", "box = None\nif box == None:\n    print('empty')\n"),
    ("E712", "ready = False\nif ready == True:\n    print('go')\n"),
]

GOOD_SNIPPETS = [
    ("E211", 'text = "hi"\nprint(text)\n'),
    ("E225", "result = 10 // 3\n"),
    ("E231", "point = 3, 4\n"),
    ("E251", "def area(width=1):\n    return width\n"),
    ("E302", "def one():\n    return 1\n\n\ndef two():\n    return 2\n"),
    ("E701", "for x in range(2):\n    print(x)\n"),
    ("E702", "x = 1\ny = 2\n"),
    ("E711", "box = None\nif box is None:\n    print('empty')\n"),
    ("E712", "ready = False\nif ready:\n    print('go')\n"),
]


def pep8_scan() -> None:
    """Прогоняет фрагменты через pycodestyle и печатает найденные коды."""
    try:
        from pycodestyle import StyleGuide
    except ImportError:
        print("Нет pycodestyle. Установка: pip install pycodestyle")
        return

    with tempfile.TemporaryDirectory() as folder:
        print("Нарушения во «плохих» фрагментах:")
        for expected, source in BAD_SNIPPETS:
            sample = Path(folder) / "sample.py"
            sample.write_text(source, encoding="utf-8")
            report = StyleGuide(quiet=True).check_files([str(sample)])
            codes = {line.split()[0] for line in report.messages}
            mark = "ok" if expected in codes else "не найдено!"
            print(f"  {expected}: {sorted(codes)} ({mark})")

        print("\nИсправленные фрагменты:")
        for expected, source in GOOD_SNIPPETS:
            sample = Path(folder) / "sample.py"
            sample.write_text(source, encoding="utf-8")
            report = StyleGuide(quiet=True).check_files([str(sample)])
            state = "чисто" if not report.messages else report.messages
            print(f"  {expected}: {state}")


# ---------------------------------------------------------------------------
# 2. Особенности языка
# ---------------------------------------------------------------------------


def puzzle_0xfor() -> None:
    """Выражение 0xfor — это 0xf и логическое or, а не цикл."""
    import dis
    import warnings
    source = "[0xfor _ in 'abc']"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        code = compile(source, "<puzzle>", "eval")

    print(f"{source} = {eval(code)}")
    print("Байткод: сначала загружается 0xf, затем выполняется OR.")
    dis.dis(code)


def named_only(*, level: int) -> int:
    """Параметр после звёздочки можно передать только по имени."""
    return level * 2


def demo_keyword_only() -> None:
    print("named_only(level=7) =", named_only(level=7))
    try:
        named_only(7)
    except TypeError as exc:
        print("named_only(7):", exc)


def demo_identity() -> None:
    """Повторяет опыт из REPL: каждая строка компилируется отдельно."""
    space = {}
    for line in ("a = 1", "b = 1", "c = 300000", "d = 300000"):
        exec(line, space)
    print("a is b:", space["a"] is space["b"])
    print("c is d:", space["c"] is space["d"])

    x, y = "py", "py"
    z = "".join(["p", "y"])
    print("x is y:", x is y, "| x == z:", x == z, "| x is z:", x is z)
    print("int до 256 кэшируются; словарные строки интернируются,")
    print("а join() создаёт новый объект.")


def short_pick() -> str:
    """Компактный выбор строки по индексу без функций и методов."""
    index = 1
    text = "muchcodewow"
    return text[4 * index:4 * index + 4]


def demo_plus_equals() -> None:
    data = ["a", "b", "c"]
    data += "d"
    print("после += 'd':", data)

    for expression, action in (
        ("data + 'd'", lambda: data + "d"),
        ("data += 42", lambda: data.__iadd__(42)),
    ):
        try:
            action()
        except TypeError as exc:
            print(f"{expression}: {exc}")


def demo_language() -> None:
    puzzle_0xfor()
    demo_keyword_only()
    demo_identity()
    print("2.4:", short_pick())
    demo_plus_equals()


# ---------------------------------------------------------------------------
# 3. Однострочники
# ---------------------------------------------------------------------------


def to_ints(items):
    return [int(item) for item in items]


def count_distinct(items):
    return len(Counter(items))


def back_to_front(items):
    return list(reversed(items))


def positions(items, value):
    return [number for number, item in enumerate(items) if item == value]


def even_sum(numbers):
    return sum(numbers[0::2])


def longest(words):
    return sorted(words, key=len)[-1]


def harshad(number):
    return number % sum(map(int, str(number))) == 0


def random_line(limit):
    alphabet = string.ascii_lowercase + string.digits
    return "".join(random.choices(alphabet, k=random.randrange(limit + 1)))


def rle(text):
    return [(match.group(1), len(match.group(0)))
            for match in re.finditer(r"(.)\1*", text, flags=re.S)]


def demo_oneliners() -> None:
    print("3.1", to_ints(["7", "8"]))
    print("3.2", count_distinct("abracadabra"))
    print("3.3", back_to_front("abc"), back_to_front([1, 2, 3]))
    print("3.4", positions([5, 6, 5, 7, 5], 5))
    print("3.5", even_sum([1, 2, 3, 4, 5]))
    print("3.6", longest(["один", "три", "семь"]))
    print("3.7", harshad(21), harshad(22))
    random.seed(5)
    print("3.8", repr(random_line(14)))
    print("3.9", rle("ABBCCCDEF"))


# ---------------------------------------------------------------------------
# 4. Ассорти задач
# ---------------------------------------------------------------------------

FACULTY_CODES = ["ИВБО", "ИКБО", "ИНБО"]
GROUP_NUMBERS = range(1, 9)


def group_names():
    """Список групп через декартово произведение."""
    return [f"{faculty}-{number:02d}-21"
            for faculty, number in product(FACULTY_CODES, GROUP_NUMBERS)]


class Printer:
    """Мини-версия print() на основе sys.stdout.write()."""

    def __call__(self, *values, sep=" ", end="\n", file=None):
        stream = file or sys.stdout
        stream.write(sep.join(str(value) for value in values))
        stream.write(end)
        stream.flush()


TEA_KEY = (0, 4, 5, 1)
TEA_TEXT = (
    "E3238557 6204A1F8 E6537611 174E5747 "
    "5D954DA8 8C2DFE97 2911CB4C 2CB7C66B "
    "E7F185A0 C7E3FA40 42419867 374044DF "
    "2519F07D 5A0C24D4 F4A960C5 31159418 "
    "F2768EC7 AEAF14CF 071B2C95 C9F22699 "
    "FFB06F41 2AC90051 A53F035D 830601A7 "
    "EB475702 183BAA6F 12626744 9B75A72F "
    "8DBFBFEC 73C1A46E FFB06F41 2AC90051 "
    "97C5E4E9 B1C26A21 DD4A3463 6B71162F "
    "8C075668 7975D565 6D95A700 7272E637"
)


def tea_round(v0, v1, key, total):
    """Один раунд расшифровки; каждое слагаемое приводится к 32 битам."""
    mask = 0xFFFFFFFF
    v1 = (v1 - ((((v0 << 4) + key[2]) & mask)
                ^ ((v0 + total) & mask)
                ^ (((v0 >> 5) + key[3]) & mask))) & mask
    v0 = (v0 - ((((v1 << 4) + key[0]) & mask)
                ^ ((v1 + total) & mask)
                ^ (((v1 >> 5) + key[1]) & mask))) & mask
    return v0, v1


def tea_decode(hex_words, key):
    """Расшифровка TEA с приведением суммы по модулю 2**32."""
    words = [int(word, 16) for word in hex_words.split()]
    total = 0xC6EF3720
    delta = 0x9E3779B9
    output = bytearray()
    for index in range(0, len(words), 2):
        v0, v1 = words[index], words[index + 1]
        total = 0xC6EF3720
        for _ in range(32):
            v0, v1 = tea_round(v0, v1, key, total)
            total = (total - delta) & 0xFFFFFFFF
        output += struct.pack(">II", v0, v1)
    return output.decode("utf-32-be").strip("\x00")


def demo_misc() -> None:
    groups = group_names()
    print("4.1:", groups[:6], "...", groups[-1])
    Printer()("4.2:", "свой print", "работает", sep=" ")
    print("4.3:", tea_decode(TEA_TEXT, TEA_KEY))


# ---------------------------------------------------------------------------
# 5. Редакционные расстояния
# ---------------------------------------------------------------------------


def hamming_slow(a, b):
    """Побитовое сравнение без встроенных счётчиков."""
    result = 0
    while a or b:
        result += (a ^ b) & 1
        a >>= 1
        b >>= 1
    return result


def hamming(a, b):
    return bin(a ^ b).count("1")


WIDTH = 8
REPEAT = 3
ENCODED = [
    815608, 2064837, 2093080, 2063879, 196608, 2067983, 10457031,
    1830912, 2067455, 2093116, 1044928, 2064407, 6262776, 2027968,
    4423680, 2068231, 2068474, 1999352, 1019903, 2093113, 2068439,
    2064455, 1831360, 1936903, 2067967, 2068456,
]


def encode_val(width, repeat, value):
    """Каждый бит значения повторяется repeat раз."""
    return int("".join(format((value >> shift) & 1, "b") * repeat
                       for shift in reversed(range(width))), 2)


def decode_val(width, repeat, packed):
    """Мажоритарное декодирование триплетов."""
    text = format(packed, f"0{width * repeat}b")
    decoded = ""
    for start in range(0, len(text), repeat):
        triple = text[start:start + repeat]
        decoded += "1" if triple.count("1") * 2 > repeat else "0"
    return int(decoded, 2)


def repetition_message():
    return bytes(decode_val(WIDTH, REPEAT, value) for value in ENCODED).decode()


def levenshtein(a, b):
    """Итеративная версия: таблица (len(a)+1) x (len(b)+1)."""
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for row, char_a in enumerate(a, start=1):
        current = [row]
        for column, char_b in enumerate(b, start=1):
            current.append(min(
                previous[column] + 1,
                current[column - 1] + 1,
                previous[column - 1] + (char_a != char_b),
            ))
        previous = current
    return previous[-1]


def _cost_table(a, b):
    table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for row in range(len(a) + 1):
        table[row][0] = row
    for column in range(len(b) + 1):
        table[0][column] = column
    for row in range(1, len(a) + 1):
        for column in range(1, len(b) + 1):
            table[row][column] = min(
                table[row - 1][column] + 1,
                table[row][column - 1] + 1,
                table[row - 1][column - 1] + (a[row - 1] != b[column - 1]),
            )
    return table


def levenshtein_ops(a, b):
    """Восстановление операций обратным проходом по таблице."""
    table = _cost_table(a, b)
    row, column = len(a), len(b)
    operations = []
    while row or column:
        if row and column and a[row - 1] == b[column - 1]:
            row -= 1
            column -= 1
        elif row and column and table[row][column] == table[row - 1][column - 1] + 1:
            operations.append("замена")
            row -= 1
            column -= 1
        elif column and table[row][column] == table[row][column - 1] + 1:
            operations.append("вставка")
            column -= 1
        else:
            operations.append("удаление")
            row -= 1
    return operations[::-1]


def command_script(a, b):
    """Команды для x и y; правки идут с конца, поэтому индексы стабильны."""
    table = _cost_table(a, b)
    row, column = len(a), len(b)
    steps = []
    while row or column:
        if row and column and a[row - 1] == b[column - 1]:
            row -= 1
            column -= 1
        elif row and table[row][column] == table[row - 1][column] + 1:
            steps.append(("del", row - 1, 0))
            row -= 1
        elif column and table[row][column] == table[row][column - 1] + 1:
            steps.append(("ins", row, column - 1))
            column -= 1
        else:
            steps.append(("set", row - 1, column - 1))
            row -= 1
            column -= 1

    commands = []
    for kind, position, value_index in steps:
        if kind == "set":
            commands.append(f"x[{position}] = y[{value_index}]")
        elif kind == "ins":
            commands.append(f"x.insert({position}, y[{value_index}])")
        else:
            commands.append(f"del x[{position}]")
    return commands


def check_script(a, b, rounds=200, seed=13):
    """Проверяет, что сгенерированные команды действительно дают b."""
    engine = random.Random(seed)
    for _ in range(rounds):
        left = "".join(engine.choice("xyz") for _ in range(engine.randrange(7)))
        right = "".join(engine.choice("xyz") for _ in range(engine.randrange(7)))
        runtime = {"x": list(left), "y": list(right)}
        for command in command_script(left, right):
            exec(command, runtime)
        assert runtime["x"] == list(right), (left, right)
        assert len(command_script(left, right)) == levenshtein(left, right)
    return True


class SpellChecker:
    """Проверка орфографии по словарю с частотами."""

    DICTIONARY = {
        "я": 9000, "всё": 3000, "это": 8000, "очень": 4000,
        "привет": 5000, "пока": 3000, "спасибо": 2500,
        "пожалуйста": 2100, "хорошо": 3500, "плохо": 1500,
        "сегодня": 2800, "завтра": 1800, "вчера": 1700,
        "работа": 2600, "учёба": 900, "книга": 1300, "стол": 700,
        "окно": 800, "дом": 2000, "город": 1900, "друг": 2200,
        "по-моему": 1200, "написал": 1500, "правильно": 2000,
        "сообщение": 1400, "программа": 1300, "функция": 1100,
        "список": 1000, "строка": 1200, "задача": 1700,
        "решение": 1500, "тест": 800, "ошибка": 1900, "как": 6000,
        "дела": 2400, "слово": 2100, "текст": 2000,
    }
    WORD = re.compile(r"[A-Za-zА-Яа-яЁё-]+")

    def __init__(self, dictionary=None):
        self.dictionary = dict(dictionary or self.DICTIONARY)

    def distance(self, left, right):
        return levenshtein(left, right)

    def _fix(self, word):
        if word in self.dictionary:
            return word
        for distance in (1, 2):
            nearby = [candidate for candidate in self.dictionary
                      if self.distance(word.lower(), candidate) == distance]
            if nearby:
                best = max(nearby, key=self.dictionary.get)
                return best.capitalize() if word[:1].isupper() else best
        return word

    def fix_text(self, text):
        return self.WORD.sub(lambda match: self._fix(match.group(0)), text)


HOMOGLYPHS = str.maketrans({
    "a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х",
    "y": "у", "k": "к", "m": "м", "t": "т", "h": "н", "b": "в",
})


def damerau(a, b):
    """Расстояние с учётом транспозиций (алгоритм OSA)."""
    table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for row in range(len(a) + 1):
        table[row][0] = row
    for column in range(len(b) + 1):
        table[0][column] = column
    for row in range(1, len(a) + 1):
        for column in range(1, len(b) + 1):
            weight = 0 if a[row - 1] == b[column - 1] else 1
            table[row][column] = min(
                table[row - 1][column] + 1,
                table[row][column - 1] + 1,
                table[row - 1][column - 1] + weight,
            )
            if (row > 1 and column > 1
                    and a[row - 1] == b[column - 2]
                    and a[row - 2] == b[column - 1]):
                table[row][column] = min(table[row][column],
                                         table[row - 2][column - 2] + 1)
    return table[len(a)][len(b)]


class SmartSpellChecker(SpellChecker):
    """Учитывает латинские двойники и перестановки соседних букв."""

    def distance(self, left, right):
        return damerau(left, right)

    def fix_text(self, text):
        def repair(match):
            word = match.group(0)
            normalized = word.translate(HOMOGLYPHS)
            return self._fix(normalized) if normalized != word else self._fix(word)
        return self.WORD.sub(repair, text)


def demo_distances():
    print("5.1", hamming(0b10, 0b11), hamming(0b1100, 0b0011),
          hamming_slow(0b1010, 0b0101))
    print("5.2", bin(encode_val(4, 3, 0b1011)),
          bin(decode_val(4, 3, 0b111_000_111_111)))
    print("5.2", repetition_message())
    print("5.3", levenshtein("столб", "слон"))
    print("5.4", levenshtein_ops("столб", "слон"))
    print("5.5:\n" + "\n".join(command_script("достаток", "остаточный")))
    print("5.5 тесты:", "OK" if check_script("достаток", "остаточный") else "сбой")
    checker = SpellChecker()
    print("5.6", checker.fix_text("помоему я напесал усё правильна"))
    smart = SmartSpellChecker()
    print("5.7", smart.fix_text("пpивет, кaк дeла?"))


# ---------------------------------------------------------------------------
# 6. Генераторы текстов
# ---------------------------------------------------------------------------

REPORT_SOURCE = (
    "Коллеги, | парадигма цифровой экономики | открывает новые возможности для | "
    "дальнейшего углубления | знаний и компетенций.\n"
    "В то же время, | контекст цифровой трансформации | выдвигает новые требования | "
    "бюджетного финансирования | непроверенных гипотез.\n"
    "Однако, | диджитализация бизнес-процессов | несёт в себе риски | "
    "синергетического эффекта | волатильных активов.\n"
    "Тем не менее, | прагматичный подход к цифровым платформам | расширяет горизонты | "
    "компрометации конфиденциальных | опасных экспериментов.\n"
    "Следовательно, | совокупность сквозных технологий | заставляет искать варианты | "
    "универсальной коммодитизации | государственно-частных партнёрств.\n"
    "Соответственно, | программа прорывных исследований | не оставляет шанса для | "
    "несанкционированной кастомизации | цифровых следов граждан.\n"
    "Вместе с тем, | ускорение блокчейн-транзакций | повышает вероятность | "
    "нормативного регулирования | нежелательных последствий.\n"
    "С другой стороны, | экспоненциальный рост Big Data | обостряет проблему | "
    "практического применения | внезапных открытий."
)


class ReportWriter:
    """Генератор докладов: столбцы таблицы берутся из текста."""

    def __init__(self, source=REPORT_SOURCE):
        rows = [line.split(" | ") for line in source.splitlines() if line.strip()]
        if any(len(row) != 5 for row in rows):
            raise ValueError("в каждой строке должно быть 5 столбцов")
        self.columns = [list(column) for column in zip(*rows)]

    def sentence(self, rng, opener=None):
        parts = [opener or rng.choice(self.columns[0])]
        parts += [rng.choice(column) for column in self.columns[1:]]
        return " ".join(parts)

    def paragraph(self, rng, length=3, first=False):
        pieces = [self.sentence(rng, "Коллеги," if first else None)]
        pieces += [self.sentence(rng) for _ in range(length - 1)]
        return " ".join(pieces)

    def report(self, seed=0, paragraphs=3, length=3):
        rng = random.Random(seed)
        return "\n\n".join(
            self.paragraph(rng, length, first=(index == 0))
            for index in range(paragraphs)
        )


class FioFactory:
    """Генератор ФИО: имя из списка, фамилия собирается из морфем."""

    NAMES = [
        "Данил", "Роман", "Лев", "Ильдар", "Николай", "Данила", "Семен",
        "Самир", "Тамерлан", "Святослав", "Герман", "Назар", "Степан",
        "Леонид", "Артём", "Максим", "Кирилл", "Егор", "Тимур", "Пётр",
    ]
    ROOTS = ["Фур", "Гал", "Дор", "Ков", "Мил", "Род", "Саб", "Тар",
             "Хом", "Чер", "Шум", "Яр", "Баг", "Вел", "Зор", "Лун"]
    LINKS = ["", "ов", "ев", "ин"]
    TAILS = ["", "ский", "ко", "ян", "ич", "ак", "юк", "енко"]

    def make(self, rng=None):
        rng = rng or random
        surname = (rng.choice(self.ROOTS) + rng.choice(self.LINKS)
                   + rng.choice(self.TAILS))
        initial = rng.choice("АБВГДЕЖЗИКЛМНОПРСТ")
        return f"{rng.choice(self.NAMES)} {initial}. {surname}"


class MarkovChain:
    """Марковская цепь заданного порядка по символам."""

    def __init__(self, text, order=3):
        self.order = order
        self.text = text
        self.table = {}
        for index in range(len(text) - order):
            key = text[index:index + order]
            weights = self.table.setdefault(key, Counter())
            weights[text[index + order]] += 1
        self.starts = [key for key in self.table if key[:1].isupper()]

    def walk(self, length, seed=None):
        rng = random.Random(seed)
        prefix = rng.choice(self.starts or list(self.table))
        result = [prefix]
        for _ in range(length):
            weights = self.table.get(prefix)
            if not weights:
                prefix = rng.choice(self.starts or list(self.table))
                result.append(" " + prefix)
                continue
            letters = list(weights)
            char = rng.choices(letters, weights=[weights[x] for x in letters])[0]
            result.append(char)
            prefix = prefix[1:] + char
        return "".join(result)


class BPE:
    """Изучение и применение парных слияний BPE."""

    def __init__(self, merges_limit=25):
        self.merges_limit = merges_limit
        self.merges = []

    def fit(self, text):
        symbols = list(text)
        self.merges = []
        for _ in range(self.merges_limit):
            pairs = Counter(zip(symbols, symbols[1:]))
            if not pairs:
                break
            pair, count = pairs.most_common(1)[0]
            if count < 2:
                break
            self.merges.append(pair)
            symbols = self.merge(symbols, pair)
        return self

    @staticmethod
    def merge(symbols, pair):
        left, right = pair
        result = []
        index = 0
        while index < len(symbols):
            if (index + 1 < len(symbols)
                    and (symbols[index], symbols[index + 1]) == pair):
                result.append(left + right)
                index += 2
            else:
                result.append(symbols[index])
                index += 1
        return result

    def encode(self, text):
        symbols = list(text)
        for pair in self.merges:
            symbols = self.merge(symbols, pair)
        return symbols


POEM = (
    "Мороз и солнце; день чудесный!\n"
    "Ещё ты дремлешь, друг прелестный —\n"
    "Пора, красавица, проснись:\n"
    "Открой сомкнуты негой взоры\n"
    "Навстречу северной Авроры,\n"
    "Звездою севера явись!\n"
    "Вечор, ты помнишь, вьюга злилась,\n"
    "На мутном небе мгла носилась;\n"
    "Луна, как бледное пятно,\n"
    "Сквозь тучи мрачные желтела,\n"
    "И ты печальная сидела —\n"
    "А нынче... погляди в окно:\n"
    "Под голубыми небесами\n"
    "Великолепными коврами,\n"
    "Блестя на солнце, снег лежит;\n"
    "Прозрачный лес один чернеет,\n"
    "И ель сквозь иней зеленеет,\n"
    "И речка подо льдом блестит."
)


def demo_texts():
    writer = ReportWriter()
    print("6.1:\n")
    print(writer.report(seed=5))
    factory = FioFactory()
    rng = random.Random(11)
    print("\n6.3:")
    for _ in range(8):
        print(" ", factory.make(rng))
    chain = MarkovChain(POEM, order=4)
    print("\n6.4:")
    print(chain.walk(160, seed=3))
    bpe = BPE(25).fit(POEM)
    tokens = bpe.encode(POEM)
    print(f"\n6.5: {len(POEM)} символов -> {len(tokens)} токенов "
          f"({len(bpe.merges)} слияний)")


# ---------------------------------------------------------------------------
# 7. Движок текстовой игры (формат .txt с заголовками ===)
# ---------------------------------------------------------------------------

QUEST_SOURCE = """=== start | Начало лабиринта ===
Вы в начале лабиринта. Сможете ли из него выбраться?
* Проход на запад => room2
* Проход на восток => room3

=== room2 | Комната №2 ===
Вы находитесь в комнате №2. Пахнет сыростью.
* Проход на запад => room4
* Проход на восток => start

=== room3 | Комната №3 ===
Вы находитесь в комнате №3. Здесь темно.
* Проход на север => room4
* Вернуться назад => start

=== room4 | Комната №4 ===
Тупик, но в стене есть дверь.
* Открыть дверь и выйти => end
"""


class Quest:
    """Игровой мир: комнаты, переходы, отрисовка и проверки."""

    HEADER = re.compile(r"^===\s*(\w+)\s*\|\s*(.+?)\s*===\s*$")
    LINK = re.compile(r"^\*\s*(.+?)\s*=>\s*(\w+)\s*$")

    def __init__(self, source=QUEST_SOURCE):
        self.start = ""
        self.rooms = {}
        self._parse(source)

    def _parse(self, source):
        label = None
        for raw in source.splitlines():
            line = raw.strip()
            header = self.HEADER.match(line)
            if header:
                label, title = header.group(1), header.group(2)
                self.rooms[label] = {"title": title, "text": [], "links": []}
                if not self.start:
                    self.start = label
                continue
            if label is None:
                continue
            link = self.LINK.match(line)
            if link:
                self.rooms[label]["links"].append((link.group(1), link.group(2)))
            elif line:
                self.rooms[label]["text"].append(line)

    def play(self, picker=None):
        label = self.start
        while label in self.rooms:
            room = self.rooms[label]
            print(f"\n{room['title']}\n")
            print(" ".join(room["text"]))
            if not room["links"]:
                print("\n[комната пуста — игра окончена]")
                return
            for number, (text, _) in enumerate(room["links"], start=1):
                print(f"{number}. {text}.")
            if picker is None:
                answer = input("\n> ").strip()
            else:
                answer = str(picker(len(room["links"])))
            if not answer.isdigit() or not 1 <= int(answer) <= len(room["links"]):
                print("Такого варианта нет.")
                continue
            label = room["links"][int(answer) - 1][1]
            if label == "end":
                print("\nВы нашли выход!")
                return
        print("\n[переход в неизвестную комнату]")

    def as_dot(self):
        rows = ["digraph quest {", "  rankdir=LR;", "  node [shape=box];"]
        for label, room in self.rooms.items():
            rows.append(f'  "{label}" [label="{room["title"]}"];')
        for label, room in self.rooms.items():
            for text, target in room["links"]:
                rows.append(f'  "{label}" -> "{target}" [label="{text}"];')
        rows.append("}")
        return "\n".join(rows)

    def dead_ends(self):
        """Комнаты, из которых нет пути к комнате с переходом в end."""
        exits = {label for label, room in self.rooms.items()
                 if any(target == "end" for _, target in room["links"])}
        reverse = {label: [] for label in self.rooms}
        for label, room in self.rooms.items():
            for _, target in room["links"]:
                if target in reverse:
                    reverse[target].append(label)
        reachable = set(exits)
        stack = list(exits)
        while stack:
            current = stack.pop()
            for previous in reverse[current]:
                if previous not in reachable:
                    reachable.add(previous)
                    stack.append(previous)
        return sorted(set(self.rooms) - reachable)

    def to_html(self, folder):
        path = Path(folder)
        path.mkdir(parents=True, exist_ok=True)
        template = (
            "<!doctype html><html lang='ru'><meta charset='utf-8'>"
            "<title>{title}</title>"
            "<style>body{{max-width:38rem;margin:3rem auto;font:16px/1.6 sans-serif}}"
            "a{{display:block;margin:.4rem 0}}</style>"
            "<h1>{title}</h1><p>{text}</p>{links}"
        )
        for label, room in self.rooms.items():
            links = "".join(
                f"<a href='{target}.html'>{text}</a>"
                for text, target in room["links"]
            )
            page = template.format(title=room["title"],
                                   text=" ".join(room["text"]),
                                   links=links)
            (path / f"{label}.html").write_text(page, encoding="utf-8")
        return path


def demo_quest():
    quest = Quest()
    print("7.1 комнат:", len(quest.rooms))
    quest.play(picker=lambda count: 1)
    print("\n7.2 (формат .txt): разобран", len(quest.rooms), "комнат")
    print("\n7.3 Dot:\n" + quest.as_dot())
    print("\n7.5 Тупики:", quest.dead_ends() or "нет")


# ---------------------------------------------------------------------------
# 8. Утилиты командной строки
# ---------------------------------------------------------------------------


def build_tools():
    parser = argparse.ArgumentParser(prog="practical2-tools")
    sub = parser.add_subparsers(dest="command", required=True)

    listing = sub.add_parser("ls", help="список файлов")
    listing.add_argument("path", nargs="?", default=".")
    listing.add_argument("-a", "--all", action="store_true")
    listing.add_argument("-l", "--long", action="store_true")
    listing.add_argument("-R", "--recursive", action="store_true")

    tree = sub.add_parser("tree", help="дерево каталогов в Dot")
    tree.add_argument("path", nargs="?", default=".")

    quotes = sub.add_parser("quotes", help="кавычки-ёлочки в Markdown")
    quotes.add_argument("file", nargs="?")
    return parser


def cmd_ls(args):
    root = Path(args.path)

    def show(folder):
        try:
            entries = sorted(folder.iterdir(), key=lambda p: p.name.lower())
        except PermissionError:
            return
        print(f"\n{folder}:")
        for entry in entries:
            if not args.all and entry.name.startswith("."):
                continue
            if args.long:
                stat = entry.stat()
                kind = "d" if entry.is_dir() else "-"
                print(f"{kind} {stat.st_size:>9} {entry.name}")
            else:
                print(entry.name, end="  ")
        if not args.long:
            print()

    show(root)
    if args.recursive:
        for folder, dirs, _ in os.walk(root):
            dirs.sort()
            if Path(folder) != root:
                show(Path(folder))
    return 0


def cmd_tree(args):
    root = Path(args.path)
    lines = ["digraph dirs {", "  node [shape=box];",
             f'  "{root.name or str(root)}" [shape=folder];']

    def visit(folder):
        for child in sorted(folder.iterdir(), key=lambda p: p.name):
            node = f"{folder.name}/{child.name}"
            shape = "folder" if child.is_dir() else "note"
            lines.append(f'  "{node}" [shape={shape}];')
            lines.append(f'  "{folder.name}" -> "{node}";')
            if child.is_dir():
                visit(child)

    visit(root)
    lines.append("}")
    print("\n".join(lines))
    return 0


def fancy_quotes(text):
    """Заменяет пары прямых кавычек, не задевая блоки и вставки кода."""
    blocks = re.split(r"(```.*?```)", text, flags=re.DOTALL)
    for number, block in enumerate(blocks):
        if block.startswith("```"):
            continue
        parts = re.split(r"(`[^`]+`)", block)
        for position, part in enumerate(parts):
            if part.startswith("`") and part.endswith("`") and len(part) > 1:
                continue
            chars = []
            opened = False
            for char in part:
                if char == '"':
                    chars.append("«" if not opened else "»")
                    opened = not opened
                else:
                    chars.append(char)
            parts[position] = "".join(chars)
        blocks[number] = "".join(parts)
    return "".join(blocks)


def cmd_quotes(args):
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()
    sys.stdout.write(fancy_quotes(text))
    return 0


def tools_main(argv=None):
    args = build_tools().parse_args(argv)
    return {"ls": cmd_ls, "tree": cmd_tree, "quotes": cmd_quotes}[args.command](args)


# ---------------------------------------------------------------------------
# Точка входа
# ---------------------------------------------------------------------------

SECTIONS = {
    "1": pep8_scan,
    "2": demo_language,
    "3": demo_oneliners,
    "4": demo_misc,
    "5": demo_distances,
    "6": demo_texts,
    "7": demo_quest,
    "8": lambda: print("8.x: утилиты запускаются как подкоманды, см. --help"),
}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "play":
        Quest().play()
        return 0
    if argv and argv[0] == "tools":
        return tools_main(argv[1:])

    if not argv:
        for key in sorted(SECTIONS):
            print("\n" + "-" * 68)
            print(f"Раздел {key}")
            print("-" * 68)
            SECTIONS[key]()
        return 0

    key = argv[0]
    if key not in SECTIONS:
        print("Доступно: 1-8, play, tools")
        return 1
    SECTIONS[key]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
