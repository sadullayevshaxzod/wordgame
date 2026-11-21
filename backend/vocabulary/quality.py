import unicodedata
from django.core.exceptions import ValidationError
def clean_lexeme(value):
    value=unicodedata.normalize('NFKC',str(value)).strip()
    if not value or len(value)>120 or any(not (c.isalpha() or c in "-'’‘") for c in value) or not any(c.isalpha() for c in value):raise ValidationError('Faqat bitta haqiqiy so‘z kiriting. Gap, havola va HTML mumkin emas.')
    return value
