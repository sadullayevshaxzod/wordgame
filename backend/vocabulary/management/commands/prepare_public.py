from pathlib import Path
from datetime import datetime,timezone
import sqlite3,uuid
from django.conf import settings
from django.db import connection
from django.core.management import call_command
from django.core.management.base import BaseCommand,CommandError
class Command(BaseCommand):
    help='Zaxira oladi, ochiq sayt migratsiyalarini bajaradi; yangi bazaga tayyor lug‘atni yuklaydi.'
    def add_arguments(self,p):p.add_argument('--seed',action='store_true');p.add_argument('--postgres-backup-confirmed',action='store_true')
    def handle(self,seed=False,postgres_backup_confirmed=False,**options):
        name=connection.settings_dict['NAME']
        if connection.vendor=='sqlite' and str(name)!=':memory:' and Path(name).is_file():
            folder=Path(name).parent/'backups';folder.mkdir(exist_ok=True)
            backup=folder/('before_public_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]+'.sqlite3')
            connection.ensure_connection()
            with sqlite3.connect(backup) as target:connection.connection.backup(target)
            backup.chmod(0o600);self.stdout.write('Zaxira: '+str(backup))
        elif connection.vendor=='postgresql' and not postgres_backup_confirmed:
            raise CommandError('Avval pg_dump bilan zaxira oling; keyin --postgres-backup-confirmed ishlating.')
        call_command('migrate',interactive=False)
        from vocabulary.models import Word,WordMeaning,WordSet
        if seed:
            if Word.objects.exists():self.stdout.write('Mavjud lug‘at saqlandi; boshlang‘ich ma’lumot ustidan yozilmadi.')
            else:call_command('loaddata',str(settings.BASE_DIR/'data/active_catalog.json'))
        self.stdout.write(f'So‘zlar: {Word.objects.count()}; faol ma’nolar: {WordMeaning.objects.filter(is_published=True).count()}; to‘plamlar: {WordSet.objects.filter(is_published=True).count()}')
