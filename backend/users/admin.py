from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from .models import User
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    def has_module_permission(self,request):return request.user.is_superuser
    def has_view_permission(self,request,obj=None):return request.user.is_superuser
    def has_add_permission(self,request):return request.user.is_superuser
    def has_change_permission(self,request,obj=None):return request.user.is_superuser
    def has_delete_permission(self,request,obj=None):return request.user.is_superuser
    list_display=['username','is_active','is_superuser']
    fieldsets=((None,{'fields':('username','password')}),('Administrator',{'fields':('first_name','last_name','is_active','is_staff','is_superuser')}))
    def get_queryset(self,request):return super().get_queryset(request).filter(is_staff=True)
    def save_model(self,request,obj,form,change):
        obj.is_staff=True;super().save_model(request,obj,form,change)
try:admin.site.unregister(Group)
except admin.sites.NotRegistered:pass
