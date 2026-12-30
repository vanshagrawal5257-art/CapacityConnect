from django.urls import path
from . import views


urlpatterns = [

    path(
        "",
        views.my_certificates,
        name="my_certificates"
    ),

    path(
        "issue/<int:course_id>/",
        views.issue_certificate,
        name="issue_certificate"
    ),

    path(
        "detail/<uuid:certificate_id>/",
        views.certificate_detail,
        name="certificate_detail"
    ),

    path(
        "verify/<uuid:certificate_id>/",
        views.verify_certificate,
        name="verify_certificate"
    ),

]