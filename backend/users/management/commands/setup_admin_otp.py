import base64
from django.core.management.base import BaseCommand,CommandError
from django.contrib.auth import get_user_model
from django_otp.plugins.otp_totp.models import TOTPDevice
class Command(BaseCommand):
    help='Administrator uchun autentifikator qurilmasini tayyorlaydi. Kalitni maxfiy saqlang.'
    def add_arguments(self,p):p.add_argument('username');p.add_argument('--rotate',action='store_true')
    def handle(self,username,rotate=False,**options):
        user=get_user_model().objects.filter(username=username,is_active=True,is_staff=True).first()
        if not user:raise CommandError('Faol administrator topilmadi. Avval createsuperuser buyrug‘ini bajaring.')
        device=TOTPDevice.objects.filter(user=user,name='admin').first()
        if device and not rotate:raise CommandError('Qurilma allaqachon bor. Qayta sozlash zarur bo‘lsa --rotate ishlating.')
        if device:device.delete()
        device=TOTPDevice.objects.create(user=user,name='admin',confirmed=True)
        self.stdout.write('Autentifikator ilovasiga kiriting. Kalitni boshqalarga yubormang:')
        self.stdout.write(base64.b32encode(device.bin_key).decode().rstrip('='))
        self.stdout.write('Hisob: WordGame / '+user.username+'; vaqtga asoslangan TOTP; 6 raqam; 30 soniya.')
        self.stdout.write(device.config_url)
