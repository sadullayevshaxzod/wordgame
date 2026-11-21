from django import forms
from django.conf import settings
from django.contrib.admin.forms import AdminAuthenticationForm
from django_otp.admin import OTPAdminSite,OTPAdminAuthenticationForm
class UzbekOTPForm(OTPAdminAuthenticationForm):
    otp_device=forms.CharField(required=False,label='Tasdiqlash qurilmasi',widget=forms.Select)
    otp_token=forms.CharField(required=False,label='Tasdiqlash kodi',widget=forms.TextInput(attrs={'autocomplete':'one-time-code','inputmode':'numeric'}))
    def _chosen_device(self,user):
        if self.cleaned_data.get("otp_device"):return super()._chosen_device(user)
        from django_otp import devices_for_user
        devices=list(devices_for_user(user,confirmed=True,for_verify=True))
        return devices[0] if len(devices)==1 else None
    def clean(self):
        try:return super().clean()
        except forms.ValidationError:raise forms.ValidationError('Login, parol yoki tasdiqlash kodi noto‘g‘ri. Qayta tekshiring.') from None
class SecureAdminSite(OTPAdminSite):
    site_header='WordGame boshqaruv paneli'
    site_title='WordGame';index_title='So‘zlar, to‘plamlar va suhbatlar'
    def has_permission(self,request):
        if settings.ADMIN_REQUIRE_OTP:return super().has_permission(request)
        return request.user.is_active and request.user.is_staff
    def login(self,request,extra_context=None):
        self.login_form=UzbekOTPForm if settings.ADMIN_REQUIRE_OTP else AdminAuthenticationForm
        self.login_template='otp/admin111/login.html' if settings.ADMIN_REQUIRE_OTP else 'admin/login.html'
        return super().login(request,extra_context)
