"""Bootstrap a new installation without replacing existing vocabulary or uploads."""
import os
import shutil
import tempfile
from pathlib import Path
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from vocabulary.models import Word

class Command(BaseCommand):
    help = 'Yangi bazaga lug‘at yuklaydi; volume ichiga yetishmagan boshlang‘ich media fayllarini nusxalaydi.'

    def handle(self, **options):
        if Word.objects.exists():
            self.stdout.write('Mavjud lug‘at o‘zgarishsiz saqlandi.')
        else:
            call_command('loaddata', str(settings.BASE_DIR / 'data' / 'active_catalog.json'))
        source = settings.BASE_DIR / 'media'
        target = Path(settings.MEDIA_ROOT)
        target.mkdir(parents=True, exist_ok=True)
        if source.resolve() == target.resolve():
            self.stdout.write('Boshlang‘ich media o‘z joyida.'); return
        if not source.is_dir():
            raise CommandError('Boshlang‘ich media/ papkasi yo‘q. Uni repoga kiriting.')
        copied = 0
        for path in source.rglob('*'):
            if not path.is_file() or path.is_symlink():
                continue
            relative = path.relative_to(source)
            destination = target / relative
            if destination.exists():
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            # Temp + atomic link: interruption cannot leave a truncated final file.
            fd, tmp = tempfile.mkstemp(prefix='.seed-', dir=destination.parent)
            try:
                with os.fdopen(fd, 'wb') as out, path.open('rb') as inp:
                    shutil.copyfileobj(inp, out)
                try:
                    os.link(tmp, destination)
                    copied += 1
                except FileExistsError:
                    pass
            finally:
                Path(tmp).unlink(missing_ok=True)
        self.stdout.write(f'Media: {copied} ta yetishmagan fayl nusxalandi. Mavjud fayllar almashtirilmadi.')
