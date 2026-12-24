import sqlite3
import tempfile
import zipfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create an archive of the SQLite database and uploaded media."

    def handle(self, *args: object, **options: object) -> None:
        database = settings.DATABASES["default"]
        if database["ENGINE"] != "django.db.backends.sqlite3":
            raise CommandError("Backup is available for SQLite only.")

        source = Path(database["NAME"]).resolve()
        if not source.is_file():
            raise CommandError("SQLite database does not exist. Apply migrations first.")

        media = Path(settings.MEDIA_ROOT).resolve()
        destination = Path(settings.BACKUP_ROOT).resolve()
        static = Path(settings.STATIC_ROOT).resolve()
        if destination.is_relative_to(media) or destination.is_relative_to(static):
            raise CommandError("Store backups outside the media and static directories.")
        if media.exists() and not media.is_dir():
            raise CommandError("MEDIA_ROOT must be a directory.")

        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        filename = f"borsin-site-{stamp}-{uuid4().hex[:8]}.zip"
        result = destination / filename

        try:
            destination.mkdir(mode=0o700, parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=destination) as staging:
                work = Path(staging)
                snapshot = work / "db.sqlite3"
                copy_sqlite(source, snapshot)
                pending = work / filename
                with zipfile.ZipFile(pending, "x", zipfile.ZIP_DEFLATED) as archive:
                    archive.write(snapshot, "db.sqlite3")
                    archive.mkdir("media")
                    for entry in sorted(media.rglob("*")):
                        if entry.is_symlink() or not entry.resolve().is_relative_to(media):
                            raise CommandError(f"Media contains a symlink: {entry.name}")
                        if entry.is_file():
                            archive.write(entry, "media" / entry.relative_to(media))
                pending.chmod(0o600)
                pending.replace(result)
        except (OSError, sqlite3.Error, zipfile.BadZipFile) as error:
            raise CommandError(f"Backup failed: {error}") from error

        self.stdout.write(str(result))


def copy_sqlite(source: Path, snapshot: Path) -> None:
    source_uri = f"{source.as_uri()}?mode=ro"
    with closing(sqlite3.connect(source_uri, uri=True)) as live:
        with closing(sqlite3.connect(snapshot)) as copy:
            live.backup(copy)
