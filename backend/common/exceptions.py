import logging
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import JsonResponse
from rest_framework.exceptions import ValidationError, Throttled, APIException
from rest_framework.views import exception_handler
from rest_framework.response import Response

logger = logging.getLogger(__name__)
CODE_MESSAGES = {
    "required": "Bu maydonni kiriting.",
    "blank": "Bu maydon bo‘sh bo‘lmasin.",
    "null": "Bu maydon uchun null qiymati mumkin emas.",
    "invalid": "Qiymat noto‘g‘ri formatda kiritilgan.",
    "invalid_choice": "Ro‘yxatdagi qiymatlardan birini tanlang.",
    "max_length": "Kiritilgan matn juda uzun.",
    "min_length": "Kiritilgan matn juda qisqa.",
    "max_value": "Qiymat ruxsat etilgan chegaradan katta.",
    "min_value": "Qiymat ruxsat etilgan chegaradan kichik.",
    "unique": "Bunday ma’lumot allaqachon mavjud.",
    "does_not_exist": "Tanlangan obyekt topilmadi.",
    "incorrect_type": "Ma’lumot turi noto‘g‘ri.",
    "not_a_list": "Ro‘yxat yuboring.",
    "not_a_dict": "JSON obyekt yuboring.",
}
STATUS_MESSAGES = {
    400: "Kiritilgan ma’lumotlarni tekshiring.",
    401: "Bu amal uchun ruxsat talab etiladi.",
    403: "Bu amal uchun ruxsatingiz yo‘q.",
    404: "So‘ralgan ma’lumot topilmadi.",
    405: "Bu manzil uchun so‘rov usuli ruxsat etilmagan.",
    406: "So‘ralgan javob formati qo‘llab-quvvatlanmaydi.",
    415: "API uchun Content-Type: application/json yuboring.",
    429: "So‘rovlar soni ko‘payib ketdi. Keyinroq urinib ko‘ring.",
}


def translate(value):
    if isinstance(value, dict):
        return {str(k): translate(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [translate(v) for v in value]
    text = str(value)
    # O‘zimiz yozgan o‘zbekcha xabarlarni o‘zgartirmaymiz.
    if any(c in text for c in ("‘", "’", "o‘", "g‘")):
        return text
    return CODE_MESSAGES.get(
        getattr(value, "code", ""), "Kiritilgan qiymatni tekshiring."
    )


def api_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(
            getattr(exc, "message_dict", {"non_field_errors": exc.messages})
        )
    response = exception_handler(exc, context)
    if response is None:
        logger.error("API ichki xatoligi: %s", type(exc).__name__)
        return Response(
            {
                "success": False,
                "message": "Serverda xatolik yuz berdi. Keyinroq urinib ko‘ring.",
            },
            status=500,
        )
    message = STATUS_MESSAGES.get(response.status_code, "So‘rov bajarilmadi.")
    if response.status_code == 401 and isinstance(getattr(exc, "detail", None), str):
        if any(c in str(exc.detail) for c in ("‘", "’")):
            message = str(exc.detail)
    details = translate(response.data) if response.status_code == 400 else None
    if isinstance(exc, APIException) and response.status_code in (409, 413, 503):
        message = str(exc.detail)
    response.data = {"success": False, "message": message}
    if details is not None:
        response.data["errors"] = details
    if isinstance(exc, Throttled) and exc.wait:
        response.data["retry_after"] = int(exc.wait)
    return response


def not_found(request, exception=None):
    return JsonResponse({"success": False, "message": "Manzil topilmadi."}, status=404)


def server_error(request):
    return JsonResponse(
        {"success": False, "message": "Serverda xatolik yuz berdi."}, status=500
    )


class Conflict(APIException):
    status_code = 409
    default_detail = "Bu amal allaqachon bajarilgan yoki hozir bajarib bo‘lmaydi."


def csrf_failure(request,reason=""):
    return JsonResponse({"success":False,"message":"Xavfsizlik tekshiruvi bajarilmadi. Sahifani yangilab qayta urinib ko‘ring."},status=403)
