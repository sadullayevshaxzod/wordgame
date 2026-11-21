from collections.abc import Mapping
from rest_framework import serializers


class StrictSerializerMixin:
    """Noma’lum va faqat o‘qiladigan maydonlarni qabul qilmaydi."""

    def get_fields(self):
        from common.exceptions import CODE_MESSAGES
        from django.core.validators import MinLengthValidator, MaxLengthValidator

        fields = super().get_fields()
        for name, field in fields.items():
            for code, message in CODE_MESSAGES.items():
                if code in field.error_messages:
                    field.error_messages[code] = message
            minimum = getattr(field, "min_length", None)
            maximum = getattr(field, "max_length", None)
            if minimum is not None:
                label = "Parol" if "password" in name else "Matn"
                message = f"{label} kamida {minimum} ta belgidan iborat bo‘lishi kerak."
                field.error_messages["min_length"] = message
                for validator in field.validators:
                    if isinstance(validator, MinLengthValidator):
                        validator.message = message
            if maximum is not None:
                message = f"Ko‘pi bilan {maximum} ta belgi kiriting."
                field.error_messages["max_length"] = message
                for validator in field.validators:
                    if isinstance(validator, MaxLengthValidator):
                        validator.message = message
        return fields

    def to_internal_value(self, data):
        if isinstance(data, Mapping):
            allowed = {
                name for name, field in self.fields.items() if not field.read_only
            }
            if set(data) - allowed:
                raise serializers.ValidationError(
                    {
                        "non_field_errors": [
                            "Ruxsat etilmagan maydon yuborildi. So‘rov tarkibini tekshiring."
                        ]
                    }
                )
        return super().to_internal_value(data)


class StrictSerializer(StrictSerializerMixin, serializers.Serializer):
    pass


class StrictModelSerializer(StrictSerializerMixin, serializers.ModelSerializer):
    pass
