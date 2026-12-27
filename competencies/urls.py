from django.urls import path
from . import views

urlpatterns = [
    path(
        "my-progress/",
        views.my_skill_progress,
        name="my_skill_progress"
    ),
]