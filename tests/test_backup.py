import os
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from contextlib import closing
from pathlib import Path

from django.test import SimpleTestCase


class BackupCommandTests(SimpleTestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.database = self.directory / "live.sqlite3"
        self.media = self.directory / "media"
        self.archives = self.directory / "backups"

    def backup(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "manage.py", "backup"],
            env={
                **os.environ,
                "DJANGO_SETTINGS_MODULE": "config.settings",
                "DJANGO_DB_PATH": str(self.database),
                "DJANGO_MEDIA_ROOT": str(self.media),
                "DJANGO_BACKUP_ROOT": str(self.archives),
            },
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )

    def test_archive_restores_sqlite_and_uploaded_files_in_another_directory(
        self,
    ) -> None:
        original = self.media / "originals" / "cover.png"
        derivative = self.media / "covers" / "cover.webp"
        for path, content in ((original, b"source"), (derivative, b"optimized")):
            path.parent.mkdir(parents=True)
            path.write_bytes(content)

        with closing(sqlite3.connect(self.database)) as active:
            active.execute("PRAGMA journal_mode=WAL")
            active.execute("CREATE TABLE persisted (title TEXT, status TEXT)")
            active.execute("INSERT INTO persisted VALUES ('Заметка', 'draft')")
            active.commit()
            result = self.backup()
            self.assertEqual(result.returncode, 0, result.stderr)

        archive, = self.archives.glob("*.zip")
        restored = self.directory / "restore"
        with zipfile.ZipFile(archive) as backup:
            backup.extractall(restored)

        with closing(sqlite3.connect(restored / "db.sqlite3")) as snapshot:
            self.assertEqual(
                snapshot.execute("SELECT title, status FROM persisted").fetchone(),
                ("Заметка", "draft"),
            )
        self.assertEqual((restored / "media/originals/cover.png").read_bytes(), b"source")
        self.assertEqual((restored / "media/covers/cover.webp").read_bytes(), b"optimized")

    def test_missing_database_does_not_create_archive_or_database(self) -> None:
        result = self.backup()

        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.database.exists())
        self.assertEqual(list(self.archives.glob("*.zip")), [])
