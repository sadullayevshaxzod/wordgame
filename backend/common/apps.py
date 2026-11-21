from django.contrib.admin.apps import AdminConfig
class PublicAdminConfig(AdminConfig):
    default_site='common.admin.SecureAdminSite'
