from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    path("admin/", admin.site.urls),

    path("accounts/", include("accounts.urls")),

    path("courses/", include("courses.urls")),

    path("competencies/", include("competencies.urls")),

    path("certificates/", include("certificates.urls")),

    path("notifications/", include("notifications.urls")),

    path("", include("core.urls")),

]