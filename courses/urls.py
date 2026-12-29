from django.urls import path
from . import views
from . import quiz_attempt_views
from . import quiz_results_views
from . import trainer_analytics_views

urlpatterns = [

    path("", views.course_list, name="course_list"),

    path("create/", views.course_create, name="course_create"),

    path("enroll/<int:course_id>/",
         views.enroll_course, name="enroll_course"),

    path("my-learning/",
         views.my_courses, name="my_courses"),

    path("<int:course_id>/materials/",
         views.course_material_list,
         name="course_material_list"),

    path("<int:course_id>/materials/upload/",
         views.course_material_upload,
         name="course_material_upload"),

    path("materials/<int:material_id>/download/",
         views.course_material_download,
         name="course_material_download"),

    path("<int:course_id>/quizzes/",
         views.quiz_list,
         name="quiz_list"),

    path("<int:course_id>/quizzes/create/",
         views.quiz_create,
         name="quiz_create"),

    path("quiz/<int:quiz_id>/attempt/",
         quiz_attempt_views.quiz_attempt,
         name="quiz_attempt"),

    path("attempt/<int:attempt_id>/result/",
         quiz_attempt_views.quiz_result,
         name="quiz_result"),

    path("quiz-results/",
         quiz_results_views.quiz_results,
         name="quiz_results"),

    path("quiz-results/",
         quiz_results_views.quiz_results,
         name="quiz_results"),

    path("trainer-analytics/",
         trainer_analytics_views.trainer_analytics,
         name="trainer_analytics"),
]