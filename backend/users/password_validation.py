from django.contrib.auth import password_validation as base
from django.core.exceptions import ValidationError


class UzbekMixin:
    message = "Kuchliroq parol tanlang."

    def validate(self, password, user=None):
        try:
            super().validate(password, user)
        except ValidationError as exc:
            raise ValidationError(self.get_help_text(), code=exc.error_list[0].code)

    def get_help_text(self):
        return self.message


class UserAttributeSimilarityValidator(
    UzbekMixin, base.UserAttributeSimilarityValidator
):
    message = "Parol shaxsiy ma’lumotlaringizga juda o‘xshash bo‘lmasin."


class MinimumLengthValidator(UzbekMixin, base.MinimumLengthValidator):
    def get_help_text(self):
        return f"Parol kamida {self.min_length} ta belgidan iborat bo‘lishi kerak."


class CommonPasswordValidator(UzbekMixin, base.CommonPasswordValidator):
    message = "Juda oddiy va keng tarqalgan paroldan foydalanmang."


class NumericPasswordValidator(UzbekMixin, base.NumericPasswordValidator):
    message = "Parol faqat raqamlardan iborat bo‘lmasin."
