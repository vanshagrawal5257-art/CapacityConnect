from django.urls import path
from . import views

urlpatterns = [
    path("", views.course_list, name="course_list"),

    path("create/", views.course_create, name="course_create"),

    path("enroll/<int:course_id>/",
         views.enroll_course,
         name="enroll_course"),

    path("my-learning/",
         views.my_courses,
         name="my_courses"),

    path("<int:course_id>/materials/",
         views.course_material_list,
         name="course_material_list"),

    path("<int:course_id>/materials/upload/",
         views.course_material_upload,
         name="course_material_upload"),

    path("materials/<int:material_id>/download/",
         views.course_material_download,
         name="course_material_download"),
]