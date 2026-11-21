import unicodedata


def normalize_answer(value):
    value = unicodedata.normalize("NFKC", value).casefold()
    for char in ("‘", "’", "ʻ", "ʼ", "`", "ʹ"):
        value = value.replace(char, "'")
    return " ".join(value.split())


def plain_text(value,limit=150):
    from rest_framework.exceptions import ValidationError
    import unicodedata
    if isinstance(value,str):value=unicodedata.normalize('NFKC',value)
    if not isinstance(value,str) or len(value)>limit or any(c in value for c in '<>') or any(unicodedata.category(c).startswith('C') for c in value):raise ValidationError('Faqat ruxsat etilgan uzunlikdagi oddiy matn kiriting. HTML va boshqaruv belgilari mumkin emas.')
    return unicodedata.normalize('NFKC',value).strip()
