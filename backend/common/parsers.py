from io import BytesIO
from rest_framework.parsers import JSONParser
from rest_framework.exceptions import APIException


class PayloadTooLarge(APIException):
    status_code = 413
    default_detail = "So‘rov hajmi 64 KB dan oshmasin."


class LimitedJSONParser(JSONParser):
    def parse(self, stream, media_type=None, parser_context=None):
        body = stream.read(65537)
        if len(body) > 65536:
            raise PayloadTooLarge()
        return super().parse(BytesIO(body), media_type, parser_context)
