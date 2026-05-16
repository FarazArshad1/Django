from pathlib import Path

from django.conf import settings
from django.http import FileResponse, HttpResponseNotFound
from django.shortcuts import redirect
from django.views.decorators.cache import cache_control

OPENAPI_PATH = Path(settings.BASE_DIR).parent / "apis" / "openapi.yaml"
REALM_DOCS_URL = getattr(settings, "REALM_DOCS_URL", "http://127.0.0.1:4000/")


def api_docs(request):
    """Reunite-style docs are served by Redocly Realm (`npm run preview`)."""
    return redirect(REALM_DOCS_URL)


@cache_control(max_age=3600, public=True)
def openapi_spec(request):
    if not OPENAPI_PATH.is_file():
        return HttpResponseNotFound("OpenAPI specification not found.")
    return FileResponse(
        OPENAPI_PATH.open("rb"),
        content_type="application/yaml",
        as_attachment=False,
        filename="openapi.yaml",
    )
