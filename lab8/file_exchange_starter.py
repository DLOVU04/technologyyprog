"""Практическая работа №8. Файловая почта.

Вариант 2. Логика собрана в небольшие классы: FileScanner, FilePackage
и PackageReceiver, а функции из каркаса оставлены как удобные обёртки.

Команды:
    python file_exchange_starter.py prepare
    python file_exchange_starter.py scan --pattern "*.txt" --min-size 100
    python file_exchange_starter.py pack --file notes.txt --sender team_A --recipient team_B
    python file_exchange_starter.py receive --package путь.zip --recipient team_B
    python file_exchange_starter.py report
"""

import argparse
import csv
import fnmatch
import hashlib
import hmac
import json
from datetime import datetime, timezone
from operator import itemgetter
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "workspace"
DATA = WORK / "data"
OUTBOX = WORK / "outbox"
INBOX = WORK / "inbox"

BLOCK = 4096
MANIFEST = "manifest.json"


def prepare():
    """Создать учебные файлы (готово в каркасе)."""
    for folder in (DATA, OUTBOX, INBOX, DATA / "nested"):
        folder.mkdir(parents=True, exist_ok=True)
    samples = {
        DATA / "notes.txt": "Заметка: основы файловой системы\nUTF-8: привет!\n",
        DATA / "log.txt": "2026-01-10;start\n2026-01-10;finish\n",
        DATA / "nested" / "task.txt": "Задание для соседней команды\n",
    }
    for path, content in samples.items():
        if not path.exists():
            path.write_text(content, encoding="utf-8")
    bin_path = DATA / "sample.bin"
    if not bin_path.exists():
        bin_path.write_bytes(bytes([0, 1, 2, 254, 255]))
    print("Создана учебная структура:", WORK)


class FileScanner:
    """Обход каталога с фильтрами и сортировкой результата."""

    def __init__(self, folder):
        self.folder = Path(folder)

    def collect(self, pattern="*", min_size=0):
        rows = []
        for path in self.folder.rglob("*"):
            if path.is_file():
                rows.extend(self._row_for(path, pattern, min_size))
        rows.sort(key=itemgetter("name", "relative_path"))
        return rows

    def _row_for(self, path, pattern, min_size):
        stats = path.stat()
        if not fnmatch.fnmatch(path.name, pattern):
            return []
        if stats.st_size < min_size:
            return []
        return [{
            "name": path.name,
            "relative_path": str(path.relative_to(self.folder)),
            "size_bytes": stats.st_size,
            "modified": datetime.fromtimestamp(stats.st_mtime).isoformat(
                timespec="seconds"),
        }]


def scan_files(folder, pattern="*", min_size=0):
    """Обёртка для тестов и CLI."""
    return FileScanner(folder).collect(pattern, min_size)


