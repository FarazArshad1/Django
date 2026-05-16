from django.urls import path

from . import views

app_name = "apidocs"

urlpatterns = [
    path("", views.api_docs, name="docs"),
    path("openapi.yaml", views.openapi_spec, name="openapi"),
]
