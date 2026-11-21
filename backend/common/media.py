"""Public vocabulary media from the persistent volume, behind the private gateway."""
import mimetypes
import re
from pathlib import Path
from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse, StreamingHttpResponse
from django.utils.http import http_date

ALLOWED = {'.png', '.jpg', '.jpeg', '.webp', '.svg', '.mp3', '.wav', '.ogg'}

def serve_media(request, name):
    if request.method not in ('GET', 'HEAD'):
        return HttpResponse(status=405, headers={'Allow': 'GET, HEAD'})
    root = Path(settings.MEDIA_ROOT).resolve()
    candidate = root / name
    # Never follow symlinks to private files, even if a local administrator added one.
    if any(part.startswith('.') for part in Path(name).parts) or any((root / Path(*Path(name).parts[:i])).is_symlink() for i in range(1, len(Path(name).parts) + 1)):
        raise Http404
    path = candidate.resolve()
    if not path.is_relative_to(root) or not path.is_file() or path.suffix.lower() not in ALLOWED:
        raise Http404
    info = path.stat()
    size = info.st_size
    ctype = mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
    range_header = request.headers.get('Range')
    if range_header:
        match = re.fullmatch(r'bytes=(\d*)-(\d*)', range_header)
        if len(range_header)>100 or not match or not any(match.groups()) or not size:
            return HttpResponse(status=416, headers={'Content-Range': f'bytes */{size}'})
        first, last = match.groups()
        if first:
            start, end = int(first), min(int(last) if last else size - 1, size - 1)
        else:
            suffix = int(last)
            if suffix == 0:
                return HttpResponse(status=416, headers={'Content-Range': f'bytes */{size}'})
            start, end = max(0, size - suffix), size - 1
        if start >= size or end < start:
            return HttpResponse(status=416, headers={'Content-Range': f'bytes */{size}'})
        def chunks():
            with path.open('rb') as stream:
                stream.seek(start)
                remaining = end - start + 1
                while remaining:
                    chunk = stream.read(min(65536, remaining))
                    if not chunk:
                        break
                    remaining -= len(chunk)
                    yield chunk
        response = StreamingHttpResponse(chunks() if request.method == 'GET' else (), status=206, content_type=ctype)
        response['Content-Range'] = f'bytes {start}-{end}/{size}'
        response['Content-Length'] = end - start + 1
    elif request.method == 'HEAD':
        response = HttpResponse(content_type=ctype)
        response['Content-Length'] = size
    else:
        response = FileResponse(path.open('rb'), content_type=ctype)
    response['Accept-Ranges'] = 'bytes'
    response['Last-Modified'] = http_date(info.st_mtime)
    response['Cache-Control'] = 'public, max-age=3600'
    response['X-Content-Type-Options'] = 'nosniff'
    if path.suffix.lower() == '.svg':
        response['Content-Security-Policy'] = "sandbox; default-src 'none'; style-src 'unsafe-inline'"
    return response