def sha256_file(path):
    """Контрольная сумма файла; файл читается блоками, а не целиком."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(BLOCK), b""):
            digest.update(block)
    return digest.hexdigest()


class FilePackage:
    """Пакет для соседней команды: ZIP с манифестом и файлом."""

    def __init__(self, source, sender, recipient):
        self.source = Path(source)
        self.sender = sender
        self.recipient = recipient
        if not sender.isidentifier() or not recipient.isidentifier():
            raise ValueError("Имена команд: буквы, цифры и _, первый символ — не цифра")
        if not self.source.is_file():
            raise FileNotFoundError(self.source)

    def manifest(self):
        return {
            "version": 1,
            "sender": self.sender,
            "recipient": self.recipient,
            "filename": self.source.name,
            "size_bytes": self.source.stat().st_size,
            "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sha256": sha256_file(self.source),
        }

    def archive_name(self):
        return "{}__{}__{}.zip".format(self.sender, self.recipient, self.source.stem)

    def write_to(self, outbox):
        outbox = Path(outbox)
        outbox.mkdir(parents=True, exist_ok=True)
        target = outbox / self.archive_name()
        if target.exists():
            raise FileExistsError("Пакет уже существует: {}".format(target))
        text = json.dumps(self.manifest(), ensure_ascii=False, indent=2)
        with ZipFile(target, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr(MANIFEST, text)
            archive.write(self.source, arcname="files/{}".format(self.source.name))
        return target


def create_package(source, sender, recipient, outbox=OUTBOX):
    """Обёртка: собрать пакет и вернуть путь к архиву."""
    return FilePackage(source, sender, recipient).write_to(outbox)


class PackageReceiver:
    """Проверка входящего пакета и безопасная запись в inbox."""

    def __init__(self, package, inbox=INBOX, recipient=None):
        self.package = Path(package)
        self.inbox = Path(inbox)
        self.recipient = recipient

    def accept(self):
        self.inbox.mkdir(parents=True, exist_ok=True)
        manifest, content = self._unpack()
        name = self._plain_name(manifest.get("filename"))
        self._check_recipient(manifest)
        self._check_size(manifest, content)
        self._check_hash(manifest, content)
        return self._store(name, content)

    def _unpack(self):
        with ZipFile(self.package, "r") as archive:
            try:
                manifest = json.loads(archive.read(MANIFEST).decode("utf-8"))
            except KeyError as error:
                raise ValueError("В пакете нет manifest.json") from error
            name = manifest.get("filename", "")
            try:
                content = archive.read("files/" + name)
            except KeyError as error:
                raise ValueError("В пакете нет файла files/{}".format(name)) from error
        return manifest, content

    @staticmethod
    def _plain_name(name):
        name = str(name or "")
        if not name or name in {".", ".."}:
            raise ValueError("Пустое или недопустимое имя файла: {!r}".format(name))
        if name != Path(name).name or "/" in name or "\\" in name:
            raise ValueError("Имя файла содержит путь: {!r}".format(name))
        return name

    def _check_recipient(self, manifest):
        if self.recipient is not None and manifest.get("recipient") != self.recipient:
            raise ValueError("Пакет предназначен команде {!r}".format(
                manifest.get("recipient")))

    @staticmethod
    def _check_size(manifest, content):
        declared = int(manifest.get("size_bytes", -1))
        if declared != len(content):
            raise ValueError("Размер файла не совпадает с манифестом")

    @staticmethod
    def _check_hash(manifest, content):
        actual = hashlib.sha256(content).hexdigest()
        declared = str(manifest.get("sha256", ""))
        if not hmac.compare_digest(actual, declared):
            raise ValueError("SHA-256 не совпадает: пакет повреждён")

    def _store(self, name, content):
        destination = self.inbox / name
        try:
            with destination.open("xb") as stream:
                stream.write(content)
        except FileExistsError:
            raise FileExistsError(
                "Файл уже есть в inbox: {}".format(destination)) from None
        return destination


def receive_package(package, inbox=INBOX, recipient=None):
    """Обёртка: принять пакет и вернуть путь к сохранённому файлу."""
    return PackageReceiver(package, inbox, recipient).accept()


def save_report(items, path):
    """Дополнительное задание: отчёт в CSV."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = ["name", "relative_path", "size_bytes", "modified"]
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for row in items:
            writer.writerow({column: row[column] for column in columns})


def build_parser():
    parser = argparse.ArgumentParser(description="Файловая почта: вариант 2")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare")

    scan = commands.add_parser("scan")
    scan.add_argument("--pattern", default="*")
    scan.add_argument("--min-size", type=int, default=0)

    pack = commands.add_parser("pack")
    pack.add_argument("--file", default="notes.txt")
    pack.add_argument("--sender", required=True)
    pack.add_argument("--recipient", required=True)

    receive = commands.add_parser("receive")
    receive.add_argument("--package", required=True)
    receive.add_argument("--recipient", required=True)

    commands.add_parser("report")
    return parser


def main():
    args = build_parser().parse_args()
    if args.command == "prepare":
        prepare()
    elif args.command == "scan":
        rows = scan_files(DATA, args.pattern, args.min_size)
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif args.command == "pack":
        package = create_package(DATA / args.file, args.sender, args.recipient)
        print("Создан пакет:", package)
    elif args.command == "receive":
        print("Принято:", receive_package(Path(args.package), INBOX, args.recipient))
    else:
        report = WORK / "report.csv"
        save_report(scan_files(DATA), report)
        print("Отчёт:", report)


if __name__ == "__main__":
    main()
