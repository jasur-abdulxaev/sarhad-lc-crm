"""Profile and reward photos on Cloudflare.

Uploads are decoded by Cloudflare Images, not here: the Pillow in Python Workers is old (D44).
"""
from django.core.exceptions import ValidationError

MAX_BYTES = 10 * 1024 * 1024
UNREADABLE = 'Rasmni o‘qib bo‘lmadi. Boshqa rasm tanlang.'


def is_photo(head):
    return head[:3] == b'\xff\xd8\xff' or head[:8] == b'\x89PNG\r\n\x1a\n' or (head[:4] == b'RIFF' and head[8:12] == b'WEBP')


def square_photo(upload, size):
    from js import Response
    from pyodide.ffi import JsException, run_sync, to_js

    from . import runtime
    upload.seek(0)
    data = upload.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or not is_photo(data):
        raise ValidationError(UNREADABLE)
    try:
        info = run_sync(runtime.env.IMAGES.info(Response.new(to_js(data)).body))
        if info.width * info.height > 40_000_000:
            raise ValidationError('Rasm o‘lchami juda katta.')
        image = runtime.env.IMAGES.input(Response.new(to_js(data)).body).transform(
            _object(width=size, height=size, fit='cover'))
        output = run_sync(image.output(_object(format='image/jpeg', quality=85)))
        return run_sync(output.response().arrayBuffer()).to_bytes()
    except JsException as exc:
        raise ValidationError(UNREADABLE) from exc


def _object(**values):
    from js import Object
    from pyodide.ffi import to_js
    return to_js(values, dict_converter=Object.fromEntries)
