from django.urls import path
from . import views, trainer_reports_views

urlpatterns = [

    path(
        "my-progress/",
        views.my_skill_progress,
        name="my_skill_progress"
    ),

    path(
        "trainer-reports/",
        trainer_reports_views.trainer_competency_reports,
        name="trainer_competency_reports"
    ),

]