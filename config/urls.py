from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path("admin/", admin.site.urls),

    path("accounts/", include("accounts.urls")),

    path("courses/", include("courses.urls")),

    path("competencies/", include("competencies.urls")),

    path("", include("core.urls")),

    path("competencies/", include("competencies.urls")),
]