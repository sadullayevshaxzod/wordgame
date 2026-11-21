from pathlib import Path
import secrets
p=Path(__file__).with_name('.env')
if p.exists():
    print('.env mavjud, ustidan yozilmadi.')
else:
    p.write_text('DEBUG=True\nSECRET_KEY='+secrets.token_urlsafe(64)+'\nALLOWED_HOSTS=127.0.0.1,localhost\nREDIS_URL=\nADMIN_PATH=admin/\nADMIN_REQUIRE_OTP=False\nGROQ_API_KEY=\n',encoding='utf-8')
    p.chmod(0o600)
    print('.env yaratildi. Faqat mahalliy rivojlantirish uchun.')
