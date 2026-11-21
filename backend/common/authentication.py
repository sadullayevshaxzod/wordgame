from rest_framework.authentication import BaseAuthentication,CSRFCheck
from rest_framework.exceptions import PermissionDenied
class PublicCSRF(BaseAuthentication):
    def authenticate(self,request):
        if request.method not in ('GET','HEAD','OPTIONS'):
            check=CSRFCheck(lambda r:None);check.process_request(request)
            if check.process_view(request,None,(),{}):raise PermissionDenied('So‘rov xavfsizlik tekshiruvidan o‘tmadi. Sahifani yangilab qayta urinib ko‘ring.')
        return None
